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
        "company": "Poliklinika Madžić",
        "url": "https://poliklinikamadzic.rs",
        "email": "info@poliklinikamadzic.rs",
        "contact_name": "Poliklinika Madžić",
        "role": "Specijalistička poliklinika i savremena dijagnostika Sremska Mitrovica",
        "query": "poliklinika sremska mitrovica madzic",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Dinčić",
        "url": "https://poliklinikadincic.rs",
        "email": "info@poliklinikadincic.rs",
        "contact_name": "Poliklinika Dinčić",
        "role": "Privatna poliklinika i ultrazvučni pregledi Sremska Mitrovica",
        "query": "poliklinika sremska mitrovica dincic",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Kuća Stolarije",
        "url": "https://www.kucastolarije.com",
        "email": "radionica@kucastolarije.com",
        "contact_name": "Kuća Stolarije",
        "role": "Proizvodnja modernih kuhinja i nameštaja po meri Zaječar",
        "query": "kuhinje po meri namestaj stolarija zajecar",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Hotel & Event Centar Garnet",
        "url": "https://hotelgarnet.com",
        "email": "office@hotelgarnet.com",
        "contact_name": "Hotel & Event Centar Garnet",
        "role": "Hotel i ekskluzivna svečana sala za svadbe i proslave Ruma",
        "query": "event centar sala za svadbe proslave ruma garnet hotel",
        "lighthouse_score": 39,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Event Centar Fortuna",
        "url": "https://fortuna.co.rs",
        "email": "sasacakmak@gmail.com",
        "contact_name": "Event Centar Fortuna",
        "role": "Svečana sala i prostor za venčanja i proslave Sremska Mitrovica",
        "query": "event centar sala za vencanja proslave sremska mitrovica fortuna",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 660,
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 186.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
