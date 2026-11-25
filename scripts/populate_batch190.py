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
        "company": "Bolnica Vuković Sombor",
        "url": "https://bolnicavukovic.rs",
        "email": "info@bolnicavukovic.rs",
        "contact_name": "Bolnica Vuković Sombor",
        "role": "Opšta bolnica i specijalistička hirurgija Sombor",
        "query": "poliklinika bolnica sombor vukovic",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 590,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Sunce",
        "url": "https://suncepoliklinika.rs",
        "email": "sunce@suncepoliklinika.rs",
        "contact_name": "Poliklinika Sunce",
        "role": "Specijalistička poliklinika i savremena dijagnostika Požarevac",
        "query": "poliklinika pozarevac sunce",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Barcode Event Hall",
        "url": "https://barcodeeventhall.rs",
        "email": "barcodes02@gmail.com",
        "contact_name": "Barcode Event Hall",
        "role": "Ekskluzivna svečana sala za svadbe i venčanja Sombor",
        "query": "svecana sala za svadbe proslave sombor barcode",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 630,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Hotel Konak Požarevac",
        "url": "https://konakpozarevac.rs",
        "email": "office@konakpozarevac.rs",
        "contact_name": "Hotel Konak Požarevac",
        "role": "Hotel i velika svečana sala za svadbe i proslave Požarevac",
        "query": "hotel sala za svadbe vencanja proslave pozarevac konak",
        "lighthouse_score": 39,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Hotel Tamiš",
        "url": "https://hoteltamis.com",
        "email": "frontoffice@hoteltamis.rs",
        "contact_name": "Hotel Tamiš",
        "role": "Hotel i ekskluzivne svečane sale za venčanja Pančevo",
        "query": "hotel sala za svadbe proslave vencanja pancevo tamis",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 190.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
