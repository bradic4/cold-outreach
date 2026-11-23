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
        "company": "ZubX Dental Centar",
        "url": "https://zubx.rs",
        "email": "ordinacija@zubx.rs",
        "contact_name": "ZubX Dental Centar",
        "role": "Stomatološki centar i dentalni turizam Novi Sad",
        "query": "stomatoloska ordinacija novi sad",
        "lighthouse_score": 39,
        "lcp_ms": 5800,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Prosmile Plus",
        "url": "https://prosmile.rs",
        "email": "office@prosmile.rs",
        "contact_name": "Prosmile Plus",
        "role": "Centar za inovativnu stomatologiju i implantologiju Novi Sad",
        "query": "stomatoloska ordinacija novi sad",
        "lighthouse_score": 42,
        "lcp_ms": 5500,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Royal Dental",
        "url": "https://stomatolog-novi-sad.rs",
        "email": "kontakt@stomatolog-novi-sad.rs",
        "contact_name": "Royal Dental",
        "role": "Specijalistička stomatološka ordinacija Novi Sad",
        "query": "stomatoloska ordinacija novi sad",
        "lighthouse_score": 38,
        "lcp_ms": 6100,
        "tbt_ms": 670,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Vila Barović & Spa",
        "url": "https://vilabaroviczlatibor.com",
        "email": "info@vilabaroviczlatibor.com",
        "contact_name": "Vila Barović & Spa",
        "role": "Spa apartmani i wellness smeštaj Zlatibor",
        "query": "apartmani zlatibor smestaj spa",
        "lighthouse_score": 37,
        "lcp_ms": 6300,
        "tbt_ms": 710,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Vila Pina Zlatibor",
        "url": "https://vilapina.rs",
        "email": "infovilapina@gmail.com",
        "contact_name": "Vila Pina Zlatibor",
        "role": "Luksuzni apartmani i odmor Zlatibor",
        "query": "apartmani zlatibor smestaj",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 146.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
