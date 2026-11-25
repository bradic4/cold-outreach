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
        "company": "Moja Poliklinika",
        "url": "https://www.mojalabks.rs",
        "email": "office@mojalabks.rs",
        "contact_name": "Moja Poliklinika",
        "role": "Privatna poliklinika i laboratorijska dijagnostika Kruševac",
        "query": "poliklinika krusevac mojalab",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Kljajić",
        "url": "http://www.poliklinikakljajic.com",
        "email": "poliklinikakljajic@gmail.com",
        "contact_name": "Poliklinika Kljajić",
        "role": "Specijalistička poliklinika i dijagnostika Kruševac",
        "query": "poliklinika krusevac kljajic",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Saradis",
        "url": "https://www.saradis.rs",
        "email": "saradisrestoran@gmail.com",
        "contact_name": "Restoran Saradis",
        "role": "Svečana sala za svadbe i proslave Kruševac",
        "query": "sala za svadbe proslave krusevac saradis",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 630,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Bagdala",
        "url": "https://www.restoranbagdala.com",
        "email": "office@restoranbagdala.com",
        "contact_name": "Restoran Bagdala",
        "role": "Restoran i sala za venčanja i proslave Kruševac",
        "query": "restoran sala za vencanja proslave krusevac bagdala",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 670,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Lazarev Dvor",
        "url": "https://lazarevdvor.rs",
        "email": "office@lazarevdvor.rs",
        "contact_name": "Lazarev Dvor",
        "role": "Sala za proslave i organizaciju venčanja Kruševac",
        "query": "sala za proslave vencanja krusevac lazarev dvor",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 177.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
