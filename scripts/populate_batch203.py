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
        "company": "Dom Zdravlja Life Care",
        "url": "https://domzdravljalifecare.rs",
        "email": "office@domzdravljalifecare.rs",
        "contact_name": "Dom Zdravlja Life Care",
        "role": "Privatni dom zdravlja, kardiologija i laboratorijska dijagnostika Kragujevac",
        "query": "dom zdravlja poliklinika laboratorija dijagnostika kragujevac life care",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 580,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Jezero",
        "url": "https://restoranjezero.rs",
        "email": "office@restoranjezero.rs",
        "contact_name": "Restoran Jezero",
        "role": "Restoran i prostrana svečana sala za proslave i venčanja Kragujevac",
        "query": "restoran svecana sala za svadbe proslave kragujevac jezero",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 610,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Univer Prof",
        "url": "https://univerprof.rs",
        "email": "univerprof1@gmail.com",
        "contact_name": "Univer Prof",
        "role": "Projektovanje i izrada modernih kuhinja i nameštaja po meri Kragujevac",
        "query": "namestaj kuhinje po meri ugradni plakari kragujevac univer prof",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 630,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Hotel Ženeva LUX",
        "url": "https://zenevalux.com",
        "email": "office@zenevalux.com",
        "contact_name": "Hotel Ženeva LUX",
        "role": "Hotel, ekskluzivan restoran i sala Superior za gala venčanja Kragujevac",
        "query": "hotel svecana sala za svadbe vencanja kragujevac zeneva lux",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 520,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Capitol Medical",
        "url": "https://capitolmedical.rs",
        "email": "info@capitolmedical.rs",
        "contact_name": "Capitol Medical",
        "role": "Specijalistička poliklinika i savremena laboratorija Kragujevac",
        "query": "poliklinika laboratorija specijalisticki pregledi kragujevac capitol medical",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 570,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Woodland Resort",
        "url": "https://woodland.rs",
        "email": "office@woodland.rs",
        "contact_name": "Woodland Resort",
        "role": "Resort, svečana sala i organizacija svadbi na otvorenom Šumarice Kragujevac",
        "query": "resort svecana sala svadbe na otvorenom kragujevac woodland",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 540,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Ordinacija PulsMedic",
        "url": "https://pulsmedic.rs",
        "email": "nenad@pulsmedic.rs",
        "contact_name": "Ordinacija PulsMedic",
        "role": "Specijalistička lekarska ordinacija i ultrazvučna dijagnostika Gornji Milanovac",
        "query": "specijalisticka ordinacija ultrazvuk dijagnostika gornji milanovac pulsmedic",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran i Sala Simeun",
        "url": "https://restoransimeun.rs",
        "email": "info@restoransimeun.rs",
        "contact_name": "Restoran i Sala Simeun",
        "role": "Restoran i velika svečana sala za proslave i svadbe Aranđelovac",
        "query": "restoran svecana sala za svadbe proslave arandjelovac simeun",
        "lighthouse_score": 45,
        "lcp_ms": 5400,
        "tbt_ms": 510,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Tesla Medic MR",
        "url": "https://teslamedic.rs",
        "email": "office@teslamedic.rs",
        "contact_name": "Tesla Medic MR",
        "role": "Specijalistički radiološki centar za magnetnu rezonancu 1.5T Kragujevac",
        "query": "magnetna rezonanca radioloski dijagnosticki centar kragujevac tesla medic",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Hotel Oplenac",
        "url": "https://hoteloplenac.com",
        "email": "office@hoteloplenac.com",
        "contact_name": "Hotel Oplenac",
        "role": "Istorijski hotel, restoran i ambijent za gala proslave i svadbe Topola",
        "query": "hotel restoran sala za svadbe proslave topola oplenac",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 203.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
