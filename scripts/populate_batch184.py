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
        "company": "Poliklinika Medicus",
        "url": "https://www.poliklinikamedicus.com",
        "email": "poliklinikamedicusleskovac@gmail.com",
        "contact_name": "Poliklinika Medicus",
        "role": "Specijalistička poliklinika i savremena dijagnostika Leskovac",
        "query": "poliklinika leskovac medicus",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Dom Zdravlja DCM",
        "url": "https://domzdravljadcm.rs",
        "email": "dcmpult@gmail.com",
        "contact_name": "Dom Zdravlja DCM",
        "role": "Privatna poliklinika, laboratorija i specijalistički pregledi Leskovac",
        "query": "poliklinika dom zdravlja leskovac dcm",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Brend Nameštaj 016",
        "url": "https://namestaj-po-meri-leskovac.rs",
        "email": "brendnamestaj016@gmail.com",
        "contact_name": "Brend Nameštaj 016",
        "role": "Izrada modernih kuhinja i nameštaja po meri Leskovac",
        "query": "kuhinje po meri namestaj leskovac brend 016",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Dionis",
        "url": "https://dionis.rs",
        "email": "officedionis@gmail.com",
        "contact_name": "Restoran Dionis",
        "role": "Ekskluzivna svečana sala i prostor za svadbe i proslave Leskovac",
        "query": "sala za svadbe proslave leskovac dionis",
        "lighthouse_score": 39,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Kristalna Dvorana Groš",
        "url": "https://www.kristalnadvorana.com",
        "email": "info@restorangros.com",
        "contact_name": "Kristalna Dvorana Groš",
        "role": "Event centar i svečane sale za venčanja Leskovac",
        "query": "event centar sala za vencanja proslave leskovac kristalna dvorana gros",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 184.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
