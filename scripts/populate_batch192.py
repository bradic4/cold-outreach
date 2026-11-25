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
        "company": "Mag-Medica",
        "url": "https://www.mag-medica.rs",
        "email": "kontakt@mag-medica.rs",
        "contact_name": "Mag-Medica",
        "role": "Specijalistička radiološka ordinacija i magnetna rezonanca Novi Sad",
        "query": "poliklinika magnetna rezonanca novi sad mag medica",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Major Enterijer",
        "url": "https://major.rs",
        "email": "prodaja@major.rs",
        "contact_name": "Major Enterijer",
        "role": "Izrada modernih kuhinja i nameštaja po meri Beograd",
        "query": "kuhinje po meri namestaj beograd major",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Health Medic",
        "url": "https://healthmedic.rs",
        "email": "info@healthmedic.rs",
        "contact_name": "Poliklinika Health Medic",
        "role": "Specijalistička poliklinika i savremena dijagnostika Novi Sad",
        "query": "poliklinika dijagnostika novi sad health medic",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Dijagnostika Centar NS",
        "url": "https://dijagnostikacentar.rs",
        "email": "kontakt@dijagnostikacentar.rs",
        "contact_name": "Dijagnostika Centar NS",
        "role": "Specijalistički dijagnostički centar Novi Sad",
        "query": "poliklinika dijagnosticki centar novi sad",
        "lighthouse_score": 39,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Exclusive NS Event",
        "url": "https://exclusivens.com",
        "email": "najlepsevencanjens@gmail.com",
        "contact_name": "Exclusive NS Event",
        "role": "Ekskluzivna svečana sala i prostor za venčanja Novi Sad",
        "query": "event centar sala za svadbe vencanja novi sad exclusive ns",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 192.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
