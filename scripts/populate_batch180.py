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
        "company": "Poliklinika Endomed",
        "url": "https://endomed.rs",
        "email": "info@endomed.rs",
        "contact_name": "Poliklinika Endomed",
        "role": "Specijalistička poliklinika i savremena dijagnostika Smederevo",
        "query": "poliklinika smederevo endomed",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Sveti Gral",
        "url": "http://svetigral.rs",
        "email": "poliklinika@svetigral.rs",
        "contact_name": "Poliklinika Sveti Gral",
        "role": "Poliklinika, laboratorija i ultrazvučni pregledi Požarevac",
        "query": "poliklinika pozarevac sveti gral",
        "lighthouse_score": 40,
        "lcp_ms": 6000,
        "tbt_ms": 630,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Event Centar Park Land",
        "url": "https://www.parkland.rs",
        "email": "info@parkland.rs",
        "contact_name": "Event Centar Park Land",
        "role": "Ekskluzivni event centar i sale za svadbe i proslave Šabac",
        "query": "event centar sala za proslave svadbe sabac park land",
        "lighthouse_score": 39,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "White Moments Event",
        "url": "https://www.whitemoments.net",
        "email": "info@whitemoments.net",
        "contact_name": "White Moments Event",
        "role": "Paviljoni na otvorenom i organizacija venčanja i proslava Šabac",
        "query": "event centar proslave vencanja sabac white moments",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 660,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "MD Tim 026 Nameštaj",
        "url": "https://mdtim026.rs",
        "email": "info@mdtim026.rs",
        "contact_name": "MD Tim 026 Nameštaj",
        "role": "Izrada modernih kuhinja i nameštaja po meri Smederevo",
        "query": "kuhinje po meri namestaj smederevo md tim 026",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 180.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
