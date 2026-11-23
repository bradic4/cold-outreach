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
        "company": "Adriadent",
        "url": "https://adriadent.rs",
        "email": "ordinacija@adriadent.rs",
        "contact_name": "Adriadent",
        "role": "Stomatološka ordinacija i implantologija Zemun Beograd",
        "query": "stomatoloska ordinacija zemun beograd",
        "lighthouse_score": 40,
        "lcp_ms": 5800,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Elida 1",
        "url": "https://elida1.rs",
        "email": "office@elida1.rs",
        "contact_name": "Elida 1",
        "role": "Specijalistička stomatološka ordinacija Dorćol Beograd",
        "query": "stomatoloska ordinacija dorcol beograd",
        "lighthouse_score": 43,
        "lcp_ms": 5400,
        "tbt_ms": 570,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Neosmile",
        "url": "https://neosmile.rs",
        "email": "ordinacija.neosmile@gmail.com",
        "contact_name": "Neosmile",
        "role": "Centar za estetsku stomatologiju i protetiku Zemun",
        "query": "stomatoloska ordinacija zemun",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Tara Apartments",
        "url": "https://tara-apartments.com",
        "email": "info@tara-apartments.com",
        "contact_name": "Tara Apartments",
        "role": "Apartmani i planinski odmor Tara",
        "query": "apartmani tara planina smestaj",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 680,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Apartmani Bela Reka",
        "url": "https://apartmanibelareka.rs",
        "email": "recepcija.belareka@gmail.com",
        "contact_name": "Apartmani Bela Reka",
        "role": "Apart hotel i planinski smeštaj Kopaonik Brzeće",
        "query": "apartmani kopaonik brzece smestaj",
        "lighthouse_score": 41,
        "lcp_ms": 5700,
        "tbt_ms": 630,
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

print(f"Populated {len(rows)} leads into {queue_path} for Batch 153.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
