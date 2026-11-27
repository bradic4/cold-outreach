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
        "company": "Poliklinika Dr Raketić",
        "url": "https://dr-raketic.rs",
        "email": "poliklinika@dr-raketic.rs",
        "contact_name": "Poliklinika Dr Raketić",
        "role": "Specijalistička pedijatrijska i opšta poliklinika Beograd",
        "query": "poliklinika pedijatrija specijalisticki pregledi beograd dr raketic",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Tipo Enterijeri",
        "url": "https://namestaj-po-meri.rs",
        "email": "milinkovic2709@gmail.com",
        "contact_name": "Tipo Enterijeri",
        "role": "Dizajn i kvalitetna izrada unikatnog nameštaja po meri Batajnica",
        "query": "namestaj po meri kuhinje plakari enterijer batajnica tipo",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 590,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Svečana Sala NERA",
        "url": "https://salazasvadbu.rs",
        "email": "nerabeograd@gmail.com",
        "contact_name": "Svečana Sala NERA",
        "role": "Moderna svečana sala i luksuzan prostor za svadbe i proslave Beograd",
        "query": "svecana sala za svadbe vencanja proslave beograd nera",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 640,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Selecta",
        "url": "https://poliklinikaselecta.rs",
        "email": "info@poliklinikaselecta.rs",
        "contact_name": "Poliklinika Selecta",
        "role": "Specijalistička poliklinika i savremeni internistički pregledi Novi Sad",
        "query": "poliklinika interna medicina ultrazvuk dijagnostika novi sad selecta",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 510,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Ljubomir Poštić Nameštaj",
        "url": "https://izradanamestajabeograd.rs",
        "email": "ljubomirpostic@gmail.com",
        "contact_name": "Ljubomir Poštić Nameštaj",
        "role": "Unikatna izrada masivnog nameštaja i kuhinja po meri Inđija",
        "query": "namestaj po meri masiv kuhinje plakari indjija beograd ljubomir postic",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Svečana Sala Mali Vikend",
        "url": "https://svecanesale.rs",
        "email": "marinkovicigor@yahoo.com",
        "contact_name": "Svečana Sala Mali Vikend",
        "role": "Tradicionalna svečana sala i restoran za proslave i venčanja Voždovac",
        "query": "svecana sala za svadbe proslave vencanja beograd vozdovac mali vikend",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 530,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Family Medica",
        "url": "https://familymedica.rs",
        "email": "office@familymedica.rs",
        "contact_name": "Poliklinika Family Medica",
        "role": "Mreža savremenih poliklinika i laboratorijska dijagnostika Novi Sad",
        "query": "poliklinika laboratorija pregledi dijagnostika novi sad family medica",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Imedic Poliklinika",
        "url": "https://imedic.rs",
        "email": "imedic.rs@gmail.com",
        "contact_name": "Imedic Poliklinika",
        "role": "Savremena poliklinika za estetsku i antiejdžing medicinu Beograd",
        "query": "poliklinika estetska medicina antiejdzing tretmani beograd imedic",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Prostori za Proslave Beograd",
        "url": "https://prostorizaproslave.rs",
        "email": "prostorizaproslave@gmail.com",
        "contact_name": "Prostori za Proslave Beograd",
        "role": "Organizacija i iznajmljivanje ekskluzivnih prostora za proslave Beograd",
        "query": "prostori za proslave svecana sala rodjendani svadbe beograd",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Galetić",
        "url": "https://drgaletic.rs",
        "email": "poliklinikagaletic@gmail.com",
        "contact_name": "Poliklinika Galetić",
        "role": "Specijalistička poliklinika za fizikalnu medicinu i rehabilitaciju Novi Sad",
        "query": "poliklinika fizikalna medicina rehabilitacija novi sad galetic",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 213.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
