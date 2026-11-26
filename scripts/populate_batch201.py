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
        "company": "Poliklinika Jeremić",
        "url": "https://poliklinikajeremic.com",
        "email": "voutchko@gmail.com",
        "contact_name": "Poliklinika Jeremić",
        "role": "Specijalistička poliklinika, interna medicina i ultrazvuk Smederevo",
        "query": "poliklinika interna medicina ultrazvuk smederevo jeremic",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 590,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Specijalistička ordinacija Bormedik",
        "url": "https://bormedik.rs",
        "email": "info@bormedik.rs",
        "contact_name": "Specijalistička ordinacija Bormedik",
        "role": "Specijalistička lekarska ordinacija i dijagnostika Smederevska Palanka",
        "query": "specijalisticka ordinacija dijagnostika smederevska palanka bormedik",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 610,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Svečana Sala Belvedere",
        "url": "https://belvedere-srebrnojezero.rs",
        "email": "belvedere@sli-resort.com",
        "contact_name": "Svečana Sala Belvedere",
        "role": "Ekskluzivna svečana sala i organizacija svadbi Srebrno Jezero",
        "query": "svecana sala za svadbe vencanja srebrno jezero belvedere",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 640,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Vila i Restoran Dinčić",
        "url": "https://vila-restorandincic.rs",
        "email": "restorandincic@gmail.com",
        "contact_name": "Vila i Restoran Dinčić",
        "role": "Vila, restoran i organizacija proslava i svadbi Veliko Gradište",
        "query": "restoran sala za proslave svadbe veliko gradiste dincic",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 530,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Nemit Nameštaj",
        "url": "https://nemitnamestaj.rs",
        "email": "nemitnamestaj@gmail.com",
        "contact_name": "Nemit Nameštaj",
        "role": "Projektovanje i unikatna izrada kuhinja i nameštaja po meri Niš",
        "query": "namestaj kuhinje po meri ugradni plakari nis nemit",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 580,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Dunja Nameštaj",
        "url": "https://dunjanamestaj.com",
        "email": "namestaj_dunja@hotmail.rs",
        "contact_name": "Dunja Nameštaj",
        "role": "Salon nameštaja i enterijerska izrada kuhinja po meri Prokuplje",
        "query": "salon namestaja kuhinje po meri prokuplje dunja",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 550,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Internistička Ordinacija Alekmed",
        "url": "https://alekmed.rs",
        "email": "alekmedzajecar@gmail.com",
        "contact_name": "Internistička Ordinacija Alekmed",
        "role": "Specijalistička internistička i kardiološka ordinacija Zaječar",
        "query": "internisticka ordinacija kardiologija dijagnostika zajecar alekmed",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Hotel Inex Negotin",
        "url": "https://hotelinexnegotin.com",
        "email": "inexhotel@live.com",
        "contact_name": "Hotel Inex Negotin",
        "role": "Hotel i moderna svečana sala za svadbe i bankete Negotin",
        "query": "hotel svecana sala za svadbe negotin inex",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 600,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Hausmarket",
        "url": "https://hausmarket.rs",
        "email": "maticbora@yahoo.com",
        "contact_name": "Hausmarket",
        "role": "Salon i 3D izrada modernih kuhinja i nameštaja po meri Negotin",
        "query": "namestaj kuhinje po meri salon enterijer negotin hausmarket",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 570,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Dr Lune",
        "url": "https://drlune.rs",
        "email": "dclunepozega@gmail.com",
        "contact_name": "Poliklinika Dr Lune",
        "role": "Poliklinika i savremeni radiološki dijagnostički centar Užice Požega",
        "query": "poliklinika dijagnosticki centar radiologija uzice pozega dr lune",
        "lighthouse_score": 45,
        "lcp_ms": 5400,
        "tbt_ms": 510,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 201.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
