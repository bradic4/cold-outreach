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
        "company": "Dream Smile Clinic Pančevo",
        "url": "https://ordinacijadreamsmile.com",
        "email": "ordinacijadreamsmile@gmail.com",
        "contact_name": "Dream Smile Clinic Pančevo",
        "role": "Centar za savremenu i estetsku stomatologiju Pančevo",
        "query": "stomatoloska ordinacija pancevo centar dream smile",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Erić Dental Centar Pančevo",
        "url": "https://zubarpancevo.com",
        "email": "ericdentalcentar013@gmail.com",
        "contact_name": "Erić Dental Centar Pančevo",
        "role": "Specijalistička stomatološka ordinacija Pančevo",
        "query": "stomatoloska ordinacija pancevo zubar eric",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 680,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Nikodent Medic Pančevo",
        "url": "https://nikodent.rs",
        "email": "info@nikodent.rs",
        "contact_name": "Nikodent Medic Pančevo",
        "role": "Centar za dentalnu protetiku i hirurgiju Pančevo",
        "query": "stomatoloska ordinacija pancevo nikodent",
        "lighthouse_score": 42,
        "lcp_ms": 5500,
        "tbt_ms": 570,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Lotus Apartmani Vrdnik",
        "url": "https://lotus.rs",
        "email": "apartmani.lotus@gmail.com",
        "contact_name": "Lotus Apartmani Vrdnik",
        "role": "Banja Vrdnik luksuzni apartmani i spa Fruška Gora",
        "query": "apartmani banja vrdnik lotus smestaj",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Apartmani Anonim Vrdnik",
        "url": "https://apartmanianonim.rs",
        "email": "apartmanianonim@gmail.com",
        "contact_name": "Apartmani Anonim Vrdnik",
        "role": "Vrdnik Residence premium apartmani i banjski odmor",
        "query": "apartmani vrdnik residence smestaj",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 162.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
