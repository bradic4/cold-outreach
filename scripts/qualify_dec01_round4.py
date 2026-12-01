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

candidates_round4 = [
    {
        "company": "Stomatološka ordinacija Identa Niš",
        "url": "https://identanis.com",
        "email": "identanis@gmail.com",
        "role": "Stomatološka ordinacija Niš",
        "query": "stomatolog ordinacija nis identa",
        "niche": "poliklinika"
    },
    {
        "company": "Dental Studio Aleksandar Niš",
        "url": "https://dentalstudioaleksandar.rs",
        "email": "dentalstudioaleksandar@gmail.com",
        "role": "Dental studio Niš",
        "query": "stomatolog dental studio nis aleksandar",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Dentista Niš",
        "url": "https://dentista.rs",
        "email": "dentistaordinacija@gmail.com",
        "role": "Stomatološka ordinacija Niš",
        "query": "stomatolog ordinacija nis dentista",
        "niche": "poliklinika"
    },
    {
        "company": "Erić Dental Centar Pančevo",
        "url": "https://zubarpancevo.com",
        "email": "ericdentalcentar013@gmail.com",
        "role": "Stomatološki centar Pančevo",
        "query": "stomatolog zubar pancevo eric dental",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Misaljević Pančevo",
        "url": "https://dentalmisaljevic.com",
        "email": "info@dentalmisaljevic.com",
        "role": "Stomatološka ordinacija Pančevo",
        "query": "stomatolog ordinacija pancevo misaljevic",
        "niche": "poliklinika"
    },
    {
        "company": "Nikodent Medic Pančevo",
        "url": "https://nikodent.rs",
        "email": "info@nikodent.rs",
        "role": "Stomatološka ordinacija Pančevo",
        "query": "stomatolog ordinacija pancevo nikodent",
        "niche": "poliklinika"
    },
    {
        "company": "Central Dental & Aesthetics Subotica",
        "url": "https://centraldental.rs",
        "email": "centraldental.su@gmail.com",
        "role": "Stomatologija i estetika Subotica",
        "query": "stomatolog estetika subotica central dental",
        "niche": "poliklinika"
    },
    {
        "company": "Dentax Subotica",
        "url": "https://dentax.rs",
        "email": "dr.milan.kosanovic@gmail.com",
        "role": "Stomatološka ordinacija Subotica",
        "query": "stomatolog zubar subotica dentax",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Eskulap Subotica",
        "url": "https://eskulap-subotica.com",
        "email": "eskulapsu@gmail.com",
        "role": "Stomatološka ordinacija Subotica",
        "query": "stomatolog ordinacija subotica eskulap",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološki centar NorDent Subotica",
        "url": "https://nordent.rs",
        "email": "info@nordent.rs",
        "role": "Stomatološki centar Subotica",
        "query": "stomatolog centar subotica nordent",
        "niche": "poliklinika"
    },
    {
        "company": "Dr Ilić Femma Health Novi Sad",
        "url": "https://drilic.rs",
        "email": "ordinacijadrilic@gmail.com",
        "role": "Ginekološka ordinacija Novi Sad",
        "query": "ginekolog ordinacija novi sad dr ilic",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Ejlejtija Novi Sad",
        "url": "https://ordinacijaejlejtija.com",
        "email": "beofemina@gmail.com",
        "role": "Ginekološka ordinacija Novi Sad",
        "query": "ginekolog ordinacija novi sad ejlejtija",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Todorović Novi Sad",
        "url": "https://ordinacijatodorovic.com",
        "email": "info@ordinacijatodorovic.com",
        "role": "Ginekološka ordinacija Novi Sad",
        "query": "ginekolog ordinacija novi sad todorovic",
        "niche": "poliklinika"
    },
    {
        "company": "Ginekološka ordinacija Demetra Kragujevac",
        "url": "https://ginekologijademetra.com",
        "email": "office@ginekologijademetra.com",
        "role": "Ginekološko-akušerska ordinacija Kragujevac",
        "query": "ginekolog ordinacija kragujevac demetra",
        "niche": "poliklinika"
    },
    {
        "company": "Specijalistička bolnica Nikolov Kragujevac",
        "url": "https://bolnicanikolov.rs",
        "email": "bolnicanikolov@gmail.com",
        "role": "Specijalistička ginekološka bolnica Kragujevac",
        "query": "ginekologija bolnica kragujevac nikolov",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Medilek Čačak",
        "url": "https://medilek.rs",
        "email": "branko.milenkovic@medilek.rs",
        "role": "Specijalna bolnica i poliklinika Čačak",
        "query": "poliklinika bolnica cacak medilek",
        "niche": "poliklinika"
    },
    {
        "company": "Carpe Diem Event Center Beograd",
        "url": "https://carpediem.co.rs",
        "email": "sales@carpediem.co.rs",
        "role": "Restoran i event centar za svadbe i proslave Novi Beograd",
        "query": "event centar sala za svadbe novi beograd carpe diem",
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

with open("scripts/pool_dec01.json", "w", encoding="utf-8") as f:
    json.dump(combined, f, ensure_ascii=False, indent=2)
