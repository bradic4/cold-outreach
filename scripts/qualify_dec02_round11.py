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

candidates_round11 = [
    {
        "company": "Stomatološka ordinacija Plešta Novi Sad",
        "url": "https://plesta.rs",
        "email": "plesta.office@gmail.com",
        "role": "Stomatološka ordinacija Novi Sad",
        "query": "stomatolog novi sad plesta",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Oluški-Ilić Novi Sad",
        "url": "https://ordinacijaoluskiilic.rs",
        "email": "ordinacijailic@gmail.com",
        "role": "Specijalistička stomatološka ordinacija Novi Sad",
        "query": "stomatolog novi sad oluski ilic",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Dr Dejan Stanišić Kragujevac",
        "url": "https://drdejanstanisic.co.rs",
        "email": "ordinacijadrstanisic@gmail.com",
        "role": "Stomatološka ordinacija Kragujevac",
        "query": "stomatolog kragujevac dejan stanisic",
        "niche": "poliklinika"
    },
    {
        "company": "Mirčić Dent Kragujevac",
        "url": "https://mircicdent.rs",
        "email": "mircic.stom@gmail.com",
        "role": "Stomatološka ordinacija Kragujevac",
        "query": "stomatolog kragujevac mircic dent",
        "niche": "poliklinika"
    },
    {
        "company": "Mijema Dent Kragujevac",
        "url": "https://mijemadent.rs",
        "email": "mijemadent@gmail.com",
        "role": "Stomatološka ordinacija Kragujevac",
        "query": "stomatolog kragujevac mijema dent",
        "niche": "poliklinika"
    },
    {
        "company": "Radovanović Family Dental Kragujevac",
        "url": "https://radovanovicfamilydental.rs",
        "email": "radovanovic.family.dental@gmail.com",
        "role": "Stomatološka ordinacija Kragujevac",
        "query": "stomatolog kragujevac radovanovic",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Zuvić Kragujevac",
        "url": "https://ordinacijazuvic.rs",
        "email": "ordinacijazuvic@gmail.com",
        "role": "Ordinacija za snimanje zuba Kragujevac",
        "query": "snimanje zuba kragujevac zuvic",
        "niche": "poliklinika"
    },
    {
        "company": "Tekstura Buro Zemun Beograd",
        "url": "https://teksturaburo.com",
        "email": "sales@teksturaburo.com",
        "role": "Izrada kuhinja po meri i garderobera Beograd",
        "query": "kuhinje po meri garderoberi zemun beograd tekstura buro",
        "niche": "namestaj"
    },
    {
        "company": "Crvena Jabuka Nameštaj Beograd",
        "url": "https://crvenajabuka.co.rs",
        "email": "namestaj@cjabuka.rs",
        "role": "Proizvodnja nameštaja i kuhinja po meri Beograd",
        "query": "namestaj po meri kuhinje beograd crvena jabuka",
        "niche": "namestaj"
    }
]

newly_qualified = []

for c in candidates_round11:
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
