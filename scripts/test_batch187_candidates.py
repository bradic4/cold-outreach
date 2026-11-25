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
        "company": "Poliklinika Elios",
        "url": "https://poliklinikaelios.rs",
        "city": "Kikinda",
        "role": "Specijalistička poliklinika i savremena dijagnostika Kikinda",
        "query": "poliklinika dijagnostika kikinda elios"
    },
    {
        "company": "Poliklinika Bistričić",
        "url": "https://poliklinikabistricic.rs",
        "city": "Kikinda",
        "role": "Poliklinika i specijalistički medicinski pregledi Kikinda",
        "query": "poliklinika ordinacija kikinda bistricic"
    },
    {
        "company": "Dom Zdravlja Bormedic",
        "url": "https://bormedic.rs",
        "city": "Bor",
        "role": "Privatni dom zdravlja i magnetna rezonanca Bor",
        "query": "poliklinika dom zdravlja magnetna rezonanca bor bormedic"
    },
    {
        "company": "Poliklinika Dr Mirković",
        "url": "http://dialab-drmirkovic.co.rs",
        "city": "Valjevo",
        "role": "Poliklinika i specijalistička dijagnostika Valjevo",
        "query": "poliklinika dijagnostika valjevo mirkovic"
    },
    {
        "company": "Enterijer Đokić",
        "url": "https://enterijerdjokic.rs",
        "city": "Čačak",
        "role": "Projektovanje i izrada kuhinja i nameštaja po meri Čačak",
        "query": "kuhinje po meri namestaj cacak djokic"
    },
    {
        "company": "Bravura Nameštaj",
        "url": "https://bravura.rs",
        "city": "Čačak",
        "role": "Izrada modernih kuhinja i enterijera po meri Čačak",
        "query": "kuhinje po meri namestaj enterijer cacak bravura"
    },
    {
        "company": "Wooddecor Valjevo",
        "url": "https://wooddecor.rs",
        "city": "Valjevo",
        "role": "Proizvodnja modernog nameštaja i kuhinja po meri Valjevo",
        "query": "namestaj kuhinje po meri valjevo wooddecor"
    },
    {
        "company": "Ikonić Enterijeri",
        "url": "https://ikonic.rs",
        "city": "Valjevo",
        "role": "Izrada unikatnih kuhinja i enterijera po meri Valjevo",
        "query": "kuhinje po meri namestaj valjevo ikonic enterijeri"
    },
    {
        "company": "Svečana Sala Bulevar",
        "url": "https://salabulevar.rs",
        "city": "Čačak",
        "role": "Ekskluzivna svečana sala za svadbe i proslave Čačak",
        "query": "svecana sala za svadbe vencanja proslave cacak bulevar"
    },
    {
        "company": "Hotel Oaza Kikinda",
        "url": "https://hoteloazakikinda.com",
        "city": "Kikinda",
        "role": "Hotel i svečana sala za proslave i venčanja Kikinda",
        "query": "hotel sala za svadbe vencanja proslave kikinda oaza"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 187...\n")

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
