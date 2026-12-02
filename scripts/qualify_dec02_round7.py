import os
import sys
import json
import dns.resolver

sys.path.insert(0, "src")
from outreach.mailer import verify_mailbox_smtp

history_file = os.path.join(".mp", "sent_emails_history.txt")
sent_history = set()
if os.path.exists(history_file):
    with open(history_file, "r", encoding="utf-8") as hf:
        sent_history = {line.strip().lower() for line in hf if line.strip()}

existing_pool = []
if os.path.exists("scripts/pool_dec02.json"):
    existing_pool = json.load(open("scripts/pool_dec02.json", encoding="utf-8"))

seen_emails = {p["email"].strip().lower() for p in existing_pool}
seen_domains = {p["url"].split("//")[-1].split("/")[0].replace("www.", "").lower() for p in existing_pool}

candidates_round7 = [
    {
        "company": "Implant Centar Dr Stojanović Zemun",
        "url": "https://drstojanovic.co.rs",
        "email": "ordinacija.stojanovic@gmail.com",
        "role": "Stomatološka ordinacija Zemun Beograd",
        "query": "stomatolog implantologija zemun beograd stojanovic",
        "niche": "poliklinika"
    },
    {
        "company": "Janković Dental Tim Zemun",
        "url": "https://jankovicdentaltim.rs",
        "email": "beogradstomatolog@gmail.com",
        "role": "Stomatološka ordinacija Zemun Beograd",
        "query": "stomatolog zemun beograd jankovic",
        "niche": "poliklinika"
    },
    {
        "company": "Neosmile Zemun",
        "url": "https://neosmile.rs",
        "email": "ordinacija.neosmile@gmail.com",
        "role": "Stomatološka ordinacija Zemun Beograd",
        "query": "stomatolog zemun beograd neosmile",
        "niche": "poliklinika"
    },
    {
        "company": "B Dental Dr Đukić Zemun",
        "url": "https://bdental.rs",
        "email": "dentalbzemun@gmail.com",
        "role": "Stomatološka ordinacija Zemun Beograd",
        "query": "stomatolog zemun beograd b dental",
        "niche": "poliklinika"
    },
    {
        "company": "Alta Dent Zemun",
        "url": "https://altadent.co.rs",
        "email": "altadentzemun@gmail.com",
        "role": "Stomatološka ordinacija Zemun Beograd",
        "query": "stomatolog zemun beograd alta dent",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Kolak Zvezdara",
        "url": "https://ordinacijakolak.com",
        "email": "ordinacijakolak@gmail.com",
        "role": "Stomatološka ordinacija Zvezdara Beograd",
        "query": "stomatolog zvezdara beograd kolak",
        "niche": "poliklinika"
    },
    {
        "company": "AM Ortodent Voždovac",
        "url": "https://amortodent.rs",
        "email": "aleksandra.mitic84@gmail.com",
        "role": "Stomatološka ordinacija Voždovac Beograd",
        "query": "stomatolog vozdovac beograd am ortodent",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Medicor Novi Beograd",
        "url": "https://medicor.rs",
        "email": "medicor.rs@gmail.com",
        "role": "Privatna poliklinika Novi Beograd",
        "query": "poliklinika novi beograd medicor",
        "niche": "poliklinika"
    },
    {
        "company": "Endokrinološka ordinacija EndoSam",
        "url": "https://endosam.rs",
        "email": "ordinacija.samardzic@gmail.com",
        "role": "Specijalistička endokrinološka ordinacija Novi Beograd",
        "query": "endokrinolog novi beograd endosam",
        "niche": "poliklinika"
    },
    {
        "company": "VN Medical Novi Beograd",
        "url": "https://vnmedical.rs",
        "email": "vnmedical.ordinacija@gmail.com",
        "role": "Lekarska ordinacija Novi Beograd",
        "query": "ordinacija novi beograd vn medical",
        "niche": "poliklinika"
    },
    {
        "company": "Drvolux Nameštaj po meri Beograd",
        "url": "https://drvolux.rs",
        "email": "office@drvolux.rs",
        "role": "Projektovanje i izrada nameštaja i kuhinja po meri Beograd",
        "query": "namestaj po meri kuhinje beograd drvolux",
        "niche": "namestaj"
    },
    {
        "company": "Restoran Vedrik Niš",
        "url": "https://restoranvedrik.rs",
        "email": "restoranvedrik@gmail.com",
        "role": "Restoran i etno sala za proslave Niš",
        "query": "restoran proslave nis vedrik",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Rezidencija 1999 Kragujevac",
        "url": "https://rezidencija1999.rs",
        "email": "rezidencijarestoran@gmail.com",
        "role": "Restoran za proslave Kragujevac",
        "query": "restoran proslave kragujevac rezidencija",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Tradicija Kragujevac",
        "url": "https://restorantradicija.rs",
        "email": "restorantradicija@gmail.com",
        "role": "Restoran za proslave i okupljanja Kragujevac",
        "query": "restoran proslave kragujevac tradicija",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Petrović Čačak",
        "url": "https://restoran-petrovic.rs",
        "email": "restoran.petrovic2009@gmail.com",
        "role": "Restoran i sala za veselja Čačak",
        "query": "restoran sala za svadbe cacak petrovic",
        "niche": "sala za svadbe"
    },
    {
        "company": "FizioPraktik HM Novi Sad",
        "url": "https://fiziopraktik.rs",
        "email": "fiziopraktik@gmail.com",
        "role": "Centar za fizikalnu terapiju Novi Sad",
        "query": "fizikalna terapija novi sad fiziopraktik",
        "niche": "poliklinika"
    },
    {
        "company": "Reumatologija Dr Ivica Jeremić Beograd",
        "url": "https://reumatologija.rs",
        "email": "reumatologija.bg@gmail.com",
        "role": "Ordinacija za fizikalnu medicinu i reumatologiju Beograd",
        "query": "reumatolog fizikalna medicina beograd",
        "niche": "poliklinika"
    },
    {
        "company": "ASAP Fizioterapija Beograd",
        "url": "https://asap.rs",
        "email": "asap.beograd@gmail.com",
        "role": "Centar za fizikalnu terapiju i rehabilitaciju Beograd",
        "query": "fizikalna terapija rehabilitacija beograd asap",
        "niche": "poliklinika"
    }
]

