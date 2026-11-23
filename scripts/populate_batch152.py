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
        "company": "ProDental Centar",
        "url": "https://prodentalvracar.rs",
        "email": "info@prodentalcentar.co.rs",
        "contact_name": "ProDental Centar",
        "role": "Stomatološki centar i estetska stomatologija Vračar Beograd",
        "query": "stomatoloska ordinacija vracar beograd",
        "lighthouse_score": 41,
        "lcp_ms": 5700,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Novadent Dental Centre",
        "url": "https://novadent.rs",
        "email": "info@novadent.rs",
        "contact_name": "Novadent Dental Centre",
        "role": "Dentalni centar i implantologija Novi Beograd",
        "query": "stomatoloska ordinacija novi beograd",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Apostoloski Dental Centar",
        "url": "https://apostoloskidental.rs",
        "email": "apostoloskidental@gmail.com",
        "contact_name": "Apostoloski Dental Centar",
        "role": "Specijalistička stomatološka ordinacija Novi Beograd",
        "query": "stomatoloska ordinacija novi beograd",
        "lighthouse_score": 42,
        "lcp_ms": 5500,
        "tbt_ms": 580,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Apart Hotel Woodside",
        "url": "https://aparthotelwoodside.rs",
        "email": "office@aparthotelwoodside.rs",
        "contact_name": "Apart Hotel Woodside",
        "role": "Apart hotel i spa smeštaj Kopaonik",
        "query": "apartmani kopaonik hotel smestaj",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 690,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Vila Trag Kopaonik",
        "url": "https://vilatrag.rs",
        "email": "office@vilatrag.rs",
        "contact_name": "Vila Trag Kopaonik",
        "role": "Planinska vila i apartmani Kopaonik",
        "query": "apartmani kopaonik vila smestaj",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 152.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
