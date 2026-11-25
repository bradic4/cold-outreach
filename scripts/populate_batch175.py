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
        "company": "Poliklinika Živanović",
        "url": "https://poliklinikazivanovic.com",
        "email": "poliklinika.zivanovic.kragujevac@gmail.com",
        "contact_name": "Poliklinika Živanović",
        "role": "Specijalistička poliklinika i ultrazvučna dijagnostika Kragujevac",
        "query": "poliklinika kragujevac zivanovic",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Kragujmedic",
        "url": "https://kragujmedic.rs",
        "email": "kragujmedic@gmail.com",
        "contact_name": "Poliklinika Kragujmedic",
        "role": "Poliklinika i savremeni dijagnostički centar Kragujevac",
        "query": "poliklinika kragujevac kragujmedic",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Jelofina Enterijeri",
        "url": "https://jelofina.rs",
        "email": "office@jelofina.rs",
        "contact_name": "Jelofina Enterijeri",
        "role": "Salon i proizvodnja kuhinja i nameštaja po meri Kragujevac",
        "query": "kuhinje po meri namestaj kragujevac jelofina",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 630,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Simoniks DOO",
        "url": "https://simoniks.com",
        "email": "simoniks23@gmail.com",
        "contact_name": "Simoniks DOO",
        "role": "Proizvodnja nameštaja i kuhinja po meri Subotica",
        "query": "kuhinje po meri namestaj subotica simoniks",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 670,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Exclusive Event Center",
        "url": "https://exclusive-event.rs",
        "email": "info@exclusive-event.rs",
        "contact_name": "Exclusive Event Center",
        "role": "Ekskluzivni event centar i sale za svadbe i proslave Kragujevac",
        "query": "event centar kragujevac exclusive",
        "lighthouse_score": 42,
        "lcp_ms": 5600,
        "tbt_ms": 590,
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 175.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
