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
if os.path.exists("scripts/pool_dec01.json"):
    existing_pool = json.load(open("scripts/pool_dec01.json", encoding="utf-8"))

seen_emails = {p["email"].strip().lower() for p in existing_pool}
seen_domains = {p["url"].split("//")[-1].split("/")[0].replace("www.", "").lower() for p in existing_pool}

candidates_round7 = [
    {
        "company": "Stomatološka poliklinika Panakeia Banovo Brdo",
        "url": "https://panakeia.rs",
        "email": "info@panakeia.rs",
        "role": "Stomatološka poliklinika Banovo Brdo Beograd",
        "query": "stomatoloska poliklinika banovo brdo panakeia",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Dr Bisa Banković",
        "url": "https://bisabankovic.com",
        "email": "drbisaban@gmail.com",
        "role": "Stomatološka ordinacija Čukarica Beograd",
        "query": "stomatolog cukarica beograd bisa bankovic",
        "niche": "poliklinika"
    },
    {
        "company": "Dentocratia Stomatološka ordinacija",
        "url": "https://dentocratia.rs",
        "email": "office@dentocratia.rs",
        "role": "Stomatološka ordinacija Banovo Brdo Beograd",
        "query": "stomatolog banovo brdo dentocratia",
        "niche": "poliklinika"
    },
    {
        "company": "ArDental Plus Banovo Brdo",
        "url": "https://ardentalplus.rs",
        "email": "ordinacija@ardentalplus.rs",
        "role": "Stomatološka ordinacija Banovo Brdo Beograd",
        "query": "stomatolog banovo brdo ardental plus",
        "niche": "poliklinika"
    },
    {
        "company": "Dr Stefan Gardašević Banovo Brdo",
        "url": "https://drgardasevic.com",
        "email": "info@drgardasevic.com",
        "role": "Stomatološka ordinacija Banovo Brdo Beograd",
        "query": "stomatolog banovo brdo dr gardasevic",
        "niche": "poliklinika"
    },
    {
        "company": "Specijalistička ordinacija Morača",
        "url": "https://moraca.rs",
        "email": "kontakt@moraca.rs",
        "role": "Specijalistička stomatološka ordinacija Beograd",
        "query": "stomatolog ordinacija beograd moraca",
        "niche": "poliklinika"
    },
    {
        "company": "Zdravstvena ustanova MR Čukarica",
        "url": "https://mrcukarica.com",
        "email": "zavodcukarica@gmail.com",
        "role": "Poliklinika i dijagnostika Čukarica Beograd",
        "query": "poliklinika dijagnostika cukarica beograd",
        "niche": "poliklinika"
    },
    {
        "company": "Stelar Medic Čukarica",
        "url": "https://stelarmedic.rs",
        "email": "info@stelarmedic.rs",
        "role": "Lekarska ordinacija Čukarica Beograd",
        "query": "lekarska ordinacija cukarica beograd stelar medic",
        "niche": "poliklinika"
    },
    {
        "company": "Pedijatrijska ordinacija Čika doktorka",
        "url": "https://cikadoktorka.rs",
        "email": "cikadoktorka@yahoo.com",
        "role": "Pedijatrijska ordinacija Novi Beograd",
        "query": "pedijatar novi beograd cika doktorka",
        "niche": "poliklinika"
    },
    {
        "company": "Pediatric Team Novi Beograd",
        "url": "https://pediatricteam.rs",
        "email": "ordinacija@pediatricteam.rs",
        "role": "Specijalistička pedijatrijska ordinacija Novi Beograd",
        "query": "pedijatar novi beograd pediatric team",
        "niche": "poliklinika"
    },
    {
        "company": "SANS Medic Novi Beograd",
        "url": "https://sansmedic.rs",
        "email": "pedijatrija@sansmedic.rs",
        "role": "Pedijatrijski centar Novi Beograd",
        "query": "pedijatar novi beograd sans medic",
        "niche": "poliklinika"
    },
    {
        "company": "Ginekološka ordinacija Palmotićeva NBGD",
        "url": "https://palmoticevanbgd.com",
        "email": "ordinacija@palmoticevanbgd.com",
        "role": "Ginekološka ordinacija Zemun Beograd",
        "query": "ginekolog zemun beograd palmoticeva",
        "niche": "poliklinika"
    },
    {
        "company": "Ginekološka ordinacija Eva Zemun",
        "url": "https://ordinacijaeva.com",
        "email": "ordinacijaeva@gmail.com",
        "role": "Ginekološko-akušerska ordinacija Zemun",
        "query": "ginekolog zemun ordinacija eva",
        "niche": "poliklinika"
    },
    {
        "company": "Ginekološka ordinacija Mitrović Zemun",
        "url": "https://gaomitrovic.rs",
        "email": "gaomitrovic@yahoo.com",
        "role": "Ginekološko-akušerska ordinacija Zemun",
        "query": "ginekolog zemun ordinacija mitrovic",
        "niche": "poliklinika"
    },
    {
        "company": "O2 Medical Centar Zemun",
        "url": "https://o2medicalcentar.rs",
        "email": "poliklinika@o2medicalcentar.rs",
        "role": "Poliklinika Zemun Beograd",
        "query": "poliklinika zemun o2 medical",
        "niche": "poliklinika"
    },
    {
        "company": "BIG Enterijeri Beograd",
        "url": "https://bigenterijeri.rs",
        "email": "bigenterijeri@gmail.com",
        "role": "Projektovanje i izrada kuhinja i nameštaja po meri Beograd",
        "query": "kuhinje po meri namestaj beograd big enterijeri",
        "niche": "namestaj"
    },
    {
        "company": "Zelix Nameštaj Beograd",
        "url": "https://zelix.rs",
        "email": "office@zelix.rs",
        "role": "Izrada ekskluzivnog nameštaja i kuhinja po meri Beograd",
        "query": "namestaj po meri kuhinje beograd zelix",
        "niche": "namestaj"
    },
    {
        "company": "Majstor za Kuhinje Beograd",
        "url": "https://majstorzakuhinje.rs",
        "email": "stojakovicmax@gmail.com",
        "role": "Izrada kuhinjskih elemenata i plakara po meri Beograd",
        "query": "kuhinje po meri plakari beograd majstor",
        "niche": "namestaj"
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

with open("scripts/pool_dec01.json", "w", encoding="utf-8") as f:
    json.dump(combined, f, ensure_ascii=False, indent=2)
