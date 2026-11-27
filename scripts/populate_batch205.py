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
        "company": "Restoran Sokače",
        "url": "https://sokace.rs",
        "email": "sokace.rezervacije@gmail.com",
        "contact_name": "Restoran Sokače",
        "role": "Autentičan restoran i organizacija privatnih i poslovnih proslava Novi Sad",
        "query": "restoran proslave vencanja proslave novi sad sokace",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 540,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Lasermedic",
        "url": "https://poliklinikalasermedic.com",
        "email": "poliklinikalasermedic@gmail.com",
        "contact_name": "Poliklinika Lasermedic",
        "role": "Specijalistička poliklinika i savremena laser dijagnostika Šid",
        "query": "poliklinika dijagnostika specijalisticki pregledi laser medic sid",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 610,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Iverstil Nameštaj",
        "url": "https://namestajpomeri-iverstil.com",
        "email": "iverstiltim@gmail.com",
        "contact_name": "Iverstil Nameštaj",
        "role": "Projektovanje i unikatna izrada kuhinja i nameštaja po meri Veternik",
        "query": "namestaj kuhinje po meri ugradni plakari veternik novi sad iverstil",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 640,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Dvor",
        "url": "https://restorandvor.rs",
        "email": "tanja@restorandvor.rs",
        "contact_name": "Restoran Dvor",
        "role": "Ekskluzivan restoran i svečana sala za svadbe i proslave Bačka Palanka",
        "query": "restoran svecana sala svadbe proslave backa palanka dvor",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 520,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Simedica",
        "url": "https://simedica.rs",
        "email": "info@simedica.rs",
        "contact_name": "Poliklinika Simedica",
        "role": "Specijalistička poliklinika i savremena ultrazvučna dijagnostika Inđija",
        "query": "poliklinika ultrazvuk kardiologija dijagnostika indjija simedica",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 570,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Nameštaj MDM",
        "url": "https://namestajpomerinovisad.com",
        "email": "namestajpomerinovisad@gmail.com",
        "contact_name": "Nameštaj MDM",
        "role": "Dizajn i kvalitetna izrada modernih kuhinja i nameštaja po meri Novi Sad",
        "query": "namestaj kuhinje po meri plakari novi sad futog mdm",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Fontana",
        "url": "https://restoranfontana.com",
        "email": "info@hotelfontana.rs",
        "contact_name": "Restoran Fontana",
        "role": "Tradicionalan restoran i elegantna sala za svadbe i svečanosti Novi Sad",
        "query": "restoran sala za svadbe proslave vencanja novi sad fontana",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "NS-LAB Poliklinika",
        "url": "https://ns-lab.rs",
        "email": "nslaburo@gmail.com",
        "contact_name": "NS-LAB Poliklinika",
        "role": "Poliklinika i savremena medicinska laboratorijska dijagnostika Petrovaradin",
        "query": "poliklinika laboratorija dijagnostika petrovaradin novi sad ns lab",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 590,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "BobGor Nameštaj",
        "url": "https://bobgor.com",
        "email": "info@bobgor.com",
        "contact_name": "BobGor Nameštaj",
        "role": "Izrada visokokvalitetnog masivnog nameštaja i kuhinja po meri Novi Sad",
        "query": "namestaj po meri masiv kuhinje novi sad bobgor",
        "lighthouse_score": 45,
        "lcp_ms": 5400,
        "tbt_ms": 510,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Vaša Kuća Zdravlja",
        "url": "https://vasakucazdravlja.rs",
        "email": "poliklinika@vasakucazdravlja.rs",
        "contact_name": "Poliklinika Vaša Kuća Zdravlja",
        "role": "Savremena poliklinika i tim vrhunskih lekara specijalista Novi Sad",
        "query": "poliklinika specijalisticki pregledi dijagnostika novi sad vasa kuca zdravlja",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 205.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
