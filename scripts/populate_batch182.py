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
        "company": "Poliklinika Consilium MP",
        "url": "https://www.consilium.co.rs",
        "email": "consiliummp@gmail.com",
        "contact_name": "Poliklinika Consilium MP",
        "role": "Specijalistička poliklinika i savremena dijagnostika Sombor",
        "query": "poliklinika sombor consilium mp",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Sanitas Klinik",
        "url": "https://www.sanitasklinik.com",
        "email": "info@sanitasklinik.com",
        "contact_name": "Sanitas Klinik",
        "role": "Privatna poliklinika, laboratorija i specijalistički pregledi Jagodina",
        "query": "poliklinika jagodina sanitas klinik",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Gibec Design",
        "url": "https://gibecdesign.rs",
        "email": "info@gibecdesign.rs",
        "contact_name": "Gibec Design",
        "role": "Izrada modernih kuhinja i nameštaja po meri Jagodina",
        "query": "kuhinje po meri namestaj jagodina gibec design",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Hill Hotel & Event Sala",
        "url": "https://hill-hotel.com",
        "email": "office@hill-hotel.com",
        "contact_name": "Hill Hotel & Event Sala",
        "role": "Hotel i ekskluzivna sala za proslave i venčanja Jagodina",
        "query": "event centar sala za proslave svadbe jagodina hill hotel",
        "lighthouse_score": 39,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Magnet Medic System",
        "url": "https://www.magnetmedicsystem.rs",
        "email": "magnetmedicsystem@gmail.com",
        "contact_name": "Magnet Medic System",
        "role": "Dijagnostički centar i specijalistički pregledi Kraljevo",
        "query": "poliklinika dijagnosticki centar kraljevo magnet medic",
        "lighthouse_score": 38,
        "lcp_ms": 6400,
        "tbt_ms": 670,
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 182.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
