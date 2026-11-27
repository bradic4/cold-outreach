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
        "company": "Enterijer Janković",
        "url": "https://enterijer-jankovic.co.rs",
        "email": "office@enterijer-jankovic.co.rs",
        "contact_name": "Enterijer Janković",
        "role": "Projektovanje i unikatno opremanje luksuznih enterijera i nameštaja po meri Novi Sad",
        "query": "enterijer opremanje namestaj po meri luksuz novi sad enterijer jankovic",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Specijalistička ordinacija Dr Ristić",
        "url": "https://drristic.rs",
        "email": "info@drristic.rs",
        "contact_name": "Specijalistička ordinacija Dr Ristić",
        "role": "Specijalistička lekarska ordinacija i savremeni dijagnostički pregledi Beograd",
        "query": "ordinacija specijalisticki pregledi dijagnostika beograd dr ristic",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 590,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Dren",
        "url": "https://restorandren.com",
        "email": "office@restorandren.com",
        "contact_name": "Restoran Dren",
        "role": "Tradicionalan restoran domaće kuhinje i proslave svadbi i događaja Beograd",
        "query": "restoran proslave vencanja svecana sala beograd novi beograd dren",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 510,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Neuromedic",
        "url": "https://neuromedic.rs",
        "email": "office@neuromedic.rs",
        "contact_name": "Poliklinika Neuromedic",
        "role": "Specijalistička poliklinika, neurologija i kompletna dijagnostika Niš",
        "query": "poliklinika neurologija eeg emng ultrazvuk dijagnostika nis neuromedic",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Stil Les Nameštaj",
        "url": "https://stilles.rs",
        "email": "office@stilles.rs",
        "contact_name": "Stil Les Nameštaj",
        "role": "Proizvodnja i dizajn modernih kuhinja i nameštaja po meri Novi Sad",
        "query": "namestaj kuhinje po meri plakari novi sad stil les stilles",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Kardio Medika",
        "url": "https://kardiomedika.com",
        "email": "info@kardiomedika.com",
        "contact_name": "Poliklinika Kardio Medika",
        "role": "Specijalistička poliklinika za kardiologiju i internu medicinu Niš",
        "query": "poliklinika kardiologija interna medicina ekg ultrazvuk nis kardio medika",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 530,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Nameštaj Vitorog",
        "url": "https://vitorogpromet.rs",
        "email": "office@vitorogpromet.rs",
        "contact_name": "Nameštaj Vitorog",
        "role": "Veliki salon i proizvodnja kvalitetnog nameštaja i kuhinja Novi Sad",
        "query": "salon namestaja kuhinje dnevne sobe novi sad vitorog",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Extraform Nameštaj",
        "url": "https://extraform.rs",
        "email": "info@extraform.rs",
        "contact_name": "Extraform Nameštaj",
        "role": "Kvalitetna izrada tapaciranog i masivnog nameštaja po meri Senta",
        "query": "namestaj po meri garniture enterijeri senta extraform",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 570,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Matis Nameštaj",
        "url": "https://matis.rs",
        "email": "office@matis.rs",
        "contact_name": "Matis Nameštaj",
        "role": "Vrhunski dizajn i kvalitetna izrada nameštaja i kuhinja Ivanjica",
        "query": "namestaj kuhinje spavace sobe plakari ivanjica matis",
        "lighthouse_score": 37,
        "lcp_ms": 6400,
        "tbt_ms": 680,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Jela Jagodina",
        "url": "https://jela.rs",
        "email": "office@jela.rs",
        "contact_name": "Jela Jagodina",
        "role": "Moderan industrijski i modularni nameštaj za ceo dom Jagodina",
        "query": "namestaj decije sobe dnevne sobe kuhinje jagodina jela",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 580,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 206.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
