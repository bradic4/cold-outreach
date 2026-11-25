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
        "company": "Poliklinika Bistričić",
        "url": "https://poliklinikabistricic.rs",
        "email": "poliklinikabistricic@gmail.com",
        "contact_name": "Poliklinika Bistričić",
        "role": "Poliklinika i specijalistički medicinski pregledi Kikinda",
        "query": "poliklinika ordinacija kikinda bistricic",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Jard Nameštaj",
        "url": "https://jard.rs",
        "email": "jardpk@gmail.com",
        "contact_name": "Jard Nameštaj",
        "role": "Proizvodnja modernih kuhinja i nameštaja po meri Prokuplje",
        "query": "kuhinje po meri namestaj prokuplje jard",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Hotel Hammeum",
        "url": "https://hammeumhotel.rs",
        "email": "recepcija@hammeumhotel.rs",
        "contact_name": "Hotel Hammeum",
        "role": "Hotel i ekskluzivna svečana sala za svadbe i proslave Prokuplje",
        "query": "hotel sala za svadbe proslave prokuplje hammeum",
        "lighthouse_score": 39,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Nameštaj Ivan-R",
        "url": "https://ivanr.rs",
        "email": "info@ivanr.rs",
        "contact_name": "Nameštaj Ivan-R",
        "role": "Izrada modernih kuhinja i enterijera po meri Vranje",
        "query": "kuhinje po meri namestaj vranje ivanr",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Nišavska Dolina",
        "url": "https://nisavskadolina.com",
        "email": "nisavskadolina@gmail.com",
        "contact_name": "Nišavska Dolina",
        "role": "Etno kompleks i svečana sala za venčanja i proslave Pirot",
        "query": "restoran sala za vencanja svadbe proslave pirot nisavska dolina",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 188.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
