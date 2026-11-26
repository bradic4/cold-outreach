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
        "company": "Lukić Medica",
        "url": "https://lukicmedica.rs",
        "email": "office@lukicmedica.rs",
        "contact_name": "Lukić Medica",
        "role": "Specijalistički medicinski centar i medicina rada Aranđelovac",
        "query": "poliklinika medicina rada arandjelovac lukic medica",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 580,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika AS Medic",
        "url": "https://asmedic.rs",
        "email": "info@asmedic.rs",
        "contact_name": "Poliklinika AS Medic",
        "role": "Specijalistička poliklinika, interna medicina i hirurgija Vrnjačka Banja",
        "query": "poliklinika interna medicina vrnjacka banja as medic",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 610,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Medica Stepanović",
        "url": "https://medicastepanovic.rs",
        "email": "medica.stepanovic@gmail.com",
        "contact_name": "Poliklinika Medica Stepanović",
        "role": "Specijalistička poliklinika i savremena dijagnostika Trstenik",
        "query": "poliklinika dijagnostika trstenik medica stepanovic",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Maxx Medic",
        "url": "https://maxxmedic.rs",
        "email": "maxxmedic@gmail.com",
        "contact_name": "Poliklinika Maxx Medic",
        "role": "Specijalistička poliklinika i interna medicina Aleksinac",
        "query": "poliklinika interna medicina aleksinac maxx medic",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 630,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Topmedik",
        "url": "https://topmedik.rs",
        "email": "info@topmedik.rs",
        "contact_name": "Poliklinika Topmedik",
        "role": "Dom zdravlja, poliklinika i ultrazvučna dijagnostika Prokuplje",
        "query": "poliklinika dom zdravlja dijagnostika prokuplje topmedik",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 590,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "IN-STAN Stolarija",
        "url": "https://in-stan.rs",
        "email": "ivanvb85@gmail.com",
        "contact_name": "IN-STAN Stolarija",
        "role": "Izrada modernih kuhinja i nameštaja po meri Vrnjačka Banja",
        "query": "kuhinje po meri namestaj vrnjacka banja in stan",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 570,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Stella",
        "url": "https://stella.co.rs",
        "email": "office@stella.co.rs",
        "contact_name": "Restoran Stella",
        "role": "Restoran i svečana sala za svadbe i veselja Prokuplje",
        "query": "restoran sala za svadbe vencanja prokuplje stella",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 660,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Hotel Lux",
        "url": "https://hotellux.rs",
        "email": "office@hotellux.rs",
        "contact_name": "Hotel Lux",
        "role": "Hotel, restoran i velika svečana sala za svadbe i proslave",
        "query": "hotel sala za svadbe vencanja proslave zajecar lux",
        "lighthouse_score": 40,
        "lcp_ms": 6000,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Stara Pivnica",
        "url": "https://starapivnica.rs",
        "email": "pivnicabor@gmail.com",
        "contact_name": "Restoran Stara Pivnica",
        "role": "Restoran i banket sale za svadbe i proslave Bor",
        "query": "restoran banket sala za svadbe bor stara pivnica",
        "lighthouse_score": 37,
        "lcp_ms": 6400,
        "tbt_ms": 670,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Dva Brata",
        "url": "https://dvabrata.rs",
        "email": "restdvabrata@yahoo.com",
        "contact_name": "Restoran Dva Brata",
        "role": "Tradicionalni restoran i sala za proslave i svečanosti Zaječar",
        "query": "restoran sala za proslave zajecar dva brata",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 600,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 198.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
