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

candidates = [
    {
        "company": "Poliklinika Vračar Beograd",
        "url": "https://poliklinikavracar.rs",
        "email": "info@poliklinikavracar.rs",
        "role": "Privatna poliklinika Vračar Beograd",
        "query": "poliklinika vracar beograd",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Smile Time Novi Sad",
        "url": "https://smiletime-ns.com",
        "email": "smiletime.rs@gmail.com",
        "role": "Stomatološka ordinacija Grbavica Novi Sad",
        "query": "stomatolog grbavica novi sad smile time",
        "niche": "poliklinika"
    },
    {
        "company": "Dental Centar Amidžić Novi Sad",
        "url": "https://dentalcentaramidzic.com",
        "email": "info@dentalcentaramidzic.com",
        "role": "Dentalni centar Novi Sad",
        "query": "stomatolog dental centar novi sad amidzic",
        "niche": "poliklinika"
    },
    {
        "company": "Dental Centar Mirković Novi Sad",
        "url": "https://dentalcentarmirkovic.com",
        "email": "info@dentalcentarmirkovic.com",
        "role": "Dentalni centar Novi Sad",
        "query": "stomatolog dental centar novi sad mirkovic",
        "niche": "poliklinika"
    },
    {
        "company": "Restoran sala Simonida Kragujevac",
        "url": "https://salasimonida.rs",
        "email": "salasimonida@gmail.com",
        "role": "Restoran i svečana sala za svadbe Kragujevac",
        "query": "sala za svadbe kragujevac simonida",
        "niche": "sala za svadbe"
    },
    {
        "company": "Woodland Resort Kragujevac",
        "url": "https://woodland.rs",
        "email": "office@woodland.rs",
        "role": "Event centar i svečane sale Kragujevac",
        "query": "sala za svadbe event centar kragujevac woodland",
        "niche": "sala za svadbe"
    },
    {
        "company": "Hotel Kragujevac",
        "url": "https://hotelkragujevac.com",
        "email": "restoran@hotelkragujevac.com",
        "role": "Hotelski restoran i svečane sale Kragujevac",
        "query": "hotel sala za svadbe kragujevac",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Casa Kragujevac",
        "url": "https://casa-kg.com",
        "email": "office@casa-kg.com",
        "role": "Restoran za proslave Kragujevac",
        "query": "restoran proslave kragujevac casa",
        "niche": "sala za svadbe"
    },
    {
        "company": "Taverna Faro Kragujevac",
        "url": "https://tavernafarokragujevac.rs",
        "email": "tavernafarokragujevac@gmail.com",
        "role": "Restoran i prostor za proslave Kragujevac",
        "query": "restoran proslave kragujevac taverna faro",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Bagdala Kruševac",
        "url": "https://restoranbagdala.com",
        "email": "office@restoranbagdala.com",
        "role": "Restoran i svečana sala Kruševac",
        "query": "restoran sala za svadbe krusevac bagdala",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Lunar Lux Kruševac",
        "url": "https://restoranlunar.rs",
        "email": "office@restoranlunar.rs",
        "role": "Velika banket sala za svadbe Kruševac",
        "query": "sala za svadbe proslave krusevac lunar",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Babiko EX Kruševac",
        "url": "https://babikoex.rs",
        "email": "babikoex@gmail.com",
        "role": "Restoran i svečana sala Kruševac",
        "query": "sala za svadbe krusevac babiko",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Konak Kruševac",
        "url": "https://konak.rs",
        "email": "info@konak.rs",
        "role": "Restoran i svečana sala Kruševac",
        "query": "sala za svadbe krusevac konak",
        "niche": "sala za svadbe"
    },
    {
        "company": "Major Enterijer Čukarica",
        "url": "https://major.rs",
        "email": "salon@major.rs",
        "role": "Izrada kuhinja, plakara i nameštaja po meri Čukarica Beograd",
        "query": "kuhinje po meri namestaj cukarica beograd major",
        "niche": "namestaj"
    },
    {
        "company": "Opšta bolnica Sveti Jovan Zrenjanin",
        "url": "https://sveti-jovan.com",
        "email": "obsvetijovan@gmail.com",
        "role": "Privatna opšta bolnica Zrenjanin",
        "query": "privatna bolnica urologija ginekologija zrenjanin sveti jovan",
        "niche": "poliklinika"
    }
]

qualified = []
seen_emails = set()
seen_domains = set()

for c in candidates:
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
    qualified.append(c)
    print(f"VALID [{len(qualified)}]: {c['company']} -> {em}")

print(f"\nTOTAL QUALIFIED: {len(qualified)}")
with open("scripts/pool_dec02.json", "w", encoding="utf-8") as f:
    json.dump(qualified, f, ensure_ascii=False, indent=2)
