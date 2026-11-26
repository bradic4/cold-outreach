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
        "company": "Poliklinika Bios Lab",
        "url": "https://poliklinikabioslab.rs",
        "city": "Bačka Palanka",
        "role": "Specijalistička poliklinika, laboratorija i 4D ultrazvuk Bačka Palanka",
        "query": "poliklinika laboratorija backa palanka bios lab"
    },
    {
        "company": "Poliklinika Dr Božičić",
        "url": "https://poliklinikadrbozicic.rs",
        "city": "Vrbas",
        "role": "Specijalistička poliklinika, interna medicina i radiologija Vrbas",
        "query": "poliklinika radiologija vrbas dr bozicic"
    },
    {
        "company": "Poliklinika Echomedica",
        "url": "https://poliklinikaechomedica.rs",
        "city": "Vrbas",
        "role": "Interna medicina, kardiologija i ultrazvučna dijagnostika Vrbas",
        "query": "poliklinika kardiologija vrbas echomedica"
    },
    {
        "company": "Poliklinika Orthomed",
        "url": "https://orthomed.rs",
        "city": "Bečej",
        "role": "Specijalistička poliklinika, ortopedija i kardiologija Bečej",
        "query": "poliklinika ortopedija becej orthomed"
    },
    {
        "company": "Poliklinika Polomed",
        "url": "https://polomed.rs",
        "city": "Bečej",
        "role": "Specijalistička poliklinika i medicinski pregledi Bečej",
        "query": "poliklinika becej polomed"
    },
    {
        "company": "Medica Netter",
        "url": "https://medicanetter.com",
        "city": "Senta",
        "role": "Specijalistički medicinski centar i rehabilitacija Senta",
        "query": "poliklinika medicinski centar senta medica netter"
    },
    {
        "company": "Poliklinika Dr Boroš Djevi",
        "url": "https://poliklinikaborosdjevi.rs",
        "city": "Senta",
        "role": "Specijalistička poliklinika, radiologija i kardiologija Senta",
        "query": "poliklinika radiologija senta dr boros djevi"
    },
    {
        "company": "Florida Resort",
        "url": "https://floridaresortbp.rs",
        "city": "Bačka Palanka",
        "role": "Resort, ekskluzivan restoran i sala za venčanja Bačka Palanka",
        "query": "restoran sala za svadbe vencanja backa palanka florida"
    },
    {
        "company": "Grand Hotel",
        "url": "https://grandhotelrestoran.rs",
        "city": "Bačka Palanka",
        "role": "Hotel, restoran i svečane sale za svadbe i proslave Bačka Palanka",
        "query": "hotel restoran sala za svadbe backa palanka grand"
    },
    {
        "company": "Salaš Orah",
        "url": "https://salasorah.com",
        "city": "Vrbas",
        "role": "Autentičan vojvođanski salaš i prostor za svadbe i proslave Vrbas",
        "query": "salas restoran za svadbe proslave vrbas orah"
    },
    {
        "company": "Hotel Tiski Cvet",
        "url": "https://tiskicvet.com",
        "city": "Novi Bečej",
        "role": "Hotel i velika restoranska sala za svadbe i svečanosti",
        "query": "hotel sala za svadbe vencanja novi becej tiski cvet"
    },
    {
        "company": "Hotel Royal Senta",
        "url": "https://hotel-royal.rs",
        "city": "Senta",
        "role": "Hotel i svečane sale za svadbe, proslave i bankete Senta",
        "query": "hotel sala za svadbe proslave senta royal"
    },
    {
        "company": "Bali Restaurant",
        "url": "https://bali.co.rs",
        "city": "Senta",
        "role": "Restoran i sale za svečanosti, proslave i venčanja Senta",
        "query": "restoran sala za proslave vencanja senta bali"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 199...\n")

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
            if not any(x in e_clean for x in ["wixpress", "sentry", "example", "domain", "wordpress", "schema.org", "vas@email", "yourmail"]):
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

print(f"\nTotal Qualified Candidates for Batch 199: {len(qualified)}")
for q in qualified:
    print(f"- {q['company']} ({q['city']}): {q['email']} | {q['url']}")
