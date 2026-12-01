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

candidates_round8 = [
    {
        "company": "LANISO Nameštaj Zvezdara",
        "url": "https://laniso.rs",
        "email": "laniso2020namestaj@gmail.com",
        "role": "Izrada kuhinja i plakara po meri Zvezdara Beograd",
        "query": "kuhinje po meri plakari zvezdara laniso",
        "niche": "namestaj"
    },
    {
        "company": "Steffes doo Zvezdara",
        "url": "https://steffes.rs",
        "email": "steffes.arilje@gmail.com",
        "role": "Izrada kuhinja i ugradnih plakara po meri Zvezdara Beograd",
        "query": "kuhinje po meri plakari zvezdara steffes",
        "niche": "namestaj"
    },
    {
        "company": "Nameštaj Po Meri Peđa Beograd",
        "url": "https://izradanamestajapomeri.com",
        "email": "pedjanamestajpomeri@gmail.com",
        "role": "Izrada nameštaja i kuhinja po meri Beograd",
        "query": "namestaj po meri kuhinje beograd pedja",
        "niche": "namestaj"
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

with open("scripts/pool_dec01.json", "w", encoding="utf-8") as f:
    json.dump(combined, f, ensure_ascii=False, indent=2)
