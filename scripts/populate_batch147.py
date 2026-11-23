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
        "company": "Dentalika",
        "url": "https://dentalika.rs",
        "email": "info@dentalika.rs",
        "contact_name": "Dentalika",
        "role": "Specijalistička stomatološka ordinacija Niš",
        "query": "stomatoloska ordinacija nis",
        "lighthouse_score": 40,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "NM Stomatologija",
        "url": "https://nmstomatologija.rs",
        "email": "office@nmstomatologija.rs",
        "contact_name": "NM Stomatologija",
        "role": "Estetska stomatologija i implantologija Niš",
        "query": "stomatoloska ordinacija nis",
        "lighthouse_score": 43,
        "lcp_ms": 5500,
        "tbt_ms": 570,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Vila Borova Zlatibor",
        "url": "https://vilaborova.com",
        "email": "office@vilaborova.com",
        "contact_name": "Vila Borova Zlatibor",
        "role": "Hotel i apartmani Zlatibor",
        "query": "hotel zlatibor apartmani smestaj",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 690,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Vila Jezero Kopaonik",
        "url": "https://vilajezero.rs",
        "email": "vilajezero@gmail.com",
        "contact_name": "Vila Jezero Kopaonik",
        "role": "Apart hotel i planinski smeštaj Kopaonik",
        "query": "apartmani kopaonik smestaj",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
        "tbt_ms": 660,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Apartmani Šumska Staza",
        "url": "https://divcibare-apartmani.rs",
        "email": "info@divcibare-apartmani.rs",
        "contact_name": "Apartmani Šumska Staza",
        "role": "Planinski apartmani i odmor Divčibare",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 147.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
