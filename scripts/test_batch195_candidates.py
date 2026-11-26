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
        "company": "Poliklinika Medsana",
        "url": "https://poliklinikamedsana.rs",
        "city": "Kraljevo",
        "role": "Specijalistička poliklinika i savremena dijagnostika Kraljevo",
        "query": "poliklinika dijagnostika kraljevo medsana"
    },
    {
        "company": "Magnet Medic System",
        "url": "https://www.magnetmedicsystem.rs",
        "city": "Kraljevo",
        "role": "Dijagnostički centar, magnetna rezonanca i CT Kraljevo",
        "query": "dijagnosticki centar magnetna rezonanca kraljevo magnet medic"
    },
    {
        "company": "Moja Poliklinika",
        "url": "https://www.mojalabks.rs",
        "city": "Kruševac",
        "role": "Specijalistička poliklinika i laboratorijska dijagnostika Kruševac",
        "query": "poliklinika laboratorija dijagnostika krusevac mojalab"
    },
    {
        "company": "Dijagnostički centar Dr Lune",
        "url": "https://drlune.rs",
        "city": "Užice",
        "role": "Kompleksna radiološka dijagnostika i magnetna rezonanca Užice",
        "query": "dijagnosticki centar magnetna rezonanca uzice dr lune"
    },
    {
        "company": "Poliklinika Naše Zdravlje",
        "url": "https://www.zdravljepoliklinika.com",
        "city": "Valjevo",
        "role": "Poliklinika, dnevna bolnica i digitalna dijagnostika Valjevo",
        "query": "poliklinika bolnica dijagnostika valjevo nase zdravlje"
    },
    {
        "company": "Poliklinika Kuća Zdravlja",
        "url": "https://kucazdravlja.rs",
        "city": "Subotica",
        "role": "Specijalistička poliklinika i laboratorijski centar Subotica",
        "query": "poliklinika laboratorija subotica kuca zdravlja"
    },
    {
        "company": "Poliklinika Sente",
        "url": "https://poliklinikasente.com",
        "city": "Subotica",
        "role": "Poliklinika, interna medicina i radiološka dijagnostika Subotica",
        "query": "poliklinika subotica sente"
    },
    {
        "company": "Poliklinika NovaMed",
        "url": "https://novamed.rs",
        "city": "Subotica",
        "role": "Specijalistička poliklinika i dijagnostika Subotica",
        "query": "poliklinika dijagnostika subotica novamed"
    },
    {
        "company": "Poliklinika Radović",
        "url": "https://poliklinikaradovic.rs",
        "city": "Zrenjanin",
        "role": "Poliklinika, interna medicina i jednodnevna hirurgija Zrenjanin",
        "query": "poliklinika dijagnostika zrenjanin radovic"
    },
    {
        "company": "Poliklinika Dr Putnik",
        "url": "https://poliklinikadrputnik.com",
        "city": "Pančevo",
        "role": "Radiologija, magnetna rezonanca i internistička dijagnostika Pančevo",
        "query": "poliklinika magnetna rezonanca pancevo dr putnik"
    },
    {
        "company": "Nameštaj Detlić",
        "url": "https://www.namestajdetlic.rs",
        "city": "Užice",
        "role": "Izrada modernih kuhinja i nameštaja po meri Užice",
        "query": "kuhinje po meri namestaj uzice detlic"
    },
    {
        "company": "Enterijer Đokić",
        "url": "https://enterijerdjokic.rs",
        "city": "Valjevo",
        "role": "Projektovanje i izrada kuhinja po meri Valjevo",
        "query": "kuhinje po meri namestaj valjevo djokic"
    },
    {
        "company": "Apollo Nameštaj",
        "url": "https://namestajapollo.com",
        "city": "Kruševac",
        "role": "Izrada modernih kuhinja i ugradnog nameštaja po meri Kruševac",
        "query": "kuhinje po meri namestaj krusevac apollo"
    },
    {
        "company": "Kuhinje Lord",
        "url": "https://kuhinje.in.rs",
        "city": "Čačak",
        "role": "Izrada modernih kuhinja po meri i 3D dizajn Čačak",
        "query": "kuhinje po meri namestaj cacak kuhinje lord"
    },
    {
        "company": "IM Design 034",
        "url": "https://imdesign034.com",
        "city": "Kragujevac",
        "role": "Proizvodnja kuhinja i modernog nameštaja po meri",
        "query": "kuhinje po meri namestaj im design 034"
    },
    {
        "company": "Nove Kuhinje",
        "url": "https://nove.rs",
        "city": "Pančevo",
        "role": "Izrada luksuznih kuhinja i ugradnih plakara po meri Pančevo",
        "query": "kuhinje po meri plakari pancevo nove"
    },
    {
        "company": "Pametan Prostor",
        "url": "https://pametanprostor.rs",
        "city": "Pančevo",
        "role": "Izrada funkcionalnih kuhinja i enterijera po meri Pančevo",
        "query": "kuhinje po meri enterijer pancevo pametan prostor"
    },
    {
        "company": "Zoki Nameštaj",
        "url": "https://zokinamestaj.rs",
        "city": "Pančevo",
        "role": "Izrada kuhinja i pločastog nameštaja po meri Pančevo",
        "query": "kuhinje po meri namestaj pancevo zoki"
    },
    {
        "company": "Simoniks Nameštaj",
        "url": "https://simoniks.com",
        "city": "Subotica",
        "role": "Proizvodnja nameštaja i kuhinja po meri Subotica",
        "query": "kuhinje po meri namestaj subotica simoniks"
    },
    {
        "company": "Studio Soul Kitchen",
        "url": "https://studiosoulkitchen.rs",
        "city": "Sombor",
        "role": "Studio za izradu modernih kuhinja i enterijera po meri Sombor",
        "query": "kuhinje po meri studio soul kitchen sombor"
    },
    {
        "company": "Restoran Žen Šen",
        "url": "https://zensen.rs",
        "city": "Užice",
        "role": "Restoran i sala za proslave i svečanosti Užice",
        "query": "restoran sala za proslave uzice zen sen"
    },
    {
        "company": "Event Centar Sky",
        "url": "https://eventcentarsky.rs",
        "city": "Užice",
        "role": "Moderan event centar i sala za svadbe Užice",
        "query": "event centar sala za svadbe uzice sky"
    },
    {
        "company": "Restoran Naša Priča",
        "url": "https://restoran-nasaprica.rs",
        "city": "Užice",
        "role": "Restoran i svečana sala za venčanja i proslave Užice",
        "query": "restoran sala za vencanja proslave uzice nasa prica"
    },
    {
        "company": "Beli Dvor Čačak",
        "url": "https://belidvorcacak.rs",
        "city": "Čačak",
        "role": "Ekskluzivni event centar i sala za svadbe Čačak",
        "query": "event centar sala za svadbe vencanja cacak beli dvor"
    },
    {
        "company": "Konoba 32",
        "url": "https://konoba32.rs",
        "city": "Pančevo",
        "role": "Restoran i svečane sale za venčanja i proslave Pančevo",
        "query": "restoran sala za svadbe proslave pancevo konoba 32"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 195...\n")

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

print(f"\nTotal Qualified Candidates for Batch 195: {len(qualified)}")
for q in qualified:
    print(f"- {q['company']} ({q['city']}): {q['email']} | {q['url']}")
