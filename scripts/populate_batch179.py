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
        "company": "Poliklinika Dr Putnik",
        "url": "https://poliklinikadrputnik.com",
        "email": "office@poliklinikadrputnik.com",
        "contact_name": "Poliklinika Dr Putnik",
        "role": "Specijalistička poliklinika i internistički centar Pančevo",
        "query": "poliklinika pancevo dr putnik",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Pametan Prostor Nameštaj",
        "url": "https://pametanprostor.rs",
        "email": "kontakt@pametanprostor.rs",
        "contact_name": "Pametan Prostor Nameštaj",
        "role": "Izrada modernih kuhinja i nameštaja po meri Pančevo",
        "query": "kuhinje po meri namestaj pancevo pametan prostor",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 630,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Konoba 32",
        "url": "https://www.konoba32.rs",
        "email": "mihajlo@konoba32.rs",
        "contact_name": "Konoba 32",
        "role": "Restoran i ekskluzivan prostor za proslave i svadbe Pančevo",
        "query": "restoran sala za proslave svadbe pancevo konoba 32",
        "lighthouse_score": 39,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Radović",
        "url": "https://poliklinikaradovic.rs",
        "email": "info@poliklinikaradovic.rs",
        "contact_name": "Poliklinika Radović",
        "role": "Specijalistička poliklinika i savremena dijagnostika Zrenjanin",
        "query": "poliklinika zrenjanin radovic",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 600,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Eterna",
        "url": "https://eternapoliklinika.com",
        "email": "eternapoliklinika@gmail.com",
        "contact_name": "Poliklinika Eterna",
        "role": "Poliklinika, laboratorija i specijalistički pregledi Smederevo",
        "query": "poliklinika smederevo eterna",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 179.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
