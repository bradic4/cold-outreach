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
        "company": "Stomatološka ordinacija Radosavljević",
        "url": "https://www.zubarkraljevo.com",
        "email": "stom.ordinacijaradosavljevic@gmail.com",
        "contact_name": "Stomatološka ordinacija Radosavljević",
        "role": "Specijalistička stomatološka ordinacija Kraljevo",
        "query": "stomatoloska ordinacija kraljevo zubarkraljevo",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Stomatologija Milosavljević",
        "url": "https://stomatologijamilosavljevic.com",
        "email": "info@stomatologijamilosavljevic.com",
        "contact_name": "Stomatologija Milosavljević",
        "role": "Stomatološka ordinacija i 3D ortopan centar Kraljevo",
        "query": "stomatoloska ordinacija kraljevo milosavljevic",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 670,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Dent In Plus",
        "url": "https://dentinplus.com",
        "email": "dent.in.plus@gmail.com",
        "contact_name": "Dent In Plus",
        "role": "Implant centar i estetska stomatologija Kraljevo",
        "query": "stomatoloska ordinacija kraljevo dent in plus",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
        "tbt_ms": 640,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Stara Planina Apartmani",
        "url": "https://staraplaninaapartmani.com",
        "email": "info@staraplaninaapartmani.com",
        "contact_name": "Stara Planina Apartmani",
        "role": "Portal i apartmanski smeštaj Stara Planina",
        "query": "apartmani stara planina smestaj",
        "lighthouse_score": 42,
        "lcp_ms": 5500,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Hotel Srebrno Jezero",
        "url": "https://hotelsrebrnojezero.rs",
        "email": "recepcija@hotelsrebrnojezero.rs",
        "contact_name": "Hotel Srebrno Jezero",
        "role": "Hotelski smeštaj i restoran Srebrno Jezero",
        "query": "hotel srebrno jezero smestaj",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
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
        "query": lead["query"],
        "variant": lead["variant"],
        "ab_variant": lead["ab_variant"],
        "subject": subj,
        "message": msg,
        "status": "ready"
    })

queue_path = os.path.join("data", "outreach_queue.csv")
os.makedirs(os.path.dirname(queue_path), exist_ok=True)

fieldnames = [
    "company", "url", "email", "contact_name", "first_name", "role",
    "lighthouse_score", "lcp_ms", "tbt_ms", "query", "variant",
    "ab_variant", "subject", "message", "status"
]

with open(queue_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Populated {len(rows)} leads into {queue_path}")
