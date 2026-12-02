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

candidates_round10 = [
    {
        "company": "Me Denta Vračar Beograd",
        "url": "https://me-denta.com",
        "email": "office@me-denta.com",
        "role": "Stomatološka ordinacija Vračar Beograd",
        "query": "stomatolog vracar beograd me denta",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Vuković Voždovac",
        "url": "https://ordinacijavukovic.rs",
        "email": "info@ordinacijavukovic.rs",
        "role": "Stomatološka ordinacija Voždovac Beograd",
        "query": "stomatolog vozdovac beograd vukovic",
        "niche": "poliklinika"
    },
    {
        "company": "Philia Dental Voždovac Beograd",
        "url": "https://philiadental.com",
        "email": "info@philiadental.com",
        "role": "Stomatološka ordinacija Voždovac Beograd",
        "query": "stomatolog vozdovac beograd philia dental",
        "niche": "poliklinika"
    },
    {
        "company": "Stevan Bajilov Nameštaj po meri Novi Sad",
        "url": "https://stevanbajilov.rs",
        "email": "stevanbajilov@gmail.com",
        "role": "Izrada kuhinja po meri i plakara Novi Sad",
        "query": "kuhinje po meri plakari novi sad bajilov",
        "niche": "namestaj"
    }
]

newly_qualified = []

for c in candidates_round10:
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
