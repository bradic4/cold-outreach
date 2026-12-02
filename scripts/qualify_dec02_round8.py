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

candidates_round8 = [
    {
        "company": "All Dent Stari grad Beograd",
        "url": "https://alldent.rs",
        "email": "alldent.beograd@gmail.com",
        "role": "Stomatološka ordinacija Stari grad Beograd",
        "query": "stomatolog stari grad beograd all dent",
        "niche": "poliklinika"
    },
    {
        "company": "House of Smile Stari grad Beograd",
        "url": "https://houseofsmile.rs",
        "email": "smilehouseofsmile@gmail.com",
        "role": "Stomatološka ordinacija Stari grad Beograd",
        "query": "stomatolog stari grad beograd house of smile",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Dr Nikola Popović",
        "url": "https://ordinacija42.rs",
        "email": "ordinacija42@gmail.com",
        "role": "Stomatološka ordinacija Stari grad Beograd",
        "query": "stomatolog stari grad beograd nikola popovic",
        "niche": "poliklinika"
    },
    {
        "company": "Dental Manufaktura Dr Medojević",
        "url": "https://drmedojevic.rs",
        "email": "drmedojevic@gmail.com",
        "role": "Stomatološka ordinacija Stari grad Beograd",
        "query": "stomatolog stari grad beograd medojevic",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija QUEEN Savski venac",
        "url": "https://dentaltourism.rs",
        "email": "stomatologija.info@gmail.com",
        "role": "Stomatološka ordinacija Savski venac Beograd",
        "query": "stomatolog savski venac beograd queen",
        "niche": "poliklinika"
    },
    {
        "company": "Lena Dent BG Palilula",
        "url": "https://lenadent.rs",
        "email": "lenadentbg@gmail.com",
        "role": "Stomatološka ordinacija Palilula Beograd",
        "query": "stomatolog palilula beograd lena dent",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Prof. dr Biočanin",
        "url": "https://biocanin.rs",
        "email": "prof.dr.biocanin@gmail.com",
        "role": "Stomatološka ordinacija Palilula Beograd",
        "query": "stomatolog palilula beograd biocanin",
        "niche": "poliklinika"
    },
    {
        "company": "Ginekološka ordinacija Ginnea 011 Beograd",
        "url": "https://drpecic.rs",
        "email": "ginnea011@gmail.com",
        "role": "Specijalistička ginekološko-akušerska ordinacija Beograd",
        "query": "ginekolog ordinacija beograd ginnea 011",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Petronijević Beograd",
        "url": "https://ordinacija-petronijevic.rs",
        "email": "ordinacija.petronijevic@gmail.com",
        "role": "Ginekološko-akušerska ordinacija Zvezdara Beograd",
        "query": "ginekolog zvezdara beograd petronijevic",
        "niche": "poliklinika"
    },
    {
        "company": "Laeda Medical Vračar",
        "url": "https://laedamedical.rs",
        "email": "laedaaestheticcenter@gmail.com",
        "role": "Estetska dermatologija i nega kože Vračar Beograd",
        "query": "dermatologija estetska medicina vracar beograd laeda",
        "niche": "poliklinika"
    },
    {
        "company": "Stolarska radionica Milošević Novi Beograd",
        "url": "https://djstolar.rs",
        "email": "dj.stolar1978@gmail.com",
        "role": "Izrada kuhinja, plakara i nameštaja po meri Novi Beograd",
        "query": "kuhinje po meri plakari novi beograd milosevic",
        "niche": "namestaj"
    },
    {
        "company": "DARCOM Kuhinje Voždovac",
        "url": "https://darcomkuhinje.rs",
        "email": "darcomkuhinje@gmail.com",
        "role": "Kuhinje po meri i američki plakari Voždovac Beograd",
        "query": "kuhinje po meri plakari vozdovac beograd darcom",
        "niche": "namestaj"
    },
    {
        "company": "Biro 51 Nameštaj po meri Beograd",
        "url": "https://biro51.rs",
        "email": "arh.biro51@gmail.com",
        "role": "Projektovanje i izrada nameštaja po meri Beograd",
        "query": "namestaj po meri kuhinje beograd biro 51",
        "niche": "namestaj"
    },
    {
        "company": "Ilić Enterijer Beograd",
        "url": "https://ilicenterijer.rs",
        "email": "ilicmilosrs@gmail.com",
        "role": "Kuhinje po meri i ugradni plakari Beograd",
        "query": "kuhinje po meri plakari beograd ilic enterijer",
        "niche": "namestaj"
    },
    {
        "company": "Wedding Gilles Beograd",
        "url": "https://restoran-za-svadbe.rs",
        "email": "wedding.gilles@gmail.com",
        "role": "Sala za venčanja i svečane proslave Beograd",
        "query": "sala za svadbe vencanja beograd wedding gilles",
        "niche": "sala za svadbe"
    },
    {
        "company": "Poliklinika Mirabiliss Niš",
        "url": "https://poliklinika-mirabiliss.rs",
        "email": "info@poliklinika-mirabiliss.rs",
        "role": "Privatna poliklinika Niš",
        "query": "poliklinika nis mirabiliss",
        "niche": "poliklinika"
    }
]

newly_qualified = []

for c in candidates_round8:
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
