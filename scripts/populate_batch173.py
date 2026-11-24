import csv
import os
import sys

sys.path.insert(0, "src")
from outreach.personalizer import Personalizer

history_file = os.path.join(".mp", "sent_emails_history.txt")
sent_history = set()
if os.path.exists(history_file):
    with open(history_file, "r", encoding="utf-8") as hf:
        sent_history = {line.strip().lower() for line in hf if line.strip()}

leads = [
    {
        "company": "Poliklinika Beograd Zvezdara",
        "url": "https://poliklinika-beograd.rs",
        "email": "info@poliklinika-beograd.rs",
        "contact_name": "Poliklinika Beograd Zvezdara",
        "role": "Privatna poliklinika i specijalistički medicinski centar Beograd",
        "query": "poliklinika beograd zvezdara",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Royal Estetska Plastična Hirurgija",
        "url": "https://www.estetskahirurgija.rs",
        "email": "info@estetskahirurgija.rs",
        "contact_name": "Royal Estetska Plastična Hirurgija",
        "role": "Klinika za estetsku i plastičnu hirurgiju Novi Beograd",
        "query": "estetska hirurgija beograd",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Kuhinje po meri 011",
        "url": "https://kuhinje-po-meri.rs",
        "email": "kuhinje011@gmail.com",
        "contact_name": "Kuhinje po meri 011",
        "role": "Izrada modernih kuhinja i plakara po meri Novi Beograd",
        "query": "kuhinje po meri novi beograd",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 630,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "MIADE Fabrika kuhinja",
        "url": "https://miade.rs",
        "email": "kuhinje@miade.rs",
        "contact_name": "MIADE Fabrika kuhinja",
        "role": "Fabrika i salon za izradu kuhinja po meri Beograd",
        "query": "kuhinje po meri beograd salon",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 670,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Event Centar S",
        "url": "https://eventcentars.rs",
        "email": "kontakt@eventcentars.rs",
        "contact_name": "Event Centar S",
        "role": "Event centar i sala za svadbe i proslave Zemun",
        "query": "event centar beograd zemun sala za proslave",
        "lighthouse_score": 42,
        "lcp_ms": 5600,
        "tbt_ms": 590,
        "variant": "A",
        "ab_variant": "A"
    }
]

rows = []
for lead in leads:
    em = lead["email"].lower().strip()
    dom = lead["url"].split("//")[-1].split("/")[0].replace("www.", "").lower().strip()
    if em in sent_history or dom in sent_history:
        print(f"Skipping already contacted: {lead['company']} ({em})")
        continue

    subj, msg = Personalizer.draft(lead)
    rows.append({
        "company": lead["company"],
        "url": lead["url"],
        "email": lead["email"],
        "contact_name": lead["contact_name"],
        "first_name": "",
        "role": lead["role"],
        "lighthouse_score": lead["lighthouse_score"],
        "lcp_ms": lead["lcp_ms"],
        "tbt_ms": lead["tbt_ms"],
        "query": lead["query"],
        "variant": lead["variant"],
        "ab_variant": lead["ab_variant"],
        "subject": subj,
        "message": msg,
        "status": "ready"
    })

queue_path = os.path.join("data", "outreach_queue.csv")
os.makedirs(os.path.dirname(queue_path), exist_ok=True)

fieldnames = [
    "company", "url", "email", "contact_name", "first_name", "role",
    "lighthouse_score", "lcp_ms", "tbt_ms", "query", "variant",
    "ab_variant", "subject", "message", "status"
]

with open(queue_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Populated {len(rows)} leads into {queue_path} for Batch 173.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
