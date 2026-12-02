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

candidates_round4 = [
    {
        "company": "Stomatološka ordinacija Pavlović Vračar",
        "url": "https://stomatolog-beograd.rs",
        "email": "drirena.pavlovic@gmail.com",
        "role": "Stomatološka ordinacija Vračar Beograd",
        "query": "stomatolog vracar beograd pavlovic",
        "niche": "poliklinika"
    },
    {
        "company": "BioDent-Marković Vračar",
        "url": "https://biodentmarkovicbgd.rs",
        "email": "biodentmarkovicbgd@gmail.com",
        "role": "Stomatološka ordinacija Vračar Beograd",
        "query": "stomatolog vracar beograd biodent markovic",
        "niche": "poliklinika"
    },
    {
        "company": "Dental House Vračar",
        "url": "https://dentalhousevracar.com",
        "email": "dentalhouse.bg@gmail.com",
        "role": "Stomatološka ordinacija Vračar Beograd",
        "query": "stomatolog vracar beograd dental house",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Žikić D. Novi Sad",
        "url": "https://poliklinikazikicd.rs",
        "email": "ordinacijazikicd@gmail.com",
        "role": "Privatna poliklinika Novi Sad",
        "query": "poliklinika novi sad zikic",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Cardios Novi Sad",
        "url": "https://cardiosnovisad.rs",
        "email": "cardiosnovisad@gmail.com",
        "role": "Poliklinika za kardiologiju Novi Sad",
        "query": "poliklinika kardiologija novi sad cardios",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika GoG Novi Sad",
        "url": "https://poliklinikagog.rs",
        "email": "poliklinika.gogss@gmail.com",
        "role": "Privatna poliklinika Novi Sad",
        "query": "poliklinika novi sad gog",
        "niche": "poliklinika"
    },
    {
        "company": "MC Poliklinika Zoričić Novi Sad",
        "url": "https://mcpoliklinika.com",
        "email": "mcpoliklinikazoricic@gmail.com",
        "role": "Privatna poliklinika Novi Sad",
        "query": "poliklinika novi sad mc zoricic",
        "niche": "poliklinika"
    },
    {
        "company": "MC Poliklinika Kovačević Novi Sad",
        "url": "https://mckovacevic.rs",
        "email": "mcordinacijakovacevic@gmail.com",
        "role": "Privatna poliklinika Novi Sad",
        "query": "poliklinika novi sad mc kovacevic",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Primarijus Novi Sad",
        "url": "https://primarijus.rs",
        "email": "ordinacijaprimarijus@gmail.com",
        "role": "Ordinacija opšte medicine Novi Sad",
        "query": "ordinacija opsta medicina novi sad primarijus",
        "niche": "poliklinika"
    },
    {
        "company": "Center of Integrative Medicine Novi Sad",
        "url": "https://cim.rs",
        "email": "cimordinacija@gmail.com",
        "role": "Specijalistička ordinacija Novi Sad",
        "query": "ordinacija integrativna medicina novi sad cim",
        "niche": "poliklinika"
    },
    {
        "company": "Pedijatrijska ordinacija Bambi Novi Sad",
        "url": "https://ordinacijabambi.rs",
        "email": "ordinacija.bambi@gmail.com",
        "role": "Pedijatrijska ordinacija Novi Sad",
        "query": "pedijatar novi sad bambi",
        "niche": "poliklinika"
    },
    {
        "company": "Enterijer84 Beograd",
        "url": "https://enterijer84.rs",
        "email": "enterijer84@gmail.com",
        "role": "Projektovanje i izrada kuhinja i nameštaja po meri Beograd",
        "query": "kuhinje po meri namestaj beograd enterijer84",
        "niche": "namestaj"
    },
    {
        "company": "Modest Enterijer Beograd",
        "url": "https://modestenterijer.rs",
        "email": "modestenterijer@gmail.com",
        "role": "Kuhinje po meri i plakari Beograd",
        "query": "kuhinje po meri plakari beograd modest enterijer",
        "niche": "namestaj"
    },
    {
        "company": "Top Nameštaj po Meri",
        "url": "https://topnamestajpomeri.rs",
        "email": "topnamestajpomeri@gmail.com",
        "role": "Izrada kuhinja i nameštaja po meri Srbija",
        "query": "kuhinje po meri namestaj srbija",
        "niche": "namestaj"
    },
    {
        "company": "Salaš Stanković Sečanj",
        "url": "https://salasstankovic.com",
        "email": "info@salasstankovic.com",
        "role": "Salaš i prostor za venčanja i proslave Vojvodina",
        "query": "salas vencanja proslave vojvodina secanj stankovic",
        "niche": "sala za svadbe"
    },
    {
        "company": "Salaš Isailovi",
        "url": "https://salas-isailovi.rs",
        "email": "salas.isailovi@gmail.com",
        "role": "Salaš za privatne proslave i venčanja",
        "query": "salas vencanja proslave vojvodina isailovi",
        "niche": "sala za svadbe"
    },
    {
        "company": "Hotel Vojvodina Zrenjanin",
        "url": "https://hotel-vojvodina.rs",
        "email": "zlatko.lojpur@hotel-vojvodina.rs",
        "role": "Hotelske svečane sale za svadbe Zrenjanin",
        "query": "hotel sala za svadbe zrenjanin vojvodina",
        "niche": "sala za svadbe"
    },
    {
        "company": "Hotel Šumadija Beograd",
        "url": "https://hotelsumadija.rs",
        "email": "info@hotelsumadija.rs",
        "role": "Hotel i sala za venčanja Beograd",
        "query": "hotel sala za vencanja beograd sumadija",
        "niche": "sala za svadbe"
    }
]

newly_qualified = []

for c in candidates_round4:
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
