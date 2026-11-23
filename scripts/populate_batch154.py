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
        "company": "Dr Maja Stomatologija",
        "url": "https://drmaja.rs",
        "email": "ordinacijadrmaja@gmail.com",
        "contact_name": "Dr Maja Stomatologija",
        "role": "Stomatološka ordinacija Novi Beograd",
        "query": "stomatoloska ordinacija novi beograd",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 640,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Stomatološka Ordinacija Drobnjak",
        "url": "https://drobnjak.rs",
        "email": "dara.drobnjak@outlook.com",
        "contact_name": "Stomatološka Ordinacija Drobnjak",
        "role": "Specijalistička stomatološka ordinacija Novi Beograd",
        "query": "stomatoloska ordinacija novi beograd",
        "lighthouse_score": 42,
        "lcp_ms": 5500,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Stomatološka ordinacija Stefanović",
        "url": "https://stomatologijastefanovic.rs",
        "email": "ordinacijastefanovic@gmail.com",
        "contact_name": "Stomatološka ordinacija Stefanović",
        "role": "Stomatološka ordinacija Savski venac Beograd",
        "query": "stomatoloska ordinacija beograd savski venac",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 690,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "JAT Apartmani Kopaonik",
        "url": "https://jatapartmani.com",
        "email": "info@jatapartmani.com",
        "contact_name": "JAT Apartmani Kopaonik",
        "role": "Apartmanski kompleks i planinski hotel Kopaonik",
        "query": "apartmani kopaonik smestaj hotel",
        "lighthouse_score": 41,
        "lcp_ms": 5700,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Kraljevi Čardaci Spa",
        "url": "https://kraljevicardaci.com",
        "email": "reception@kraljevicardaci.com",
        "contact_name": "Kraljevi Čardaci Spa",
        "role": "Hotelsko-apartmanski kompleks i spa Kopaonik",
        "query": "hotel apartmani kopaonik spa smestaj",
        "lighthouse_score": 37,
        "lcp_ms": 6400,
        "tbt_ms": 710,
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 154.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
