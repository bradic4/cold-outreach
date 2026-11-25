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
        "company": "Poliklinika Endomed",
        "url": "https://endomed.rs",
        "expected_email": "info@endomed.rs",
        "city": "Smederevo",
        "role": "Specijalistička poliklinika i savremena dijagnostika Smederevo"
    },
    {
        "company": "Poliklinika Sveti Gral",
        "url": "http://svetigral.rs",
        "expected_email": "poliklinika@svetigral.rs",
        "city": "Požarevac",
        "role": "Poliklinika, laboratorija i ultrazvučni pregledi Požarevac"
    },
    {
        "company": "Event Centar Park Land",
        "url": "https://www.parkland.rs",
        "expected_email": "info@parkland.rs",
        "city": "Šabac",
        "role": "Ekskluzivni event centar i sale za svadbe i proslave Šabac"
    },
    {
        "company": "White Moments Event",
        "url": "https://www.whitemoments.net",
        "expected_email": "info@whitemoments.net",
        "city": "Šabac",
        "role": "Paviljoni na otvorenom i organizacija venčanja i proslava Šabac"
    },
    {
        "company": "Enterijer Mitrović",
        "url": "https://enterijermitrovic.rs",
        "expected_email": "nikola95a@gmail.com",
        "city": "Šabac",
        "role": "Izrada modernih kuhinja i enterijera po meri Šabac"
    },
    {
        "company": "Tina Nameštaj",
        "url": "https://tinanamestaj.com",
        "expected_email": "",
        "city": "Šabac",
        "role": "Proizvodnja kuhinja i nameštaja po meri Šabac"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 180...\n")

for c in candidates:
    url = c["url"]
    dom = url.split("//")[-1].split("/")[0].replace("www.", "").lower().strip()
    exp = c["expected_email"].lower().strip()

    if (exp and exp in sent_history) or dom in sent_history:
        print(f"[-] {c['company']}: In history!")
        continue

    html_content = ""
    try:
        r = requests.get(url, headers=headers, timeout=10, verify=False)
        html_content += r.text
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
    emails_found = set()
    for e in raw_emails:
        e_clean = e.lower().strip().rstrip(".")
        if not any(e_clean.endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".webp", ".svg", ".js", ".css"]):
            if not any(x in e_clean for x in ["wixpress", "sentry", "example", "domain", "wordpress"]):
                emails_found.add(e_clean)

    if not emails_found:
        print(f"[-] {c['company']}: No emails found on {url}")
        continue

    if exp and exp in emails_found:
        email_to_use = exp
    else:
        email_to_use = list(emails_found)[0]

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
