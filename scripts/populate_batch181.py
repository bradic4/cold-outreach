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
        "company": "LD Medica Loznica",
        "url": "https://ld-medica.com",
        "email": "ldmedica@yahoo.com",
        "contact_name": "LD Medica Loznica",
        "role": "Specijalistička poliklinika i savremena dijagnostika Loznica",
        "query": "poliklinika loznica ld medica",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Baltis Poliklinika",
        "url": "https://baltispoliklinika.rs",
        "email": "office@baltispoliklinika.rs",
        "contact_name": "Baltis Poliklinika",
        "role": "Poliklinika, laboratorija i specijalistički pregledi Sombor",
        "query": "poliklinika sombor baltis",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Bodjoš Nameštaj",
        "url": "https://bodjosh.rs",
        "email": "bodjosh@ars.rs",
        "contact_name": "Bodjoš Nameštaj",
        "role": "Proizvodnja kuhinja i nameštaja po meri Sombor",
        "query": "kuhinje po meri namestaj sombor bodjos",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Svečana Sala Park",
        "url": "https://svecanasalapark.rs",
        "email": "parksvecanasala@gmail.com",
        "contact_name": "Svečana Sala Park",
        "role": "Ekskluzivna svečana sala za svadbe i proslave Zrenjanin",
        "query": "sala za svadbe proslave zrenjanin park",
        "lighthouse_score": 39,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "La Foresta Venčanja",
        "url": "https://vencanja-laforesta.rs",
        "email": "info@vencanja-laforesta.rs",
        "contact_name": "La Foresta Venčanja",
        "role": "Event prostor na otvorenom i sala za proslave Zrenjanin",
        "query": "event centar sala za proslave vencanja zrenjanin la foresta",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 181.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
