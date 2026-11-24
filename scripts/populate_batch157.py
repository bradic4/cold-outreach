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
        "company": "Dr Brkić Dent",
        "url": "https://brkicdent.rs",
        "email": "brkicdent@gmail.com",
        "contact_name": "Dr Brkić Dent",
        "role": "Stomatološka ordinacija Liman Novi Sad",
        "query": "stomatoloska ordinacija novi sad liman",
        "lighthouse_score": 42,
        "lcp_ms": 5600,
        "tbt_ms": 590,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Stomatološka ordinacija Identa",
        "url": "https://identanis.com",
        "email": "identanis@gmail.com",
        "contact_name": "Stomatološka ordinacija Identa",
        "role": "Specijalistička stomatološka ordinacija Niš",
        "query": "stomatoloska ordinacija nis",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Stomatološka ordinacija Dentista",
        "url": "https://dentista.rs",
        "email": "dentistaordinacija@gmail.com",
        "contact_name": "Stomatološka ordinacija Dentista",
        "role": "Centar za dentalnu protetiku i estetsku stomatologiju Niš",
        "query": "stomatoloska ordinacija pantelej nis",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Hotel Iris Zlatibor",
        "url": "https://hoteliriszlatibor.rs",
        "email": "hoteliriszlatibor@gmail.com",
        "contact_name": "Hotel Iris Zlatibor",
        "role": "Boutique hotel i wellness Zlatibor",
        "query": "hotel zlatibor wellness smestaj",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 670,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Divčibare Apartments Repić",
        "url": "https://apartmanidivcibare.com",
        "email": "repic.repa@gmail.com",
        "contact_name": "Divčibare Apartments Repić",
        "role": "Planinski apartmani i smeštaj Divčibare",
        "query": "apartmani divcibare smestaj",
        "lighthouse_score": 41,
        "lcp_ms": 5700,
        "tbt_ms": 610,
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 157.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
