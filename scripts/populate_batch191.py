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
        "company": "Dijagnostički Centar Hipokrat",
        "url": "https://hipokrat.rs",
        "email": "hipokrat.cacak@gmail.com",
        "contact_name": "Dijagnostički Centar Hipokrat",
        "role": "Specijalistički dijagnostički centar i magnetna rezonanca Čačak",
        "query": "poliklinika dijagnosticki centar magnetna rezonanca cacak hipokrat",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Boema Nameštaj",
        "url": "https://boema.rs",
        "email": "info@boema.rs",
        "contact_name": "Boema Nameštaj",
        "role": "Proizvodnja modernih kuhinja i enterijera po meri Užice",
        "query": "kuhinje po meri namestaj uzice boema",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Marković",
        "url": "https://www.markovicmedic.rs",
        "email": "markoviclabks@gmail.com",
        "contact_name": "Poliklinika Marković",
        "role": "Specijalistička poliklinika i laboratorijska dijagnostika Kruševac",
        "query": "poliklinika krusevac markovic medic",
        "lighthouse_score": 39,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Artemida Medika",
        "url": "https://artemida.rs",
        "email": "office@artemida.rs",
        "contact_name": "Poliklinika Artemida Medika",
        "role": "Specijalistička poliklinika i savremena dijagnostika Užice",
        "query": "poliklinika uzice artemida medika",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Hotel & Restoran Kole",
        "url": "https://www.hotelkole.rs",
        "email": "hotelkole@moravacacak.com",
        "contact_name": "Hotel & Restoran Kole",
        "role": "Hotel i svečana sala za proslave i venčanja Čačak",
        "query": "hotel sala za svadbe proslave vencanja cacak kole",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 191.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
