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
        "company": "Philia Dental Voždovac",
        "url": "https://philiadental.com",
        "email": "info@philiadental.com",
        "contact_name": "Philia Dental Voždovac",
        "role": "Centar za savremenu stomatologiju i implantologiju Voždove kapije Beograd",
        "query": "stomatoloska ordinacija beograd vozdovac philia",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Donna Dent Voždovac",
        "url": "https://stomatologvozdovac.rs",
        "email": "drnevenagolub@gmail.com",
        "contact_name": "Donna Dent Voždovac",
        "role": "Specijalistička stomatološka ordinacija Braće Jerković Beograd",
        "query": "stomatoloska ordinacija vozdovac brace jerkovic",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 680,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "AM Ortodent Voždovac",
        "url": "https://amortodent.rs",
        "email": "aleksandra.mitic84@gmail.com",
        "contact_name": "AM Ortodent Voždovac",
        "role": "Centar za ortodonciju i estetsku stomatologiju Vojvode Stepe Beograd",
        "query": "ortodoncija stomatologija vozdovac vojvode stepe",
        "lighthouse_score": 42,
        "lcp_ms": 5500,
        "tbt_ms": 570,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Markov konak Divčibare",
        "url": "https://markovkonakdivcibare.com",
        "email": "info@markovkonakdivcibare.com",
        "contact_name": "Markov konak Divčibare",
        "role": "Planinski konak i apartmani Divčibare",
        "query": "markov konak divcibare smestaj",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Divčibare Apartmans",
        "url": "https://divcibareapartmans.com",
        "email": "divcinova@gmail.com",
        "contact_name": "Divčibare Apartmans",
        "role": "Apartmanski smeštaj i planinski odmor Divčibare",
        "query": "apartmani divcibare smestaj",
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
        "variant": lead["variant"],
        "subject": subj,
        "message": msg,
        "status": "ready"
    })

fieldnames = [
    "company", "url", "email", "contact_name", "first_name", "role",
    "lighthouse_score", "lcp_ms", "tbt_ms", "variant", "subject", "message", "status"
]

queue_path = os.path.join("data", "outreach_queue.csv")
with open(queue_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Populated {len(rows)} leads into {queue_path} for Batch 164.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
