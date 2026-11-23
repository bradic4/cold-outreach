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
        "company": "HappyDent",
        "url": "https://happydent.co.rs",
        "email": "office@happydent.co.rs",
        "contact_name": "HappyDent",
        "role": "Stomatološka ordinacija i estetska stomatologija Kragujevac",
        "query": "stomatoloska ordinacija kragujevac",
        "lighthouse_score": 42,
        "lcp_ms": 5600,
        "tbt_ms": 590,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Dr Rakić Stomatologija",
        "url": "https://drrakic.co.rs",
        "email": "ordinacijadrrakic@gmail.com",
        "contact_name": "Dr Rakić Stomatologija",
        "role": "Privatna stomatološka ordinacija Kragujevac",
        "query": "stomatoloska ordinacija kragujevac",
        "lighthouse_score": 39,
        "lcp_ms": 5900,
        "tbt_ms": 640,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Vila Splendor",
        "url": "https://vilasplendor.rs",
        "email": "vilasplendor@gmail.com",
        "contact_name": "Vila Splendor",
        "role": "Luksuzni apartmani i spa smeštaj Vrnjačka Banja",
        "query": "apartmani vrnjacka banja smestaj",
        "lighthouse_score": 38,
        "lcp_ms": 6100,
        "tbt_ms": 670,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Hotel Tara",
        "url": "https://hoteltara.rs",
        "email": "info@hoteltara.rs",
        "contact_name": "Hotel Tara",
        "role": "Planinski hotel i smeštaj Tara",
        "query": "hotel tara planina smestaj",
        "lighthouse_score": 40,
        "lcp_ms": 5800,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Vila Vila Divčibare",
        "url": "https://vilaviladivcibare.rs",
        "email": "vilaviladivcibare@gmail.com",
        "contact_name": "Vila Vila Divčibare",
        "role": "Planinska vila i apartmani Divčibare",
        "query": "vila apartmani divcibare smestaj",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 148.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
