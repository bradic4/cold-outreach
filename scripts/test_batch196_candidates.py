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
        "company": "Poliklinika Expert Medic",
        "url": "https://expertmedic.rs",
        "city": "Sremska Mitrovica",
        "role": "Specijalistička poliklinika i savremena dijagnostika Sremska Mitrovica",
        "query": "poliklinika dijagnostika sremska mitrovica expert medic"
    },
    {
        "company": "Poliklinika Rumedik",
        "url": "https://rumedik.rs",
        "city": "Ruma",
        "role": "Specijalistička poliklinika i ultrazvučna dijagnostika Ruma",
        "query": "poliklinika dijagnostika ruma rumedik"
    },
    {
        "company": "Poliklinika Nedić",
        "url": "https://poliklinikanedic.rs",
        "city": "Ruma",
        "role": "Specijalistička poliklinika i kardiološka dijagnostika Ruma",
        "query": "poliklinika kardiologija ruma nedic"
    },
    {
        "company": "Poliklinika Dr Višnjevac",
        "url": "https://poliklinikadrvisnjevac.rs",
        "city": "Inđija",
        "role": "Specijalistička poliklinika i 4D ultrazvučna dijagnostika Inđija",
        "query": "poliklinika dijagnostika indjija dr visnjevac"
    },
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
        "company": "Ordinacija Zdravlje",
        "url": "https://ordinacijazdravlje.rs",
        "city": "Stara Pazova",
        "role": "Specijalistička ordinacija, digitalna radiologija i interna medicina Stara Pazova",
        "query": "ordinacija radiologija stara pazova zdravlje"
    },
    {
        "company": "Poliklinika Cukanić",
        "url": "https://poliklinikacukanic.com",
        "city": "Vršac",
        "role": "Radiologija, magnetna rezonanca, CT i poliklinika Vršac",
        "query": "poliklinika magnetna rezonanca vrsac cukanic"
    },
    {
        "company": "Poliklinika Sveti Gral",
        "url": "https://svetigral.rs",
        "city": "Smederevo",
        "role": "Specijalistička poliklinika i savremena dijagnostika Smederevo",
        "query": "poliklinika dijagnostika smederevo sveti gral"
    },
    {
        "company": "Poliklinika Materna Nova",
        "url": "https://maternanova.rs",
        "city": "Požarevac",
        "role": "Specijalistička poliklinika i radiološka dijagnostika Požarevac",
        "query": "poliklinika dijagnostika pozarevac materna nova"
    },
    {
        "company": "Skener Centar Požarevac",
        "url": "https://dcskenercentar.rs",
        "city": "Požarevac",
        "role": "Radiološko-dijagnostički centar, magnetna rezonanca i CT Požarevac",
        "query": "dijagnosticki centar magnetna rezonanca pozarevac dc skener centar"
    },
    {
        "company": "Srem Dekor",
        "url": "https://sremdekor.rs",
        "city": "Sremska Mitrovica",
        "role": "Izrada modernih kuhinja i nameštaja po meri Sremska Mitrovica",
        "query": "kuhinje po meri namestaj sremska mitrovica srem dekor"
    },
    {
        "company": "Soul Design Enterijer",
        "url": "https://souldesignenterijer.com",
        "city": "Ruma",
        "role": "Projektovanje i izrada modernih kuhinja i enterijera po meri Ruma",
        "query": "kuhinje po meri enterijer ruma soul design"
    },
    {
        "company": "Stolarija Hrast",
        "url": "https://stolarijahrast.rs",
        "city": "Sremska Mitrovica",
        "role": "Izrada luksuznih kuhinja po meri i enterijera",
        "query": "kuhinje po meri namestaj stolarija hrast"
    },
    {
        "company": "MD Tim 026",
        "url": "https://mdtim026.rs",
        "city": "Smederevo",
        "role": "Projektovanje i proizvodnja kuhinja po meri Smederevo",
        "query": "kuhinje po meri namestaj smederevo md tim 026"
    },
    {
        "company": "Vimeks Nameštaj",
        "url": "https://vimeks.rs",
        "city": "Smederevo",
        "role": "Proizvodnja modernih kuhinja i pločastog nameštaja po meri Smederevo",
        "query": "kuhinje po meri namestaj smederevo vimeks"
    },
    {
        "company": "Vila Atina",
        "url": "https://vilaatina.com",
        "city": "Stara Pazova",
        "role": "Restorani i luksuzne svečane sale za svadbe i proslave Stara Pazova",
        "query": "restoran sala za svadbe proslave stara pazova vila atina"
    },
    {
        "company": "Salaš Isailovi",
        "url": "https://salas-isailovi.rs",
        "city": "Sremska Mitrovica",
        "role": "Autentičan salaš i prostor za svadbe i proslave Sremska Mitrovica",
        "query": "salas restoran za svadbe proslave sremska mitrovica isailovi"
    },
    {
        "company": "Hotel Srbija Vršac",
        "url": "https://hotelsrbija.rs",
        "city": "Vršac",
        "role": "Hotel i ekskluzivne banket sale za svadbe i proslave Vršac",
        "query": "hotel banket sala za svadbe vencanja vrsac srbija"
    },
    {
        "company": "Restoran Megdan",
        "url": "https://restoranmegdan.com",
        "city": "Požarevac",
        "role": "Restoran i svečana sala za proslave i svadbe Požarevac",
        "query": "restoran sala za proslave svadbe pozarevac megdan"
    },
    {
        "company": "Restoran Izvor",
        "url": "https://restoranizvor.rs",
        "city": "Požarevac",
        "role": "Restoran i sale za svečanosti, svadbe i veselja Požarevac",
        "query": "restoran sala za svadbe proslave pozarevac izvor"
    },
    {
        "company": "Restoran Vinceia",
        "url": "https://vinceia.rs",
        "city": "Smederevo",
        "role": "Restoran i svečana sala za svadbe i proslave Smederevo",
        "query": "restoran sala za svadbe proslave smederevo vinceia"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 196...\n")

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
        for sub in ["/kontakt", "/kontakt/", "/contact", "/contact-us", "/o-nama", "/rezervacije", "/restoran", "/lokacija"]:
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

print(f"\nTotal Qualified Candidates for Batch 196: {len(qualified)}")
for q in qualified:
    print(f"- {q['company']} ({q['city']}): {q['email']} | {q['url']}")
