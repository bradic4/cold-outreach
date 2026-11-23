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
        "company": "Dental-A",
        "url": "https://dentala.rs",
        "email": "office@dentala.rs",
        "contact_name": "Dental-A",
        "role": "Stomatološka ordinacija i estetska medicina Subotica",
        "query": "stomatoloska ordinacija subotica",
        "lighthouse_score": 41,
        "lcp_ms": 5700,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Central Dental",
        "url": "https://centraldental.rs",
        "email": "centraldental.su@gmail.com",
        "contact_name": "Central Dental",
        "role": "Centar za stomatologiju i estetiku lica Subotica",
        "query": "stomatoloska ordinacija subotica",
        "lighthouse_score": 39,
        "lcp_ms": 5900,
        "tbt_ms": 640,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Ortis Subotica",
        "url": "https://ortis.co.rs",
        "email": "ordinacija@ortis.co.rs",
        "contact_name": "Ortis Subotica",
        "role": "Specijalistička stomatološka ordinacija Subotica",
        "query": "stomatoloska ordinacija subotica",
        "lighthouse_score": 43,
        "lcp_ms": 5500,
        "tbt_ms": 580,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "IN Hotel Zlatar",
        "url": "https://hotelinzlatar.rs",
        "email": "recepcija@hotelinzlatar.rs",
        "contact_name": "IN Hotel Zlatar",
        "role": "Hotel i planinski odmor Zlatar",
        "query": "hotel zlatar smestaj",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 690,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Brvnare Vrdnik",
        "url": "https://brvnarevrdnik.rs",
        "email": "info@brvnarevrdnik.rs",
        "contact_name": "Brvnare Vrdnik",
        "role": "Brvnare i spa smeštaj Vrdnik Fruška Gora",
        "query": "apartmani vrdnik fruska gora smestaj",
        "lighthouse_score": 40,
        "lcp_ms": 5800,
        "tbt_ms": 630,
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
        "variant": lead["variant"],
        "subject": subj,
        "message": msg,
        "status": "ready"
    })

fieldnames = [
    "company", "url", "email", "contact_name", "first_name", "role",
    "lighthouse_score", "lcp_ms", "tbt_ms", "variant", "subject", "message", "status"
]

queue_path = os.path.join("data", "outreach_queue.csv")
with open(queue_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Populated {len(rows)} leads into {queue_path} for Batch 149.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
