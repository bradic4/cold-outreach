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
        "company": "Svadbeni Salon Javor",
        "url": "https://salezasvadbebeograd.com",
        "email": "svadbenisalonjavor@gmail.com",
        "contact_name": "Svadbeni Salon Javor",
        "role": "Svečana sala za svadbe, proslave i bankete Beograd",
        "query": "sala za svadbe vencanja proslave beograd javor",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 580,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Stomatološka ordinacija KDent Beograd",
        "url": "https://kdent.rs",
        "email": "info@kdent.rs",
        "contact_name": "Stomatološka ordinacija KDent Beograd",
        "role": "Savremena stomatološka ordinacija i estetska protetika Beograd",
        "query": "stomatolog zubar protetika ordinacija beograd kdent",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 550,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Kastel Pančevo",
        "url": "https://restorankastel.com",
        "email": "proslavelux@gmail.com",
        "contact_name": "Restoran Kastel Pančevo",
        "role": "Ekskluzivni restoran i svečana sala za proslave Pančevo",
        "query": "restoran sala za proslave svadbe vencanja pancevo kastel",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Multistolarija Beograd i Novi Sad",
        "url": "https://multistolarija.rs",
        "email": "multistolarija@gmail.com",
        "contact_name": "Multistolarija Beograd i Novi Sad",
        "role": "Izrada kuhinja i nameštaja po meri od MDF i masiva",
        "query": "kuhinje po meri namestaj beograd novi sad multistolarija",
        "lighthouse_score": 44,
        "lcp_ms": 5400,
        "tbt_ms": 490,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Santa Lucia Pančevo",
        "url": "https://restoransantalucia.com",
        "email": "santalucija013@yahoo.com",
        "contact_name": "Restoran Santa Lucia Pančevo",
        "role": "Tradicionalni restoran mediteranske kuhinje i proslave Pančevo",
        "query": "restoran proslave ruckovi pancevo santa lucia",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 570,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Semper Medic Užice",
        "url": "https://sempermedic.com",
        "email": "office@sempermedic.com",
        "contact_name": "Poliklinika Semper Medic Užice",
        "role": "Specijalistička poliklinika i kompletna dijagnostika Užice",
        "query": "poliklinika pregledi dijagnostika uzice semper medic",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 540,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Specijalistička ordinacija Beloševac",
        "url": "https://belosevac.co.rs",
        "email": "ordinacija@belosevac.co.rs",
        "contact_name": "Specijalistička ordinacija Beloševac",
        "role": "Privatna specijalistička ordinacija i ultrazvučna dijagnostika Beograd",
        "query": "ordinacija pregledi dijagnostika beograd belosevac",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Svečana sala Omega Luxury Čačak",
        "url": "https://omegaluxury.rs",
        "email": "office@omegaluxury.rs",
        "contact_name": "Svečana sala Omega Luxury Čačak",
        "role": "Luksuzni prostor za proslave, venčanja i bankete Čačak",
        "query": "sala za svadbe proslave vencanja cacak omega luxury",
        "lighthouse_score": 43,
        "lcp_ms": 5500,
        "tbt_ms": 510,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Ginekološka ordinacija D Medica Slavija",
        "url": "https://dmedica.rs",
        "email": "ordinacija@dmedica.rs",
        "contact_name": "Ginekološka ordinacija D Medica Slavija",
        "role": "Specijalistička ginekološka ordinacija Slavija Beograd",
        "query": "ginekolog ordinacija pregledi beograd d medica",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Specijalistička ordinacija Pulmo Jagodina",
        "url": "https://pulmo.rs",
        "email": "ordinacija@pulmo.rs",
        "contact_name": "Specijalistička ordinacija Pulmo Jagodina",
        "role": "Specijalistička internistička i pulmološka ordinacija Jagodina",
        "query": "ordinacija pregledi pulmologija internista jagodina pulmo",
        "lighthouse_score": 42,
        "lcp_ms": 5600,
        "tbt_ms": 520,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 218.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
