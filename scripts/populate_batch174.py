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
        "company": "MC Poliklinika",
        "url": "https://www.mcpoliklinika.com",
        "email": "mcpoliklinikazoricic@gmail.com",
        "contact_name": "MC Poliklinika",
        "role": "Poliklinika i internističko-hirurški centar Novi Sad",
        "query": "poliklinika novi sad zoricic",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Human",
        "url": "https://poliklinikahuman.rs",
        "email": "info@poliklinikahuman.rs",
        "contact_name": "Poliklinika Human",
        "role": "Privatna poliklinika i laboratorijska dijagnostika Niš",
        "query": "poliklinika nis human",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 670,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Creativ Design",
        "url": "https://creativdesign.rs",
        "email": "info@creativdesign.rs",
        "contact_name": "Creativ Design",
        "role": "Izrada luksuznih kuhinja i nameštaja po meri Beograd",
        "query": "kuhinje po meri namestaj beograd creativ design",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "PELE Prostor za proslave",
        "url": "https://pele.rs",
        "email": "info@pele.rs",
        "contact_name": "PELE Prostor za proslave",
        "role": "Prostor za proslave i event centar Novi Beograd",
        "query": "prostor za proslave novi beograd pele event centar",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
        "tbt_ms": 640,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Barutana",
        "url": "https://barutananovisad.rs",
        "email": "barutanabymuseum@gmail.com",
        "contact_name": "Restoran Barutana",
        "role": "Sala za svadbe i proslave Petrovaradin Novi Sad",
        "query": "restoran sala za svadbe novi sad barutana",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 174.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
