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
        "company": "Poliklinika Joković Kragujevac",
        "url": "https://poliklinikajokovic.rs",
        "email": "ambulantajokovic@gmail.com",
        "contact_name": "Poliklinika Joković Kragujevac",
        "role": "Privatna poliklinika i savremeni specijalistički pregledi Kragujevac",
        "query": "poliklinika pregledi dijagnostika kragujevac jokovic",
        "lighthouse_score": 42,
        "lcp_ms": 5600,
        "tbt_ms": 520,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran As Lazić",
        "url": "https://aslazic.rs",
        "email": "aslazic@aslazic.rs",
        "contact_name": "Restoran As Lazić",
        "role": "Prestižna svečana sala i restoran za venčanja i proslave Beograd",
        "query": "restoran sala za svadbe proslave vencanja beograd as lazic",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "BB Clinic – Poliklinika Valjevo",
        "url": "https://bbclinic.rs",
        "email": "bbclinicvaljevo@gmail.com",
        "contact_name": "BB Clinic – Poliklinika Valjevo",
        "role": "Savremena privatna poliklinika i lekarski pregledi Valjevo",
        "query": "poliklinika pregledi dijagnostika valjevo bb clinic",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Modrulj Nameštaj",
        "url": "https://modrulj.rs",
        "email": "office@modrulj.rs",
        "contact_name": "Modrulj Nameštaj",
        "role": "Vrhunski salon i proizvodnja ergonomskog i kancelarijskog nameštaja Novi Sad",
        "query": "namestaj stolice stolovi enterijeri novi sad modrulj",
        "lighthouse_score": 44,
        "lcp_ms": 5400,
        "tbt_ms": 480,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Dvorište Beograd",
        "url": "https://restorandvoriste.rs",
        "email": "rezervacije.mezestoran@gmail.com",
        "contact_name": "Restoran Dvorište Beograd",
        "role": "Autentični meze-restoran i organizacija proslava Beograd",
        "query": "restoran proslave ruckovi beograd dvoriste",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "GINOLIFE Ginekološka Ordinacija",
        "url": "https://ginolife.rs",
        "email": "drkulic.ginolife@gmail.com",
        "contact_name": "GINOLIFE Ginekološka Ordinacija",
        "role": "Specijalistička ginekološka ordinacija i 4D ultrazvučna dijagnostika Beograd",
        "query": "ginekologija ultrazvuk pregledi ordinacija beograd ginolife",
        "lighthouse_score": 43,
        "lcp_ms": 5500,
        "tbt_ms": 510,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Kuhinje Pančevo Stolar",
        "url": "https://kuhinjepancevo.rs",
        "email": "iron.woods.designs@gmail.com",
        "contact_name": "Kuhinje Pančevo Stolar",
        "role": "Izrada modernih kuhinja i plakara po meri Pančevo",
        "query": "kuhinje po meri plakari namestaj pancevo",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Event Centar Pjević",
        "url": "https://pjevic.rs",
        "email": "info@pjevic.rs",
        "contact_name": "Event Centar Pjević",
        "role": "Ekskluzivni event centar i velika svečana sala za proslave Zlatibor",
        "query": "event centar sala za svadbe proslave zlatibor pjevic",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 540,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Ginekomedika Ordinacija",
        "url": "https://ginekomedika.rs",
        "email": "slavica@ginekomedika.rs",
        "contact_name": "Ginekomedika Ordinacija",
        "role": "Privatna specijalistička ginekološka ordinacija Beograd",
        "query": "ginekolog ordinacija pregledi dijagnostika beograd ginekomedika",
        "lighthouse_score": 40,
        "lcp_ms": 6000,
        "tbt_ms": 590,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Nameštaj Radović Enterijer",
        "url": "https://radovic-enterijer.com",
        "email": "office@radovic-enterijer.com",
        "contact_name": "Nameštaj Radović Enterijer",
        "role": "Proizvodnja nameštaja od masiva i opremanje enterijera Požega",
        "query": "namestaj enterijer masiv trpezarije radovic enterijer",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 620,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 215.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
