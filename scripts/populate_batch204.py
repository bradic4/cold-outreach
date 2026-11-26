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
        "company": "Hotel Palisad",
        "url": "https://palisad.rs",
        "email": "prodaja@palisad.rs",
        "contact_name": "Hotel Palisad",
        "role": "Hotel, ekskluzivan restoran i svečane sale za venčanja Zlatibor",
        "query": "hotel restoran svecana sala za svadbe zlatibor palisad",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 580,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika AS Medica Zlatibor",
        "url": "https://asmedica-zlatibor.com",
        "email": "asmedicazlatibor@gmail.com",
        "contact_name": "Poliklinika AS Medica Zlatibor",
        "role": "Specijalistička poliklinika, interna medicina i ultrazvuk Zlatibor",
        "query": "poliklinika interna medicina ultrazvuk dijagnostika zlatibor as medica",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 610,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Jovanović Stil",
        "url": "https://namestajpomeri.co.rs",
        "email": "jovanovic.stil@gmail.com",
        "contact_name": "Jovanović Stil",
        "role": "Projektovanje i unikatna izrada kuhinja i nameštaja po meri Aleksinac",
        "query": "namestaj kuhinje po meri ugradni plakari aleksinac jovanovic stil",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 630,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Dr Jovašević",
        "url": "https://poliklinikajovasevic.rs",
        "email": "info@poliklinikajovasevic.rs",
        "contact_name": "Poliklinika Dr Jovašević",
        "role": "Specijalistička poliklinika i savremena dijagnostika Bajina Bašta",
        "query": "poliklinika specijalisticki pregledi dijagnostika bajina basta jovasevic",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 520,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "TK Enterijer",
        "url": "https://tkenterijer.rs",
        "email": "office@tranzitkomerc.com",
        "contact_name": "TK Enterijer",
        "role": "Izrada modernih kuhinja i kompletnog nameštaja po meri Leskovac",
        "query": "namestaj kuhinje po meri 3d projektovanje leskovac tk enterijer",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 570,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Aviva",
        "url": "https://poliklinikaaviva.rs",
        "email": "info@poliklinikaaviva.rs",
        "contact_name": "Poliklinika Aviva",
        "role": "Specijalistička poliklinika, endoskopija i napredna dijagnostika Niš",
        "query": "poliklinika dijagnostika interna medicina nis aviva",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 540,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Vila Nešić",
        "url": "https://mn.co.rs",
        "email": "mn.vilanesic@mn.co.rs",
        "contact_name": "Vila Nešić",
        "role": "Restoran, svečana sala i kompleks za svadbe i proslave Loznica",
        "query": "restoran svecana sala za svadbe proslave loznica vila nesic",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Inula Medic",
        "url": "https://inulamedic.rs",
        "email": "office@inulamedic.rs",
        "contact_name": "Poliklinika Inula Medic",
        "role": "Specijalistička poliklinika i savremena dijagnostika Niš",
        "query": "poliklinika specijalisticki pregledi dijagnostika nis inula medic",
        "lighthouse_score": 45,
        "lcp_ms": 5400,
        "tbt_ms": 510,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Casa Grande Nameštaj",
        "url": "https://casagrande.rs",
        "email": "casagrandenamestaj@gmail.com",
        "contact_name": "Casa Grande Nameštaj",
        "role": "Salon i unikatna izrada modernih kuhinja i nameštaja po meri Niš",
        "query": "salon namestaja kuhinje po meri nis casa grande",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Poligin",
        "url": "https://poliklinikapoligin.rs",
        "email": "info@poliklinikapoligin.rs",
        "contact_name": "Poliklinika Poligin",
        "role": "Specijalistička poliklinika, ginekologija i 4D ultrazvuk Niš",
        "query": "poliklinika ginekologija ultrazvuk dijagnostika nis poligin",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Longa Vita",
        "url": "https://longavita.rs",
        "email": "longavita.srbija@gmail.com",
        "contact_name": "Poliklinika Longa Vita",
        "role": "Integrativna poliklinika i savremena dijagnostika Niš",
        "query": "poliklinika integrativna medicina dijagnostika nis longa vita",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
        "tbt_ms": 620,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 204.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