newly_qualified = []

for c in candidates_round7:
    em = c["email"].strip().lower()
    url = c["url"].strip()
    dom = url.split("//")[-1].split("/")[0].replace("www.", "").lower()

    if em in sent_history or dom in sent_history:
        print(f"Skipping (already sent): {em} / {dom}")
        continue
    if em in seen_emails or dom in seen_domains:
        print(f"Skipping (duplicate in list): {em} / {dom}")
        continue

    mail_domain = em.split("@")[-1]
    try:
        answers = dns.resolver.resolve(mail_domain, "MX")
        if not answers:
            print(f"MX failed for {mail_domain}")
            continue
    except Exception as e:
        print(f"DNS MX error for {mail_domain}: {e}")
        continue

    try:
        smtp_ok = verify_mailbox_smtp(em, "ivanbradic.biz@gmail.com")
        if not smtp_ok:
            print(f"SMTP rejected: {em}")
            continue
    except Exception as e:
        print(f"SMTP check error {em}: {e}")
        continue

    seen_emails.add(em)
    seen_domains.add(dom)
    newly_qualified.append(c)
    print(f"VALID [{len(newly_qualified)}]: {c['company']} -> {em}")

combined = existing_pool + newly_qualified
print(f"\nPREVIOUS: {len(existing_pool)} + NEW: {len(newly_qualified)} = TOTAL COMBINED: {len(combined)}")

with open("scripts/pool_dec02.json", "w", encoding="utf-8") as f:
    json.dump(combined, f, ensure_ascii=False, indent=2)
