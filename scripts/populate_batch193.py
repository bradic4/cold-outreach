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
        "company": "Opšta Bolnica Avala",
        "url": "https://bolnicaavala.rs",
        "email": "info@bolnicaavala.rs",
        "contact_name": "Opšta Bolnica Avala",
        "role": "Privatna opšta bolnica i operacioni blok Beograd",
        "query": "privatna bolnica poliklinika beograd avala",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Linea Nameštaj",
        "url": "https://linea.rs",
        "email": "linea.cacak@gmail.com",
        "contact_name": "Linea Nameštaj",
        "role": "Izrada modernog nameštaja i kuhinja po meri Čačak",
        "query": "kuhinje po meri namestaj cacak linea",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Cardios",
        "url": "https://cardiosnovisad.rs",
        "email": "cardiosnovisad@gmail.com",
        "contact_name": "Poliklinika Cardios",
        "role": "Specijalistička poliklinika i kardiologija Novi Sad",
        "query": "poliklinika kardiologija novi sad cardios",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Epic Event Center",
        "url": "https://epicevents.rs",
        "email": "proeventteambg@gmail.com",
        "contact_name": "Epic Event Center",
        "role": "Moderan prostor i dvorana za venčanja i proslave Beograd",
        "query": "event centar sala za svadbe proslave beograd epic",
        "lighthouse_score": 39,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Nacionalna Klasa Event",
        "url": "https://nacionalna-klasa.rs",
        "email": "info@nacionalna-klasa.rs",
        "contact_name": "Nacionalna Klasa Event",
        "role": "Ekskluzivni restoran i event prostor za proslave Beograd",
        "query": "event centar restoran za svadbe vencanja beograd nacionalna klasa",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 193.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
