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
        "company": "Stomatološka ordinacija Primadent",
        "url": "https://primadentue.rs",
        "email": "primadent31@gmail.com",
        "contact_name": "Stomatološka ordinacija Primadent",
        "role": "Specijalistička stomatološka ordinacija Užice",
        "query": "stomatoloska ordinacija uzice primadent",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Ardent Centar Sombor",
        "url": "https://ardentcentar.rs",
        "email": "office@ardentcentar.rs",
        "contact_name": "Ardent Centar Sombor",
        "role": "Centar za dentalnu medicinu i estetiku Sombor",
        "query": "stomatoloska ordinacija sombor ardent centar",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 680,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Stomatološka ordinacija Đoković",
        "url": "https://ordinacijadjokovic.rs",
        "email": "dr.vladimir.djokovic@gmail.com",
        "contact_name": "Stomatološka ordinacija Đoković",
        "role": "Specijalistička stomatološka ordinacija Čačak",
        "query": "stomatoloska ordinacija cacak djokovic",
        "lighthouse_score": 42,
        "lcp_ms": 5500,
        "tbt_ms": 570,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Hotel Moravica Sokobanja",
        "url": "https://hotelmoravica.rs",
        "email": "recepcija@hotelmoravica.rs",
        "contact_name": "Hotel Moravica Sokobanja",
        "role": "Banjski hotel i smeštaj Sokobanja",
        "query": "hotel moravica sokobanja smestaj",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Uba Fruška gora",
        "url": "https://uba.rs",
        "email": "stevan@uba.rs",
        "contact_name": "Uba Fruška gora",
        "role": "Smeštaj u prirodi i odmor Velika Remeta Fruška gora",
        "query": "smestaj fruska gora velika remeta uba",
        "lighthouse_score": 41,
        "lcp_ms": 5700,
        "tbt_ms": 610,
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 167.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
