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
        "company": "Belanović Dental",
        "url": "https://belanovicdental.rs",
        "email": "belanovic.dental@gmail.com",
        "contact_name": "Belanović Dental",
        "role": "Stomatološka ordinacija Grbavica Novi Sad",
        "query": "stomatoloska ordinacija novi sad grbavica",
        "lighthouse_score": 41,
        "lcp_ms": 5700,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "NS Dental",
        "url": "https://nsdental.rs",
        "email": "nsdental021@gmail.com",
        "contact_name": "NS Dental",
        "role": "Specijalistička stomatološka ordinacija Novi Sad",
        "query": "stomatoloska ordinacija novi sad",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 660,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Kosović Dental",
        "url": "https://kosovicdental.rs",
        "email": "kosovicdental@gmail.com",
        "contact_name": "Kosović Dental",
        "role": "Centar za dentalnu protetiku i estetiku Novi Sad",
        "query": "dental centar protetika novi sad",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 680,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "TARA Apartmani",
        "url": "https://taraapartmani.com",
        "email": "rezervacije@taraapartmani.com",
        "contact_name": "TARA Apartmani",
        "role": "Planinski apartmani i smeštaj Kaluđerske Bare Tara",
        "query": "apartmani tara kaluderske bare smestaj",
        "lighthouse_score": 42,
        "lcp_ms": 5500,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Apartmani Kopaonik Centar",
        "url": "https://apartmanikopaonikcentar.com",
        "email": "apartmanikopaonikcentar@gmail.com",
        "contact_name": "Apartmani Kopaonik Centar",
        "role": "Apartmani Vila Nikola Kopaonik centar",
        "query": "apartmani kopaonik centar vila nikola",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 156.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
