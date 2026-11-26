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
        "company": "Poliklinika NMedic",
        "url": "https://nmedic.rs",
        "city": "Knjaževac",
        "role": "Specijalistička poliklinika i savremena dijagnostika Knjaževac",
        "query": "poliklinika dijagnostika knjazevac nmedic"
    },
    {
        "company": "Hotel Lux",
        "url": "https://hotellux.rs",
        "city": "Zaječar",
        "role": "Hotel, restoran i velika svečana sala za svadbe i proslave",
        "query": "hotel sala za svadbe vencanja proslave zajecar lux"
    },
    {
        "company": "Restoran Stara Pivnica",
        "url": "https://starapivnica.rs",
        "city": "Bor",
        "role": "Restoran i banket sale za svadbe i proslave Bor",
        "query": "restoran banket sala za svadbe bor stara pivnica"
    },
    {
        "company": "Restoran Dva Brata",
        "url": "https://dvabrata.rs",
        "city": "Zaječar",
        "role": "Tradicionalni restoran i sala za proslave i svečanosti Zaječar",
        "query": "restoran sala za proslave zajecar dva brata"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 198 (Part 2)...\n")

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

print(f"\nTotal Qualified Candidates (Part 2): {len(qualified)}")
for q in qualified:
    print(f"- {q['company']} ({q['city']}): {q['email']} | {q['url']}")
