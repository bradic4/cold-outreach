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
        "company": "Poliklinika Naše Zdravlje",
        "url": "https://www.zdravljepoliklinika.com",
        "email": "poliklinikazdravljevaljevo@gmail.com",
        "contact_name": "Poliklinika Naše Zdravlje",
        "role": "Specijalistička poliklinika i savremena dijagnostika Valjevo",
        "query": "poliklinika valjevo nase zdravlje",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Akacija Medik",
        "url": "https://akacijamedik.rs",
        "email": "klinika@akacijamedik.rs",
        "contact_name": "Poliklinika Akacija Medik",
        "role": "Privatna poliklinika i internistička dijagnostika Valjevo",
        "query": "poliklinika valjevo akacija medik",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Timotić Nameštaj",
        "url": "https://www.timotic.rs",
        "email": "office@timotic.rs",
        "contact_name": "Timotić Nameštaj",
        "role": "Salon i proizvodnja kuhinja i enterijera po meri Valjevo",
        "query": "kuhinje po meri namestaj valjevo timotic",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 630,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Omni Centar",
        "url": "https://omnicentar.rs",
        "email": "info@omnicentar.rs",
        "contact_name": "Omni Centar",
        "role": "Hotel i ekskluzivne sale za proslave i svadbe Valjevo",
        "query": "event centar sala za proslave svadbe valjevo omni",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 670,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika MC Park",
        "url": "https://www.mcpark.rs",
        "email": "poliklinikamcpark@gmail.com",
        "contact_name": "Poliklinika MC Park",
        "role": "Specijalistička poliklinika i savremena dijagnostika Šabac",
        "query": "poliklinika sabac mc park",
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 178.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
