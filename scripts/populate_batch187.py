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
        "company": "Poliklinika Elios",
        "url": "https://poliklinikaelios.rs",
        "email": "office@poliklinikaelios.rs",
        "contact_name": "Poliklinika Elios",
        "role": "Specijalistička poliklinika i savremena dijagnostika Kikinda",
        "query": "poliklinika dijagnostika kikinda elios",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 590,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Bravura Nameštaj",
        "url": "https://bravura.rs",
        "email": "ca.bravura@gmail.com",
        "contact_name": "Bravura Nameštaj",
        "role": "Izrada modernih kuhinja i enterijera po meri Čačak",
        "query": "kuhinje po meri namestaj enterijer cacak bravura",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Dom Zdravlja Bormedic",
        "url": "https://bormedic.rs",
        "email": "office@bormedic.rs",
        "contact_name": "Dom Zdravlja Bormedic",
        "role": "Privatni dom zdravlja i magnetna rezonanca Bor",
        "query": "poliklinika dom zdravlja magnetna rezonanca bor bormedic",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 630,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Ikonić Enterijeri",
        "url": "https://ikonic.rs",
        "email": "info@ikonic.rs",
        "contact_name": "Ikonić Enterijeri",
        "role": "Izrada unikatnih kuhinja i enterijera po meri Valjevo",
        "query": "kuhinje po meri namestaj valjevo ikonic enterijeri",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 640,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Svečana Sala Bulevar",
        "url": "https://salabulevar.rs",
        "email": "micokopitic@gmail.com",
        "contact_name": "Svečana Sala Bulevar",
        "role": "Ekskluzivna svečana sala za svadbe i proslave Čačak",
        "query": "svecana sala za svadbe vencanja proslave cacak bulevar",
        "lighthouse_score": 38,
        "lcp_ms": 6400,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 187.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
