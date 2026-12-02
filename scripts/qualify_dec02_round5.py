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

candidates_round5 = [
    {
        "company": "Apostoloski Dental Centar Novi Beograd",
        "url": "https://apostoloskidental.rs",
        "email": "apostoloskidental@gmail.com",
        "role": "Stomatološka ordinacija Novi Beograd",
        "query": "stomatolog novi beograd apostoloski",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija MY DENT Novi Beograd",
        "url": "https://mydent.rs",
        "email": "stevangvozdenovic@gmail.com",
        "role": "Stomatološka ordinacija Novi Beograd",
        "query": "stomatolog novi beograd my dent",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Dr Maja Novi Beograd",
        "url": "https://drmaja.rs",
        "email": "ordinacijadrmaja@gmail.com",
        "role": "Stomatološka ordinacija Novi Beograd",
        "query": "stomatolog novi beograd dr maja",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Ninković Novi Beograd",
        "url": "https://stomatologijaninkovic.rs",
        "email": "stomatologijaninkovic@gmail.com",
        "role": "Stomatološka ordinacija Novi Beograd",
        "query": "stomatolog novi beograd ninkovic",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Sveti Kuzman i Damjan Beograd",
        "url": "https://svetikuzmanidamjan.rs",
        "email": "ordinacijasvetikuzmanidamjan@gmail.com",
        "role": "Kardiološka i internistička ordinacija Novi Beograd",
        "query": "kardiolog internista novi beograd sveti kuzman",
        "niche": "poliklinika"
    },
    {
        "company": "Creativ Design Beograd",
        "url": "https://creativdesign.rs",
        "email": "info@creativdesign.rs",
        "role": "Izrada kuhinja, plakara i nameštaja po meri Beograd",
        "query": "kuhinje po meri plakari beograd creativ design",
        "niche": "namestaj"
    },
    {
        "company": "SGPRO Kuhinje Batajnica Beograd",
        "url": "https://sgprokuhinje.rs",
        "email": "info@sgprokuhinje.rs",
        "role": "Izrada modernih kuhinja po meri Beograd",
        "query": "kuhinje po meri batajnica beograd sgpro",
        "niche": "namestaj"
    },
    {
        "company": "Dental SPA centar Niš",
        "url": "https://dentalspa.co.rs",
        "email": "office@dentalspa.co.rs",
        "role": "Specijalistička stomatološka ordinacija Niš",
        "query": "stomatolog ordinacija nis dental spa",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Jordačević Niš",
        "url": "https://jordacevic.com",
        "email": "info@jordacevic.com",
        "role": "Stomatološka ordinacija Niš",
        "query": "stomatolog ordinacija nis jordacevic",
        "niche": "poliklinika"
    },
    {
        "company": "Dental Clinic Milošević Niš",
        "url": "https://dentalclinicmilosevic.rs",
        "email": "info@dentalclinicmilosevic.rs",
        "role": "Dentalna klinika Niš",
        "query": "stomatolog klinika nis milosevic",
        "niche": "poliklinika"
    }
]

newly_qualified = []

for c in candidates_round5:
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
