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
        "company": "Poliklinika Dr Korkut",
        "url": "https://poliklinikakorkut.rs",
        "city": "Inđija",
        "role": "Specijalistička poliklinika i kardiološki pregledi Inđija",
        "query": "poliklinika kardiologija indjija dr korkut"
    },
    {
        "company": "R-Medica Pazova",
        "url": "https://rmedica.rs",
        "city": "Nova Pazova",
        "role": "Poliklinika, radiološka i ultrazvučna dijagnostika Nova Pazova",
        "query": "poliklinika radiologija nova pazova rmedica"
    },
    {
        "company": "Poliklinika Ramović",
        "url": "https://poliklinikaramovic.com",
        "city": "Novi Pazar",
        "role": "Specijalistička poliklinika i savremena laboratorijska dijagnostika Novi Pazar",
        "query": "poliklinika laboratorija novi pazar ramovic"
    },
    {
        "company": "Poliklinika Ars Medica",
        "url": "https://arsmedicanp.rs",
        "city": "Novi Pazar",
        "role": "Specijalistička poliklinika, interna medicina i hirurgija Novi Pazar",
        "query": "poliklinika novi pazar ars medica"
    },
    {
        "company": "Poliklinika Grlica",
        "url": "https://poliklinikagrlica.rs",
        "city": "Novi Pazar",
        "role": "Specijalistička poliklinika, kardiologija i pedijatrija Novi Pazar",
        "query": "poliklinika kardiologija novi pazar grlica"
    },
    {
        "company": "Park Poliklinika Čačak",
        "url": "https://parkpoliklinika.rs",
        "city": "Čačak",
        "role": "Specijalistička poliklinika, interna medicina i pedijatrija Čačak",
        "query": "poliklinika interna medicina cacak park poliklinika"
    },
    {
        "company": "Poliklinika Arhimed",
        "url": "https://poliklinika-arhimed.com",
        "city": "Čačak",
        "role": "Specijalistička poliklinika i savremeni medicinski pregledi Čačak",
        "query": "poliklinika cacak arhimed"
    },
    {
        "company": "Poliklinika Prima Medika",
        "url": "https://primamedika.rs",
        "city": "Gornji Milanovac",
        "role": "Specijalistička poliklinika, ultrazvučna i laboratorijska dijagnostika Gornji Milanovac",
        "query": "poliklinika dijagnostika gornji milanovac prima medika"
    },
    {
        "company": "Lukić Medica",
        "url": "https://lukicmedica.rs",
        "city": "Aranđelovac",
        "role": "Specijalistički medicinski centar i medicina rada Aranđelovac",
        "query": "poliklinika medicina rada arandjelovac lukic medica"
    },
    {
        "company": "Moderna Enterijeri",
        "url": "https://modernaenterijeri.rs",
        "city": "Čačak",
        "role": "Izrada luksuznih kuhinja i nameštaja po meri Čačak",
        "query": "kuhinje po meri namestaj cacak moderna enterijeri"
    },
    {
        "company": "Hotel Kruna Elegant",
        "url": "https://hotelkruna.com",
        "city": "Aranđelovac",
        "role": "Hotel, ekskluzivni restoran i svečane sale za svadbe Aranđelovac",
        "query": "hotel sala za svadbe vencanja proslave arandjelovac kruna"
    },
    {
        "company": "Nota Event Centar",
        "url": "https://notaevent.rs",
        "city": "Aranđelovac",
        "role": "Moderan event centar i svečana sala za svadbe i proslave Aranđelovac",
        "query": "event centar sala za svadbe proslave arandjelovac nota"
    },
    {
        "company": "Restoran Firenca 22",
        "url": "https://firenca22.com",
        "city": "Novi Pazar",
        "role": "Ekskluzivan restoran i sala za proslave i venčanja Novi Pazar",
        "query": "restoran sala za proslave vencanja novi pazar firenca"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 197...\n")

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

print(f"\nTotal Qualified Candidates for Batch 197: {len(qualified)}")
for q in qualified:
    print(f"- {q['company']} ({q['city']}): {q['email']} | {q['url']}")
