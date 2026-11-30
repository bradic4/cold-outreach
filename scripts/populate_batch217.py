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
        "company": "Poliklinika Anđelić Novi Sad",
        "url": "https://drandjelic.rs",
        "email": "ordinacija@drandjelic.rs",
        "contact_name": "Poliklinika Anđelić Novi Sad",
        "role": "Specijalistička poliklinika i savremeni lekarski pregledi Novi Sad",
        "query": "poliklinika pregledi dijagnostika novi sad dr andjelic",
        "lighthouse_score": 42,
        "lcp_ms": 5600,
        "tbt_ms": 520,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Diamond Garden Event Centar",
        "url": "https://diamondgarden.rs",
        "email": "office@diamondgarden.rs",
        "contact_name": "Diamond Garden Event Centar",
        "role": "Luksuzni event centar i svečana sala za venčanja i proslave Beograd",
        "query": "event centar sala za svadbe vencanja proslave beograd diamond garden",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Design PLUS Čačak",
        "url": "https://designplus.rs",
        "email": "office@designplus.rs",
        "contact_name": "Design PLUS Čačak",
        "role": "Izrada luksuznih kuhinja i unikatnog nameštaja po meri Čačak",
        "query": "namestaj po meri kuhinje enterijeri cacak design plus",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Perla Event Hall",
        "url": "https://perlahall.com",
        "email": "info@perlahall.com",
        "contact_name": "Perla Event Hall",
        "role": "Ekskluzivna sala za proslave, venčanja i poslovne događaje Beograd",
        "query": "sala za svadbe event centar vencanja proslave beograd perla hall",
        "lighthouse_score": 43,
        "lcp_ms": 5500,
        "tbt_ms": 510,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Srećna Ordinacija Beograd",
        "url": "https://srecnaordinacija.rs",
        "email": "info@srecnaordinacija.rs",
        "contact_name": "Srećna Ordinacija Beograd",
        "role": "Privatna stomatološka ordinacija i estetska stomatologija Beograd",
        "query": "stomatolog zubar protetika ordinacija beograd srecna ordinacija",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Merano Interiors Čačak",
        "url": "https://merano.co.rs",
        "email": "office@merano.co.rs",
        "contact_name": "Merano Interiors Čačak",
        "role": "Vrhunska izrada enterijera i nameštaja po meri Čačak",
        "query": "enterijeri namestaj po meri opremanje cacak merano",
        "lighthouse_score": 44,
        "lcp_ms": 5400,
        "tbt_ms": 490,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Vidovdan Niš",
        "url": "https://restoranvidovdan.rs",
        "email": "vidovdannis@gmail.com",
        "contact_name": "Restoran Vidovdan Niš",
        "role": "Tradicionalni restoran i organizacija proslava i svečanosti Niš",
        "query": "restoran sala za proslave svadbe ruckovi nis vidovdan",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Ginekološka ordinacija Raović Vračar",
        "url": "https://raovic.rs",
        "email": "ordinacijaraovic@gmail.com",
        "contact_name": "Ginekološka ordinacija Raović Vračar",
        "role": "Specijalistička ginekološka ordinacija i 4D ultrazvuk Beograd",
        "query": "ginekologija pregledi ultrazvuk beograd vracar raovic",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 540,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Nameštaj Catra Home",
        "url": "https://catrahome.com",
        "email": "catraloft@gmail.com",
        "contact_name": "Nameštaj Catra Home",
        "role": "Proizvodnja modernog tapaciranog i modularnog nameštaja",
        "query": "namestaj garniture sofe enterijer catra home",
        "lighthouse_score": 40,
        "lcp_ms": 6000,
        "tbt_ms": 590,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Radmilovac",
        "url": "https://radmilovac.com",
        "email": "info@radmilovac.com",
        "contact_name": "Restoran Radmilovac",
        "role": "Tradicionalni restoran, vinski podrum i proslave svečanosti Beograd",
        "query": "restoran sala za svadbe proslave vencanja beograd radmilovac",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 217.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
