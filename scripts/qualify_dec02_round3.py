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

candidates_round3 = [
    {
        "company": "Poliklinika Dr Rončević Vračar",
        "url": "https://poliklinikadrrroncevic.rs",
        "email": "drroncevic@yahoo.com",
        "role": "Privatna poliklinika Vračar Beograd",
        "query": "poliklinika vracar beograd dr roncevic",
        "niche": "poliklinika"
    },
    {
        "company": "Pedijatrijska ordinacija Dr Aneta Jovanović",
        "url": "https://dranetajovanovic.rs",
        "email": "dranetajovanovic@gmail.com",
        "role": "Specijalistička pedijatrijska ordinacija Vračar Beograd",
        "query": "pedijatar vracar beograd dr aneta jovanovic",
        "niche": "poliklinika"
    },
    {
        "company": "Pedijatrijska ordinacija Cvetić Vračar",
        "url": "https://cveticordinacija.rs",
        "email": "cvetic.ordinacija@gmail.com",
        "role": "Pedijatrijska ordinacija Vračar Beograd",
        "query": "pedijatar vracar beograd cvetic",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Dr Mladenović Novi Sad",
        "url": "https://drmladenovic.com",
        "email": "mladenovic.stom@gmail.com",
        "role": "Stomatološka ordinacija Novi Sad",
        "query": "stomatolog novi sad dr mladenovic",
        "niche": "poliklinika"
    },
    {
        "company": "Art of Smile Novi Sad",
        "url": "https://artofsmile-stomatolog.rs",
        "email": "021stomatolog@gmail.com",
        "role": "Stomatološka ordinacija Novi Sad",
        "query": "stomatolog novi sad art of smile",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Dr Rakić Novi Sad",
        "url": "https://drrakic.com",
        "email": "drjrakic@gmail.com",
        "role": "Stomatološka ordinacija Novi Sad",
        "query": "stomatolog novi sad dr rakic",
        "niche": "poliklinika"
    },
    {
        "company": "Bravura Nameštaj po meri Beograd",
        "url": "https://bravura.rs",
        "email": "ca.bravura@gmail.com",
        "role": "Izrada luksuznog nameštaja i kuhinja po meri Beograd",
        "query": "namestaj po meri kuhinje beograd bravura",
        "niche": "namestaj"
    },
    {
        "company": "Tipo Enterijeri Batajnica Beograd",
        "url": "https://namestaj-po-meri.rs",
        "email": "milinkovic2709@gmail.com",
        "role": "Kuhinje po meri i američki plakari Beograd",
        "query": "kuhinje po meri plakari batajnica beograd tipo",
        "niche": "namestaj"
    },
    {
        "company": "Drvo Dekor Enterijer Vrčin Beograd",
        "url": "https://drvodekorenterijer.rs",
        "email": "tihomir.janicijevic@gmail.com",
        "role": "Kuhinje po meri i američki plakari Beograd",
        "query": "kuhinje po meri plakari vrcin beograd drvo dekor",
        "niche": "namestaj"
    },
    {
        "company": "Restoran za svadbe Dve Kule Zemun",
        "url": "https://restoranzaproslave.co.rs",
        "email": "restorandvekule@gmail.com",
        "role": "Restoran i svečane sale za svadbe Zemun Beograd",
        "query": "restoran sala za svadbe zemun beograd dve kule",
        "niche": "sala za svadbe"
    },
    {
        "company": "Smokvica Venčanja Beograd",
        "url": "https://smokvica.rs",
        "email": "smokvicavencanja@gmail.com",
        "role": "Organizacija venčanja i proslava Beograd",
        "query": "vencanja proslave beograd smokvica",
        "niche": "sala za svadbe"
    },
    {
        "company": "Epic Event Center Beograd",
        "url": "https://epicevents.rs",
        "email": "proeventteambg@gmail.com",
        "role": "Event centar za venčanja i proslave Beograd",
        "query": "event centar vencanja proslave beograd epic",
        "niche": "sala za svadbe"
    }
]

newly_qualified = []

for c in candidates_round3:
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
