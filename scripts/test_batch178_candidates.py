import os
import re
import sys
import dns.resolver
import requests

sys.path.insert(0, "src")
from outreach import mailer

history_file = os.path.join(".mp", "sent_emails_history.txt")
sent_history = set()
if os.path.exists(history_file):
    with open(history_file, "r", encoding="utf-8") as f:
        sent_history = {line.strip().lower() for line in f if line.strip()}

sender_addr = "ivanbradic.biz@gmail.com"

candidates = [
    {
        "company": "Poliklinika Naše Zdravlje",
        "url": "https://www.zdravljepoliklinika.com",
        "expected_email": "poliklinikazdravljevaljevo@gmail.com",
        "city": "Valjevo",
        "role": "Specijalistička poliklinika i savremena dijagnostika Valjevo"
    },
    {
        "company": "Poliklinika Akacija Medik",
        "url": "https://akacijamedik.rs",
        "expected_email": "klinika@akacijamedik.rs",
        "city": "Valjevo",
        "role": "Privatna poliklinika i internistička dijagnostika Valjevo"
    },
    {
        "company": "Wooddecor Nameštaj",
        "url": "https://wooddecor.rs",
        "expected_email": "office@wooddecor.rs",
        "city": "Valjevo",
        "role": "Proizvodnja modernih kuhinja i nameštaja po meri Valjevo"
    },
    {
        "company": "Timotić Nameštaj",
        "url": "https://www.timotic.rs",
        "expected_email": "office@timotic.rs",
        "city": "Valjevo",
        "role": "Salon i proizvodnja kuhinja i enterijera po meri Valjevo"
    },
    {
        "company": "Omni Centar",
        "url": "https://omnicentar.rs",
        "expected_email": "info@omnicentar.rs",
        "city": "Valjevo",
        "role": "Hotel i ekskluzivne sale za proslave i svadbe Valjevo"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 178...\n")

for c in candidates:
    url = c["url"]
    expected_email = c["expected_email"].lower().strip()
    dom = url.split("//")[-1].split("/")[0].replace("www.", "").lower().strip()

    if expected_email in sent_history or dom in sent_history:
        print(f"[-] {c['company']}: In history!")
        continue

    html_content = ""
    emails_found = set()
    try:
        r = requests.get(url, headers=headers, timeout=10, verify=False)
        html_content += r.text
        if expected_email not in r.text.lower():
            for sub in ["/kontakt", "/kontakt/", "/contact", "/contact-us", "/o-nama"]:
                try:
                    r_sub = requests.get(url.rstrip("/") + sub, headers=headers, timeout=8, verify=False)
                    html_content += " " + r_sub.text
                except Exception:
                    pass
    except Exception as e:
        print(f"[-] {c['company']}: Failed to fetch {url}: {e}")
        continue

    raw_emails = re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', html_content)
    for e in raw_emails:
        e_clean = e.lower().strip().rstrip(".")
        if not any(e_clean.endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".webp", ".svg", ".js", ".css"]):
            emails_found.add(e_clean)

    if expected_email not in emails_found:
        print(f"[?] {c['company']}: Expected {expected_email} not found on page. Found: {emails_found}")
        valid_found = [em for em in emails_found if not any(em.endswith(x) for x in ("@wixpress.com", "@sentry.io", "example.com"))]
        if not valid_found:
            continue
        email_to_use = valid_found[0]
    else:
        email_to_use = expected_email

    email_domain = email_to_use.split("@")[-1]
    try:
        mx_records = dns.resolver.resolve(email_domain, 'MX')
        if not mx_records:
            print(f"[-] {c['company']}: No MX records for {email_domain}")
            continue
    except Exception as e:
        print(f"[-] {c['company']}: MX lookup failed for {email_domain}: {e}")
        continue

    smtp_ok = mailer.verify_mailbox_smtp(email_to_use, sender_addr)
    if not smtp_ok:
        print(f"[-] {c['company']} ({email_to_use}): SMTP rejected")
        continue

    print(f"[+] QUALIFIED: {c['company']} | {url} | {email_to_use} | SMTP: OK")
