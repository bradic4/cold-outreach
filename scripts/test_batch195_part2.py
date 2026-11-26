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
        "company": "Poliklinika MC Park",
        "url": "https://mcpark.rs",
        "city": "Šabac",
        "role": "Specijalistička poliklinika i savremena dijagnostika Šabac",
        "query": "poliklinika dijagnostika sabac mc park"
    },
    {
        "company": "Poliklinika Nest",
        "url": "https://nestpoliklinika.rs",
        "city": "Šabac",
        "role": "Specijalistička poliklinika, pedijatrija i radiologija Šabac",
        "query": "poliklinika radiologija sabac nest"
    },
    {
        "company": "Poliklinika Deva Med",
        "url": "https://devamed.rs",
        "city": "Pirot",
        "role": "Magnetna rezonanca, radiološka dijagnostika i poliklinika Pirot",
        "query": "poliklinika magnetna rezonanca pirot deva med"
    },
    {
        "company": "Dom Zdravlja DCM",
        "url": "https://domzdravljadcm.rs",
        "city": "Leskovac",
        "role": "Dijagnostički centar, magnetna rezonanca i dom zdravlja Leskovac",
        "query": "poliklinika dom zdravlja magnetna rezonanca leskovac dcm"
    },
    {
        "company": "Enterijer Mitrović",
        "url": "https://enterijermitrovic.rs",
        "city": "Šabac",
        "role": "Projektovanje i izrada ekskluzivnog nameštaja i kuhinja po meri Šabac",
        "query": "kuhinje po meri namestaj enterijer sabac mitrovic"
    },
    {
        "company": "Nexent Loznica",
        "url": "https://nexent.rs",
        "city": "Loznica",
        "role": "Proizvodnja modernih kuhinja i enterijera po meri Loznica",
        "query": "kuhinje po meri namestaj loznica nexent"
    },
    {
        "company": "Brend Nameštaj 016",
        "url": "https://namestaj-po-meri-leskovac.rs",
        "city": "Leskovac",
        "role": "Izrada modernih kuhinja i ugradnog nameštaja po meri Leskovac",
        "query": "kuhinje po meri namestaj leskovac brend"
    },
    {
        "company": "Omega Profeks",
        "url": "https://omegaprofeks.co.rs",
        "city": "Loznica",
        "role": "Opremanje enterijera, kuhinje po meri i drvni centar",
        "query": "kuhinje po meri opremanje enterijera omega profeks"
    },
    {
        "company": "Hotel Bavka",
        "url": "https://bavka.rs",
        "city": "Leskovac",
        "role": "Hotel, restorani i svečane sale za svadbe i proslave Leskovac",
        "query": "hotel sala za svadbe vencanja proslave leskovac bavka"
    },
    {
        "company": "Vila Jugovo",
        "url": "https://villajugovo.rs",
        "city": "Smederevo",
        "role": "Svečana sala, restoran i prostor za svadbe i proslave Smederevo",
        "query": "restoran sala za svadbe proslave smederevo vila jugovo"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 195 (Part 2)...\n")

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
        for sub in ["/kontakt", "/kontakt/", "/contact", "/contact-us", "/o-nama", "/rezervacije"]:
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

print(f"\nTotal Qualified Candidates (Part 2): {len(qualified)}")
for q in qualified:
    print(f"- {q['company']} ({q['city']}): {q['email']} | {q['url']}")
