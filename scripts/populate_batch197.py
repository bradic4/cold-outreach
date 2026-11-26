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
        "company": "Poliklinika Dr Korkut",
        "url": "https://poliklinikakorkut.rs",
        "email": "info@poliklinikakorkut.rs",
        "contact_name": "Poliklinika Dr Korkut",
        "role": "Specijalistička poliklinika i kardiološki pregledi Inđija",
        "query": "poliklinika kardiologija indjija dr korkut",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 580,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Pinokio Nameštaj",
        "url": "https://pinokionamestaj.rs",
        "email": "info@pinokionamestaj.rs",
        "contact_name": "Pinokio Nameštaj",
        "role": "Projektovanje i izrada kuhinja po meri Kraljevo",
        "query": "kuhinje po meri namestaj kraljevo pinokio",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 640,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "R-Medica Pazova",
        "url": "https://rmedica.rs",
        "email": "info@rmedica.rs",
        "contact_name": "R-Medica Pazova",
        "role": "Poliklinika, radiološka i ultrazvučna dijagnostika Nova Pazova",
        "query": "poliklinika radiologija nova pazova rmedica",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 590,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "MiNi-Kom Nameštaj",
        "url": "https://mini-kom.co.rs",
        "email": "minikomnamestaj@gmail.com",
        "contact_name": "MiNi-Kom Nameštaj",
        "role": "Proizvodnja modernih kuhinja i enterijera po meri Kragujevac",
        "query": "kuhinje po meri namestaj kragujevac mini kom",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 570,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Ramović",
        "url": "https://poliklinikaramovic.com",
        "email": "info@poliklinikaramovic.com",
        "contact_name": "Poliklinika Ramović",
        "role": "Specijalistička poliklinika i savremena laboratorijska dijagnostika Novi Pazar",
        "query": "poliklinika laboratorija novi pazar ramovic",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Hotel Kruna Elegant",
        "url": "https://hotelkruna.com",
        "email": "office@hotelkruna.com",
        "contact_name": "Hotel Kruna Elegant",
        "role": "Hotel, ekskluzivni restoran i svečane sale za svadbe Aranđelovac",
        "query": "hotel sala za svadbe vencanja proslave arandjelovac kruna",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Grlica",
        "url": "https://poliklinikagrlica.rs",
        "email": "office@poliklinikagrlica.rs",
        "contact_name": "Poliklinika Grlica",
        "role": "Specijalistička poliklinika, kardiologija i pedijatrija Novi Pazar",
        "query": "poliklinika kardiologija novi pazar grlica",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Nota Event Centar",
        "url": "https://notaevent.rs",
        "email": "vojinskijazz@gmail.com",
        "contact_name": "Nota Event Centar",
        "role": "Moderan event centar i svečana sala za svadbe i proslave Aranđelovac",
        "query": "event centar sala za svadbe proslave arandjelovac nota",
        "lighthouse_score": 40,
        "lcp_ms": 6000,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Arhimed",
        "url": "https://poliklinika-arhimed.com",
        "email": "ordinacija@poliklinika-arhimed.com",
        "contact_name": "Poliklinika Arhimed",
        "role": "Specijalistička poliklinika i savremeni medicinski pregledi Čačak",
        "query": "poliklinika cacak arhimed",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 580,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Prima Medika",
        "url": "https://primamedika.rs",
        "email": "info@primamedika.rs",
        "contact_name": "Poliklinika Prima Medika",
        "role": "Specijalistička poliklinika, ultrazvučna i laboratorijska dijagnostika Gornji Milanovac",
        "query": "poliklinika dijagnostika gornji milanovac prima medika",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 197.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
