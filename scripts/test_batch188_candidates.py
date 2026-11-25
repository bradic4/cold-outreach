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
        "company": "Poliklinika Bistričić",
        "url": "https://poliklinikabistricic.rs",
        "expected_email": "poliklinikabistricic@gmail.com",
        "city": "Kikinda",
        "role": "Poliklinika i specijalistički medicinski pregledi Kikinda",
        "query": "poliklinika ordinacija kikinda bistricic"
    },
    {
        "company": "Poliklinika Dr Mirković",
        "url": "http://dialab-drmirkovic.co.rs",
        "expected_email": "dialab.drmirkovic@gmail.com",
        "city": "Valjevo",
        "role": "Poliklinika i specijalistička dijagnostika Valjevo",
        "query": "poliklinika dijagnostika valjevo mirkovic"
    },
    {
        "company": "Jard Nameštaj",
        "url": "https://jard.rs",
        "city": "Prokuplje",
        "role": "Proizvodnja modernih kuhinja i nameštaja po meri Prokuplje",
        "query": "kuhinje po meri namestaj prokuplje jard"
    },
    {
        "company": "Nameštaj Ivan-R",
        "url": "https://ivanr.rs",
        "city": "Vranje",
        "role": "Izrada modernih kuhinja i enterijera po meri Vranje",
        "query": "kuhinje po meri namestaj vranje ivanr"
    },
    {
        "company": "Stend Nameštaj",
        "url": "https://stend.rs",
        "city": "Vranje",
        "role": "Opremanje enterijera i izrada nameštaja po meri Vranje",
        "query": "namestaj po meri kuhinje vranje stend"
    },
    {
        "company": "Hotel Hammeum",
        "url": "https://hammeumhotel.rs",
        "city": "Prokuplje",
        "role": "Hotel i ekskluzivna svečana sala za svadbe i proslave Prokuplje",
        "query": "hotel sala za svadbe proslave prokuplje hammeum"
    },
    {
        "company": "Nišavska Dolina",
        "url": "https://nisavskadolina.com",
        "city": "Pirot",
        "role": "Etno kompleks i svečana sala za venčanja i proslave Pirot",
        "query": "restoran sala za vencanja svadbe proslave pirot nisavska dolina"
    },
    {
        "company": "Hotel Dijana Pirot",
        "url": "https://hoteldijana.rs",
        "city": "Pirot",
        "role": "Hotel i velika svečana sala za svadbe i svečanosti Pirot",
        "query": "hotel sala za svadbe vencanja proslave pirot dijana"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 188...\n")

for c in candidates:
    url = c["url"]
    dom = url.split("//")[-1].split("/")[0].replace("www.", "").lower().strip()

    if dom in sent_history:
        print(f"[-] {c['company']} ({dom}): Domain in history!")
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
            if not any(x in e_clean for x in ["wixpress", "sentry", "example", "domain", "wordpress", "schema.org"]):
                emails_found.add(e_clean)

    if not emails_found:
        print(f"[-] {c['company']}: No emails found on {url}")
        continue

    found_valid = False
    for em in sorted(list(emails_found), key=lambda x: (not x.startswith("info"), not x.startswith("office"), not x.startswith("kontakt"))):
        if em in sent_history:
            print(f"[-] {c['company']} ({em}): Email already in history!")
            continue

        email_domain = em.split("@")[-1]
        try:
            mx_records = dns.resolver.resolve(email_domain, 'MX')
            if not mx_records:
                continue
        except Exception:
            continue

        smtp_ok = mailer.verify_mailbox_smtp(em, sender_addr)
        if smtp_ok:
            print(f"[+] QUALIFIED: {c['company']} | {url} | {em} | SMTP: OK")
            found_valid = True
            break
        else:
            print(f"[-] {c['company']} ({em}): SMTP rejected")

    if not found_valid:
        print(f"[-] {c['company']}: No valid SMTP mailboxes among {emails_found}")
