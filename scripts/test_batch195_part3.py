import os
import re
import sys
import dns.resolver
import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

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
        "company": "Sanitas Klinik",
        "url": "https://sanitasklinik.com",
        "city": "Jagodina",
        "role": "Specijalistička klinika, savremena dijagnostika i laboratorija Jagodina",
        "query": "poliklinika dijagnostika jagodina sanitas klinik"
    },
    {
        "company": "Andrej Medical",
        "url": "https://andrejmedical.com",
        "city": "Jagodina",
        "role": "Specijalistička poliklinika i savremeni medicinski centar Jagodina",
        "query": "poliklinika dijagnostika jagodina andrej medical"
    },
    {
        "company": "Poliklinika Goranova",
        "url": "https://poliklinikagoranova.rs",
        "city": "Vranje",
        "role": "Specijalistička poliklinika i radiološka dijagnostika Vranje",
        "query": "poliklinika radiologija vranje goranova"
    },
    {
        "company": "Entero Studio",
        "url": "https://enterostudio.rs",
        "city": "Kikinda",
        "role": "Projektovanje i izrada kuhinja i modernog nameštaja po meri Kikinda",
        "query": "kuhinje po meri namestaj kikinda entero studio"
    },
    {
        "company": "Injac Nameštaj",
        "url": "https://injacnamestaj.co.rs",
        "city": "Kikinda",
        "role": "Proizvodnja i montaža kuhinja po meri i enterijera Kikinda",
        "query": "kuhinje po meri namestaj enterijer kikinda injac"
    },
    {
        "company": "Svečana Sala Mihajlović",
        "url": "https://salezaproslave.mihajlovic.rs",
        "city": "Paraćin",
        "role": "Svečana sala i restorani za proslave i venčanja Paraćin",
        "query": "restoran sala za svadbe proslave paracin mihajlovic"
    },
    {
        "company": "Hill Hotel",
        "url": "https://hill-hotel.com",
        "city": "Jagodina",
        "role": "Hotel, ekskluzivni restoran i svečane sale za svadbe Jagodina",
        "query": "hotel sala za svadbe vencanja proslave jagodina hill hotel"
    },
    {
        "company": "Hotel Petrus",
        "url": "https://hotelpetrus.rs",
        "city": "Paraćin",
        "role": "Hotel i grand svečana sala za venčanja i proslave Paraćin",
        "query": "hotel sala za svadbe vencanja paracin petrus"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 195 (Part 3)...\n")

qualified = []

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
        for sub in ["/kontakt", "/kontakt/", "/contact", "/contact-us", "/o-nama", "/rezervacije", "/restoran"]:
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
            if not any(x in e_clean for x in ["wixpress", "sentry", "example", "domain", "wordpress", "schema.org", "vas@email"]):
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
            qualified.append({
                "company": c["company"],
                "url": url,
                "email": em,
                "role": c["role"],
                "query": c["query"],
                "city": c["city"]
            })
            found_valid = True
            break
        else:
            print(f"[-] {c['company']} ({em}): SMTP rejected")

    if not found_valid:
        print(f"[-] {c['company']}: No valid SMTP mailboxes among {emails_found}")

print(f"\nTotal Qualified Candidates (Part 3): {len(qualified)}")
for q in qualified:
    print(f"- {q['company']} ({q['city']}): {q['email']} | {q['url']}")
