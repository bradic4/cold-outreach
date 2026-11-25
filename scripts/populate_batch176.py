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
        "company": "Poliklinika Žaklina Med",
        "url": "https://poliklinikazaklinamed.rs",
        "email": "poliklinikazaklinamed@gmail.com",
        "contact_name": "Poliklinika Žaklina Med",
        "role": "Privatna poliklinika i laboratorijska dijagnostika Čačak",
        "query": "poliklinika cacak zaklina med",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Furnex Group",
        "url": "https://furnex.rs",
        "email": "office@furnex.rs",
        "contact_name": "Furnex Group",
        "role": "Proizvodnja modernih kuhinja i nameštaja po meri Čačak",
        "query": "kuhinje po meri namestaj cacak furnex",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 670,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Moderna Enterijeri",
        "url": "https://namestajpomeri.rs",
        "email": "by.moderna@gmail.com",
        "contact_name": "Moderna Enterijeri",
        "role": "Izrada luksuznih kuhinja i opremanje enterijera po meri Čačak",
        "query": "kuhinje po meri enterijeri cacak moderna",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Blackberry Event Centar",
        "url": "https://blackberryevents.rs",
        "email": "info@blackberryevents.rs",
        "contact_name": "Blackberry Event Centar",
        "role": "Event centar i prostor za proslave i venčanja Niš",
        "query": "event centar nis blackberry sala za proslave",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
        "tbt_ms": 640,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Event4U",
        "url": "https://event4u.rs",
        "email": "office@event4u.rs",
        "contact_name": "Event4U",
        "role": "Organizacija venčanja i event prostor Niš",
        "query": "event prostor sala za vencanja nis event4u",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 176.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
