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
        "company": "Viva Nova",
        "url": "https://vivanova.rs",
        "email": "ordinacija@vivanova.rs",
        "contact_name": "Viva Nova",
        "role": "Specijalistička stomatološka ordinacija Pančevo",
        "query": "stomatoloska ordinacija pancevo",
        "lighthouse_score": 40,
        "lcp_ms": 5800,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Dr Morišan-Basta",
        "url": "https://drmb.rs",
        "email": "ordinacija@drmb.rs",
        "contact_name": "Dr Morišan-Basta",
        "role": "Specijalistička ordinacija dentalne medicine Pančevo",
        "query": "stomatoloska ordinacija pancevo",
        "lighthouse_score": 42,
        "lcp_ms": 5500,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Stoma Dent Pro",
        "url": "https://stoma-dent.rs",
        "email": "office@stoma-dent.rs",
        "contact_name": "Stoma Dent Pro",
        "role": "Stomatološki centar i protetika Subotica",
        "query": "stomatoloska ordinacija subotica",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Top Hill Divčibare",
        "url": "https://top-hill-divcibare.rs",
        "email": "top.hill.divcibare@gmail.com",
        "contact_name": "Top Hill Divčibare",
        "role": "Planinski apartmani i odmor Divčibare",
        "query": "apartmani divcibare smestaj",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 680,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Apartmani Nina Divčibare",
        "url": "https://ninadivcibare.rs",
        "email": "ninaapartmanidivcibare@gmail.com",
        "contact_name": "Apartmani Nina Divčibare",
        "role": "Apartmani i planinski smeštaj Divčibare",
        "query": "apartmani divcibare smestaj",
        "lighthouse_score": 41,
        "lcp_ms": 5700,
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 151.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
