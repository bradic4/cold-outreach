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
        "company": "LD Medica Loznica",
        "url": "https://ld-medica.com",
        "expected_email": "ldmedica@yahoo.com",
        "city": "Loznica",
        "role": "Specijalistička poliklinika i savremena dijagnostika Loznica"
    },
    {
        "company": "Baltis Poliklinika",
        "url": "https://baltispoliklinika.rs",
        "expected_email": "office@baltispoliklinika.rs",
        "city": "Sombor",
        "role": "Poliklinika, laboratorija i specijalistički pregledi Sombor"
    },
    {
        "company": "Poliklinika Consilium MP",
        "url": "https://www.consilium.co.rs",
        "expected_email": "consiliummp@gmail.com",
        "city": "Sombor",
        "role": "Specijalistička poliklinika i laboratorija Sombor"
    },
    {
        "company": "SjajLux Nameštaj",
        "url": "https://www.sjajlux.rs",
        "expected_email": "kontakt@sjajlux.rs",
        "city": "Zrenjanin",
        "role": "Izrada modernih kuhinja i nameštaja po meri Zrenjanin"
    },
    {
        "company": "FAN Enterijer",
        "url": "https://namestajzrenjanin.rs",
        "expected_email": "fanenterijer@gmail.com",
        "city": "Zrenjanin",
        "role": "Dizajn i proizvodnja kuhinja i enterijera po meri Zrenjanin"
    },
    {
        "company": "Svečana Sala Park",
        "url": "https://svecanasalapark.rs",
        "expected_email": "parksvecanasala@gmail.com",
        "city": "Zrenjanin",
        "role": "Ekskluzivna svečana sala za svadbe i proslave Zrenjanin"
    },
    {
        "company": "La Foresta Venčanja",
        "url": "https://vencanja-laforesta.rs",
        "expected_email": "info@vencanja-laforesta.rs",
        "city": "Zrenjanin",
        "role": "Event prostor na otvorenom i sala za proslave Zrenjanin"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 181...\n")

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
