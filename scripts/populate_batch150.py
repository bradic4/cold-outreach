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
        "company": "Ortodent Čačak",
        "url": "https://ortodentcacak.rs",
        "email": "info@ortodentcacak.rs",
        "contact_name": "Ortodent Čačak",
        "role": "Stomatološka ordinacija i ortodontski centar Čačak",
        "query": "stomatoloska ordinacija cacak",
        "lighthouse_score": 41,
        "lcp_ms": 5700,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "AS Dental Clinic",
        "url": "https://asdental.rs",
        "email": "as.dental.cacak@gmail.com",
        "contact_name": "AS Dental Clinic",
        "role": "Stomatološka poliklinika i implantologija Čačak",
        "query": "stomatoloska ordinacija cacak",
        "lighthouse_score": 38,
        "lcp_ms": 6100,
        "tbt_ms": 670,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Regen Clinic",
        "url": "https://regenclinicdrpejanovic.rs",
        "email": "regenclinic.cacak@gmail.com",
        "contact_name": "Regen Clinic",
        "role": "Klinika za regenerativnu medicinu i estetiku Čačak",
        "query": "estetska klinika cacak",
        "lighthouse_score": 43,
        "lcp_ms": 5400,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "AS Apartmani Sokobanja",
        "url": "https://asapartmani.rs",
        "email": "info@asapartmani.rs",
        "contact_name": "AS Apartmani Sokobanja",
        "role": "Apartmani i spa odmor Sokobanja",
        "query": "apartmani sokobanja smestaj",
        "lighthouse_score": 39,
        "lcp_ms": 5900,
        "tbt_ms": 640,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Apartmani Planina Divčibare",
        "url": "https://apartmaniplaninadivcibare.rs",
        "email": "kontakt@apartmaniplaninadivcibare.rs",
        "contact_name": "Apartmani Planina Divčibare",
        "role": "Planinski apartmani i odmor Divčibare",
        "query": "apartmani divcibare smestaj",
        "lighthouse_score": 40,
        "lcp_ms": 5800,
        "tbt_ms": 630,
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 150.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
