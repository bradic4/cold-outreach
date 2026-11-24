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
        "company": "Dorćol Dental",
        "url": "https://dorcoldental.com",
        "email": "dorcoldental@gmail.com",
        "contact_name": "Dorćol Dental",
        "role": "Centar za stomatologiju i dentalni turizam Dorćol Beograd",
        "query": "stomatoloska ordinacija beograd dorcol",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "BelDental Vračar",
        "url": "https://bel-dental.com",
        "email": "info.beldental@gmail.com",
        "contact_name": "BelDental Vračar",
        "role": "Specijalistička stomatološka ordinacija Vračar Beograd",
        "query": "stomatoloska ordinacija vracar beograd beldental",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 680,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Stomatološka ordinacija Prof dr Biočanin",
        "url": "https://biocanin.rs",
        "email": "prof.dr.biocanin@gmail.com",
        "contact_name": "Stomatološka ordinacija Prof dr Biočanin",
        "role": "Specijalistička stomatološka ordinacija Palilula Beograd",
        "query": "stomatoloska ordinacija beograd palilula",
        "lighthouse_score": 42,
        "lcp_ms": 5500,
        "tbt_ms": 570,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Zlatibor Rezidencija",
        "url": "https://zlatibor-rezidencija.rs",
        "email": "info@zlatibor-rezidencija.rs",
        "contact_name": "Zlatibor Rezidencija",
        "role": "Luksuzni apartmani i spa rezidencija Zlatibor",
        "query": "apartmani zlatibor rezidencija smestaj",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Vila Romantika Zlatibor",
        "url": "https://romantika.rs",
        "email": "info@romantika.rs",
        "contact_name": "Vila Romantika Zlatibor",
        "role": "Boutique vila i planinski apartmani Zlatibor",
        "query": "vila romantika zlatibor smestaj",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 165.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
