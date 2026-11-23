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
        "company": "Eurodent Belgrade",
        "url": "https://eurodent-belgrade.com",
        "email": "eurodentmm@gmail.com",
        "contact_name": "Eurodent Belgrade",
        "role": "Specijalistička stomatološka ordinacija Stari Grad Beograd",
        "query": "stomatoloska ordinacija beograd stari grad",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 610,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Queen Dental Clinic",
        "url": "https://queendentalclinic.com",
        "email": "stomatologija.info@gmail.com",
        "contact_name": "Queen Dental Clinic",
        "role": "Centar za dentalnu estetiku i implantologiju Beograd na vodi",
        "query": "dental clinic beograd na vodi",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 670,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "SanjaDent Beograd",
        "url": "https://sanjadent.rs",
        "email": "sanjadent011@gmail.com",
        "contact_name": "SanjaDent Beograd",
        "role": "Stomatološka ordinacija Čukarica Banovo brdo",
        "query": "stomatoloska ordinacija banovo brdo",
        "lighthouse_score": 43,
        "lcp_ms": 5300,
        "tbt_ms": 560,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Kopaonik Apartmani Kop BnB",
        "url": "https://kopaonik-apartmani.com",
        "email": "info@kopaonik-apartmani.com",
        "contact_name": "Kopaonik Apartmani Kop BnB",
        "role": "Planinski apartmani i smeštaj Sunčani Vrhovi Kopaonik",
        "query": "kopaonik apartmani suncani vrhovi smestaj",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "CentralKop Kopaonik",
        "url": "https://centralkopaonik.com",
        "email": "centralkopaonik@gmail.com",
        "contact_name": "CentralKop Kopaonik",
        "role": "Apartmani Vila Sunčana Planina Kopaonik centar",
        "query": "centralkop apartmani kopaonik",
        "lighthouse_score": 42,
        "lcp_ms": 5600,
        "tbt_ms": 590,
        "variant": "B",
        "ab_variant": "B"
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 155.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
