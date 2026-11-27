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
        "company": "Restoran Bela Reka",
        "url": "https://restoranbelareka.rs",
        "email": "info@restoranbelareka.rs",
        "contact_name": "Restoran Bela Reka",
        "role": "Autentičan nacionalni restoran i organizacija proslava Novi Beograd",
        "query": "restoran nacionalna kuhinja proslave vencanja novi beograd bela reka",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Dr Nikolić",
        "url": "https://drnikolic.rs",
        "email": "ordinacijanikolickv@gmail.com",
        "contact_name": "Poliklinika Dr Nikolić",
        "role": "Specijalistička ordinacija i savremeni internistički pregledi Kraljevo",
        "query": "ordinacija internisticki pregledi ultrazvuk dijagnostika kraljevo dr nikolic",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 590,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Ana Milo Design",
        "url": "https://anamilo.design",
        "email": "office@anamilo.design",
        "contact_name": "Ana Milo Design",
        "role": "Studio za luksuzni dizajn enterijera i unikatni nameštaj po meri Beograd",
        "query": "dizajn enterijera namestaj po meri luksuz beograd ana milo",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 640,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Varnava",
        "url": "https://varnava.rs",
        "email": "varnavafinansije@gmail.com",
        "contact_name": "Poliklinika Varnava",
        "role": "Specijalistička poliklinika i savremeni dijagnostički centar Niš",
        "query": "poliklinika dijagnostika pregledi laboratorija nis varnava",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 510,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Šešir Moj",
        "url": "https://sesirmoj.rs",
        "email": "info@sesirmoj.rs",
        "contact_name": "Restoran Šešir Moj",
        "role": "Kultni boemski restoran u Skadarliji i organizacija svečanosti Beograd",
        "query": "restoran skadarlija proslave vencanja tradicija beograd sesir moj",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Smokvica",
        "url": "https://smokvica.rs",
        "email": "molerova@smokvica.rs",
        "contact_name": "Restoran Smokvica",
        "role": "Urbani restoran i organizacija intimnih venčanja i događaja Beograd",
        "query": "restoran proslave vencanja ketering beograd vracar smokvica",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 530,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Sinđelić",
        "url": "https://restoransindjelic.rs",
        "email": "info@restoransindjelic.com",
        "contact_name": "Restoran Sinđelić",
        "role": "Tradicionalan restoran vrhunske kuhinje i svečana sala za proslave Beograd",
        "query": "restoran svecana sala proslave vencanja beograd sindjelic",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Lorenzo & Kakalamba",
        "url": "https://lk.rs",
        "email": "restoran@lk.rs",
        "contact_name": "Restoran Lorenzo & Kakalamba",
        "role": "Unikatan koncept restoran i organizacija posebnih svečanosti Beograd",
        "query": "restoran proslave rodjendani vencanja beograd lorenzo kakalamba",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Tri Tačke",
        "url": "https://tritacke.rs",
        "email": "office@tritacke.rs",
        "contact_name": "Restoran Tri Tačke",
        "role": "Moderan restoran i elegantan prostor za privatne i korporativne proslave Beograd",
        "query": "restoran proslave korporativne proslave vencanja beograd tri tacke",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Klub Književnika",
        "url": "https://klubknjizevnika.rs",
        "email": "reserve@klubknjizevnika.rs",
        "contact_name": "Restoran Klub Književnika",
        "role": "Istorijski prestižni restoran i organizacija ekskluzivnih venčanja Beograd",
        "query": "restoran proslave vencanja ekskluzivno beograd klub knjizevnika",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
        "tbt_ms": 630,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 208.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
