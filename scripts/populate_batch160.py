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
        "company": "Stomatološka ordinacija Dr Isailović",
        "url": "https://drisailovic.rs",
        "email": "isailovic252@gmail.com",
        "contact_name": "Stomatološka ordinacija Dr Isailović",
        "role": "Specijalistička stomatološka ordinacija Šabac",
        "query": "stomatoloska ordinacija sabac",
        "lighthouse_score": 42,
        "lcp_ms": 5500,
        "tbt_ms": 580,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Stomatološka ordinacija Dr Filipović",
        "url": "https://drfilipovic.com",
        "email": "ordinacija@drfilipovic.com",
        "contact_name": "Stomatološka ordinacija Dr Filipović",
        "role": "Centar za stomatologiju i estetsku protetiku Šabac",
        "query": "stomatoloska ordinacija sabac centar",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Hotel Kocka Vrnjačka Banja",
        "url": "https://hotelkocka.rs",
        "email": "office@hotelkocka.rs",
        "contact_name": "Hotel Kocka Vrnjačka Banja",
        "role": "Garni hotel i spa Vrnjačka Banja",
        "query": "garni hotel spa vrnjacka banja smestaj",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Vila Vidikovac Gučevo",
        "url": "https://vilavidikovac-gucevo.rs",
        "email": "info@vilavidikovac-gucevo.rs",
        "contact_name": "Vila Vidikovac Gučevo",
        "role": "Planinska vila i apartmani Gučevo Banja Koviljača",
        "query": "vila gucevo banja koviljaca smestaj",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 680,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Apartmani Stančić Banja Koviljača",
        "url": "https://deluxeapartmani.rs",
        "email": "stancicapartman@gmail.com",
        "contact_name": "Apartmani Stančić Banja Koviljača",
        "role": "Deluxe apartmani i banjski smeštaj Banja Koviljača",
        "query": "deluxe apartmani banja koviljaca smestaj",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 160.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
