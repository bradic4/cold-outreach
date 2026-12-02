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

candidates_round6 = [
    {
        "company": "Nameštaj Hajduk Subotica",
        "url": "https://namestajhajduk.rs",
        "email": "viktor.hajduk1997@gmail.com",
        "role": "Proizvodnja kuhinja i nameštaja po meri Subotica",
        "query": "namestaj po meri kuhinje subotica hajduk",
        "niche": "namestaj"
    },
    {
        "company": "Show Room Enterijer Novi Sad",
        "url": "https://showroomenterijer.rs",
        "email": "borislavrailic@gmail.com",
        "role": "Izrada kuhinja po meri i američkih plakara Novi Sad",
        "query": "kuhinje po meri plakari novi sad show room",
        "niche": "namestaj"
    },
    {
        "company": "Rational Nameštaj Novi Sad",
        "url": "https://rational-namestaj.rs",
        "email": "rationalns@gmail.com",
        "role": "Projektovanje i izrada kuhinja i plakara Novi Sad",
        "query": "kuhinje po meri plakari novi sad rational",
        "niche": "namestaj"
    },
    {
        "company": "Stolarija Dražić Kać Novi Sad",
        "url": "https://stolarija-drazic.rs",
        "email": "stolarijadrazic@gmail.com",
        "role": "Izrada kuhinja po meri i stolarije Novi Sad",
        "query": "kuhinje po meri stolarija novi sad drazic",
        "niche": "namestaj"
    },
    {
        "company": "Suvenir Event Centar Novi Sad",
        "url": "https://fiesta-event.rs",
        "email": "info@fiesta-event.rs",
        "role": "Event centar i sala za svadbe Novi Sad",
        "query": "event centar sala za svadbe novi sad suvenir fiesta",
        "niche": "sala za svadbe"
    },
    {
        "company": "Specijalistička ordinacija Milenković Beograd",
        "url": "https://drmilenkovic.com",
        "email": "info@drmilenkovic.com",
        "role": "Specijalistička ginekološka ordinacija Beograd",
        "query": "ginekolog ordinacija beograd milenkovic",
        "niche": "poliklinika"
    },
    {
        "company": "Specijalna ginekološka bolnica Beograd",
        "url": "https://bolnicabeograd.rs",
        "email": "info@bolnicabeograd.rs",
        "role": "Specijalna ginekološka bolnica Novi Beograd",
        "query": "ginekologija bolnica novi beograd",
        "niche": "poliklinika"
    },
    {
        "company": "Gemma Clinic Beograd",
        "url": "https://gemmaclinic.rs",
        "email": "office@gemmaclinic.rs",
        "role": "Specijalna bolnica za ginekologiju Beograd",
        "query": "ginekologija bolnica beograd gemma clinic",
        "niche": "poliklinika"
    },
    {
        "company": "Tesla Medical Group Beograd",
        "url": "https://teslamedical.rs",
        "email": "office@teslamedical.rs",
        "role": "Poliklinika i ginekologija Beograd na vodi",
        "query": "poliklinika ginekologija beograd tesla medical",
        "niche": "poliklinika"
    },
    {
        "company": "Specijalna bolnica Intermedicus Bis",
        "url": "https://intermedicusbis.rs",
        "email": "office@intermedicusbis.rs",
        "role": "Specijalna bolnica za ginekologiju Novi Beograd",
        "query": "ginekologija bolnica novi beograd intermedicus bis",
        "niche": "poliklinika"
    },
    {
        "company": "Ginekološka ordinacija Iv Medic Vračar",
        "url": "https://ivmedic.rs",
        "email": "ivmedicvracar@gmail.com",
        "role": "Specijalistička ginekološka ordinacija Vračar Beograd",
        "query": "ginekolog vracar beograd iv medic",
        "niche": "poliklinika"
    },
    {
        "company": "Ginekološka ordinacija Dr Biljana Živaljević",
        "url": "https://drzivaljevic.com",
        "email": "biljanazivaljevic@gmail.com",
        "role": "Ginekološka ordinacija Vračar Beograd",
        "query": "ginekolog vracar beograd zivaljevic",
        "niche": "poliklinika"
    }
]

newly_qualified = []

for c in candidates_round6:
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
