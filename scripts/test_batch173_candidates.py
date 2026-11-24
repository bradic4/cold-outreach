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
        "company": "Poliklinika Beograd Zvezdara",
        "url": "https://poliklinika-beograd.rs",
        "expected_email": "info@poliklinika-beograd.rs",
        "city": "Beograd",
        "role": "Privatna poliklinika i specijalistički medicinski centar Beograd"
    },
    {
        "company": "Royal Estetska Plastična Hirurgija",
        "url": "https://www.estetskahirurgija.rs",
        "expected_email": "info@estetskahirurgija.rs",
        "city": "Novi Beograd",
        "role": "Klinika za estetsku i plastičnu hirurgiju Novi Beograd"
    },
    {
        "company": "Klinika Dermatologika",
        "url": "https://www.dermato-logika.com",
        "expected_email": "info@dermato-logika.com",
        "city": "Beograd",
        "role": "Specijalistička klinika za dermatologiju i estetsku medicinu Beograd"
    },
    {
        "company": "Kuhinje Beograd",
        "url": "https://kuhinjebeograd.rs",
        "expected_email": "kuhinjebg@gmail.com",
        "city": "Beograd",
        "role": "Izrada kuhinja i nameštaja po meri Beograd"
    },
    {
        "company": "Kuhinje po meri 011",
        "url": "https://kuhinje-po-meri.rs",
        "expected_email": "kuhinje011@gmail.com",
        "city": "Novi Beograd",
        "role": "Izrada modernih kuhinja i plakara po meri Novi Beograd"
    },
    {
        "company": "Modest Enterijer",
        "url": "https://kuhinjepomeribeograd.com",
        "expected_email": "modestenterijer@gmail.com",
        "city": "Beograd",
        "role": "Studio za dizajn i izradu nameštaja po meri Beograd"
    },
    {
        "company": "Event Centar S",
        "url": "https://eventcentars.rs",
        "expected_email": "kontakt@eventcentars.rs",
        "city": "Zemun",
        "role": "Event centar i sala za svadbe i proslave Zemun"
    },
    {
        "company": "Perla Event Hall",
        "url": "https://www.perlahall.com",
        "expected_email": "info@perlahall.com",
        "city": "Novi Beograd",
        "role": "Ekskluzivna sala za proslave i venčanja Novi Beograd"
    },
    {
        "company": "Diamond Garden",
        "url": "https://diamondgarden.rs",
        "expected_email": "office@diamondgarden.rs",
        "city": "Beograd",
        "role": "Ekskluzivni event centar i sala za proslave Beograd"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 173...\n")

for c in candidates:
    url = c["url"]
    expected_email = c["expected_email"].lower().strip()
    dom = url.split("//")[-1].split("/")[0].replace("www.", "").lower().strip()

    # 1. History check
    if expected_email in sent_history:
        print(f"[-] {c['company']}: Email {expected_email} already in history!")
        continue
    if dom in sent_history:
        print(f"[-] {c['company']}: Domain {dom} already in history!")
        continue

    # 2. Live HTML check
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
        valid_found = [em for em in emails_found if not em.endswith("@wixpress.com") and not em.endswith("@sentry.io") and not em.endswith("example.com")]
        if not valid_found:
            continue
        email_to_use = valid_found[0]
    else:
        email_to_use = expected_email

    # 3. MX check
    email_domain = email_to_use.split("@")[-1]
    try:
        mx_records = dns.resolver.resolve(email_domain, 'MX')
        if not mx_records:
            print(f"[-] {c['company']}: No MX records for {email_domain}")
            continue
    except Exception as e:
        print(f"[-] {c['company']}: MX lookup failed for {email_domain}: {e}")
        continue

    # 4. SMTP mailbox check
    smtp_ok = mailer.verify_mailbox_smtp(email_to_use, sender_addr)
    if not smtp_ok:
        print(f"[-] {c['company']} ({email_to_use}): SMTP rejected")
        continue

    print(f"[+] QUALIFIED: {c['company']} | {url} | {email_to_use} | SMTP: OK")
