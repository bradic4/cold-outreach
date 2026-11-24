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
        "company": "Ordinacija Amelia",
        "url": "https://amelia.rs",
        "email": "ordinacija.amelia@gmail.com",
        "contact_name": "Ordinacija Amelia",
        "role": "Specijalistička stomatološka ordinacija parodontologije Užice",
        "query": "stomatoloska ordinacija uzice amelia",
        "lighthouse_score": 42,
        "lcp_ms": 5600,
        "tbt_ms": 590,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Silver Lake Resort",
        "url": "https://srebrnojezero.com",
        "email": "office@danubiapark.com",
        "contact_name": "Silver Lake Resort",
        "role": "Hotelsko-turistički kompleks Danubia Park Srebrno Jezero",
        "query": "hotel srebrno jezero danubia park smestaj",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Radovanović Dent",
        "url": "https://radovanovicdent.rs",
        "email": "ordinacija@radovanovicdent.rs",
        "contact_name": "Radovanović Dent",
        "role": "Specijalistička stomatološka ordinacija Požarevac",
        "query": "stomatoloska ordinacija pozarevac radovanovic dent",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Dr Dimitrije Stojanović Dental Clinic",
        "url": "https://stomatologija-pozarevac.com",
        "email": "dr.dimitrije.stojanovic@gmail.com",
        "contact_name": "Dr Dimitrije Stojanović Dental Clinic",
        "role": "Stomatološka klinika i implantologija Požarevac",
        "query": "stomatoloska ordinacija pozarevac dr dimitrije stojanovic",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 680,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Dental Studio Lazar Dijana",
        "url": "https://drlazardijana.rs",
        "email": "ordinacija@drlazardijana.rs",
        "contact_name": "Dental Studio Lazar Dijana",
        "role": "Specijalistička stomatološka ordinacija Požarevac",
        "query": "stomatoloska ordinacija pozarevac lazar dijana",
        "lighthouse_score": 41,
        "lcp_ms": 5700,
        "tbt_ms": 610,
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 171.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
