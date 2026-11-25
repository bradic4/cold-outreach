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
        "company": "Poliklinika Corona",
        "url": "https://www.corona-clinic.com",
        "email": "office@corona-clinic.com",
        "contact_name": "Poliklinika Corona",
        "role": "Specijalistička poliklinika i savremena dijagnostika Užice",
        "query": "poliklinika uzice corona clinic",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Kuća Zdravlja",
        "url": "https://www.kucazdravlja.rs",
        "email": "info@kucazdravlja.rs",
        "contact_name": "Poliklinika Kuća Zdravlja",
        "role": "Specijalistička poliklinika i savremena dijagnostika Subotica",
        "query": "poliklinika subotica kuca zdravlja",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Mobilturi Srbija",
        "url": "https://mobilturi.rs",
        "email": "prodaja@mobilturi.rs",
        "contact_name": "Mobilturi Srbija",
        "role": "Izrada modernih kuhinja i enterijera po meri Jagodina",
        "query": "kuhinje po meri namestaj jagodina mobilturi",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Nameštaj Detlić",
        "url": "https://www.namestajdetlic.rs",
        "email": "namestajdetlic@gmail.com",
        "contact_name": "Nameštaj Detlić",
        "role": "Proizvodnja kuhinja i nameštaja od punog drveta Užice",
        "query": "kuhinje po meri namestaj uzice detlic",
        "lighthouse_score": 39,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Event Centar Sky",
        "url": "https://www.eventcentarsky.rs",
        "email": "stevan.sovtic1997@gmail.com",
        "contact_name": "Event Centar Sky",
        "role": "Ekskluzivni event centar i sale za proslave i venčanja Užice",
        "query": "event centar sala za proslave svadbe uzice sky",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 183.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
