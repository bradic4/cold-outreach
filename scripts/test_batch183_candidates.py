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
        "company": "Mobilturi Srbija",
        "url": "https://mobilturi.rs",
        "expected_email": "prodaja@mobilturi.rs",
        "city": "Jagodina",
        "role": "Izrada modernih kuhinja i enterijera po meri Jagodina"
    },
    {
        "company": "Poliklinika Corona",
        "url": "https://www.corona-clinic.com",
        "expected_email": "office@corona-clinic.com",
        "city": "Užice",
        "role": "Specijalistička poliklinika i savremena dijagnostika Užice"
    },
    {
        "company": "Poliklinika Kuća Zdravlja",
        "url": "https://www.kucazdravlja.rs",
        "expected_email": "info@kucazdravlja.rs",
        "city": "Subotica",
        "role": "Specijalistička poliklinika i savremena dijagnostika Subotica"
    },
    {
        "company": "Tasić Enterijeri",
        "url": "https://www.tasicenterijeri.rs",
        "expected_email": "tasicenterijeri@gmail.com",
        "city": "Užice",
        "role": "Izrada modernih kuhinja i nameštaja po meri Užice"
    },
    {
        "company": "Nameštaj Detlić",
        "url": "https://www.namestajdetlic.rs",
        "expected_email": "namestajdetlic@gmail.com",
        "city": "Užice",
        "role": "Proizvodnja kuhinja i nameštaja od punog drveta Užice"
    },
    {
        "company": "Event Centar Sky",
        "url": "https://www.eventcentarsky.rs",
        "expected_email": "stevan.sovtic1997@gmail.com",
        "city": "Užice",
        "role": "Ekskluzivni event centar i sale za proslave i venčanja Užice"
    },
    {
        "company": "Sala Bojana",
        "url": "http://salabojana.com",
        "expected_email": "info@salabojana.com",
        "city": "Subotica",
        "role": "Svečana sala za svadbe i proslave Subotica"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 183...\n")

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
