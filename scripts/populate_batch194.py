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
        "company": "Poliklinika Danamed",
        "url": "https://danamed.rs",
        "email": "info@danamed.rs",
        "contact_name": "Poliklinika Danamed",
        "role": "Specijalistička poliklinika i kardiologija Niš",
        "query": "poliklinika nis danamed",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Anzoni Nameštaj",
        "url": "https://anzoni.rs",
        "email": "office@anzoni.rs",
        "contact_name": "Anzoni Nameštaj",
        "role": "Proizvodnja modernih kuhinja i nameštaja po meri Niš",
        "query": "kuhinje po meri namestaj nis anzoni",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Bolnica Maja",
        "url": "https://bolnicamaja.rs",
        "email": "info@majamedical.rs",
        "contact_name": "Bolnica Maja",
        "role": "Specijalna bolnica i operacioni blok Niš",
        "query": "privatna bolnica poliklinika nis maja",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Vilin Restoran",
        "url": "https://restoranvilin.rs",
        "email": "info@restoranvilin.rs",
        "contact_name": "Vilin Restoran",
        "role": "Ekskluzivna svečana sala za svadbe i venčanja Niš",
        "query": "restoran sala za svadbe vencanja proslave nis vilin",
        "lighthouse_score": 39,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Romansa",
        "url": "https://romansa.rs",
        "email": "info@romansa.rs",
        "contact_name": "Restoran Romansa",
        "role": "Restoran i svečana sala za proslave i svadbe Niš",
        "query": "restoran sala za svadbe proslave nis romansa",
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

fieldnames = [
    "company", "url", "email", "contact_name", "first_name", "role",
    "lighthouse_score", "lcp_ms", "tbt_ms", "query", "variant",
    "ab_variant", "subject", "message", "status"
]

out_path = os.path.join("data", "outreach_queue.csv")
with open(out_path, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Populated {len(rows)} leads into {out_path} for Batch 194.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
