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
        "company": "Stomatološka ordinacija Eskulap",
        "url": "https://eskulap-subotica.com",
        "email": "eskulapsu@gmail.com",
        "contact_name": "Stomatološka ordinacija Eskulap",
        "role": "Stomatološka ordinacija Subotica",
        "query": "stomatoloska ordinacija subotica",
        "lighthouse_score": 41,
        "lcp_ms": 5700,
        "tbt_ms": 610,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Dentax Subotica",
        "url": "https://dentax.rs",
        "email": "dr.milan.kosanovic@gmail.com",
        "contact_name": "Dentax Subotica",
        "role": "Centar za dentalni turizam i estetsku stomatologiju Subotica",
        "query": "dentalni turizam estetika subotica dentax",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 660,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Stomatološka ordinacija dr Marija Simić",
        "url": "https://drmarijasimic.in.rs",
        "email": "orddrmarijasimic@gmail.com",
        "contact_name": "Stomatološka ordinacija dr Marija Simić",
        "role": "Specijalistička stomatološka ordinacija Kragujevac",
        "query": "stomatoloska ordinacija kragujevac",
        "lighthouse_score": 42,
        "lcp_ms": 5500,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Vila Opera Vrnjačka Banja",
        "url": "https://vilaopera.com",
        "email": "info@vilaopera.com",
        "contact_name": "Vila Opera Vrnjačka Banja",
        "role": "Boutique vila i luksuzni apartmani Vrnjačka Banja",
        "query": "vila apartmani vrnjacka banja smestaj",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 680,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Sobe i Apartmani Tomin Sokobanja",
        "url": "https://sokobanjatomin.com",
        "email": "tominsokobanja@gmail.com",
        "contact_name": "Sobe i Apartmani Tomin Sokobanja",
        "role": "Smeštaj i apartmani Sokobanja",
        "query": "apartmani sokobanja smestaj tomin",
        "lighthouse_score": 40,
        "lcp_ms": 5800,
        "tbt_ms": 630,
        "variant": "B",
        "ab_variant": "B"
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 159.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
