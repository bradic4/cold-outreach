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

candidates_round6 = [
    {
        "company": "Stomatološka ordinacija Dr Piščević Čačak",
        "url": "https://ortodentcacak.rs",
        "email": "info@ortodentcacak.rs",
        "role": "Specijalistička stomatološka ordinacija Čačak",
        "query": "stomatolog ortodoncija cacak piscevic",
        "niche": "poliklinika"
    },
    {
        "company": "Regen Clinic Čačak",
        "url": "https://regenclinicdrpejanovic.rs",
        "email": "regenclinic.cacak@gmail.com",
        "role": "Stomatološka i estetska klinika Čačak",
        "query": "stomatolog klinika cacak regen clinic",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Novaković Valjevo",
        "url": "https://dentnovakovic.rs",
        "email": "dentnovakovic@gmail.com",
        "role": "Stomatološka ordinacija Valjevo",
        "query": "stomatolog zubar valjevo novakovic",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Dr Putnik Pančevo",
        "url": "https://poliklinikadrputnik.com",
        "email": "office@poliklinikadrputnik.com",
        "role": "Privatna poliklinika Pančevo",
        "query": "poliklinika pancevo dr putnik",
        "niche": "poliklinika"
    },
    {
        "company": "Brend Nameštaj 016 Leskovac",
        "url": "https://namestaj-po-meri-leskovac.rs",
        "email": "brendnamestaj016@gmail.com",
        "role": "Izrada kuhinja, plakara i enterijera po meri Leskovac",
        "query": "namestaj po meri kuhinje leskovac brend",
        "niche": "namestaj"
    },
    {
        "company": "Nameštaj po meri Ivan Kruševac",
        "url": "https://namestajpomerikrusevac.rs",
        "email": "ivan240181@gmail.com",
        "role": "Izrada kuhinja i nameštaja po meri Kruševac",
        "query": "namestaj po meri kuhinje krusevac ivan",
        "niche": "namestaj"
    },
    {
        "company": "Sala Bojana Subotica",
        "url": "https://salabojana.com",
        "email": "info@salabojana.com",
        "role": "Svečana sala za svadbe i proslave Subotica",
        "query": "sala za svadbe subotica bojana",
        "niche": "sala za svadbe"
    },
    {
        "company": "Sala Dukat Subotica",
        "url": "https://saladukat.rs",
        "email": "67andrija@gmail.com",
        "role": "Svečana sala za svadbe i proslave Subotica",
        "query": "sala za svadbe subotica dukat",
        "niche": "sala za svadbe"
    },
    {
        "company": "Svečana sala Park Zrenjanin",
        "url": "https://svecanasalapark.rs",
        "email": "parksvecanasala@gmail.com",
        "role": "Svečana sala za svadbe i proslave Zrenjanin",
        "query": "sala za svadbe zrenjanin park",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Domaćin Zrenjanin",
        "url": "https://domacinzr.rs",
        "email": "info@domacinzr.rs",
        "role": "Restoran i prostor za proslave Zrenjanin",
        "query": "restoran proslave zrenjanin domacin",
        "niche": "sala za svadbe"
    },
    {
        "company": "Hotel Tamiš & Spa Pančevo",
        "url": "https://hoteltamis.com",
        "email": "frontoffice@hoteltamis.rs",
        "role": "Hotel i svečana sala za proslave i venčanja Pančevo",
        "query": "hotel sala za svadbe pancevo tamis",
        "niche": "sala za svadbe"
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

with open("scripts/pool_dec01.json", "w", encoding="utf-8") as f:
    json.dump(combined, f, ensure_ascii=False, indent=2)
