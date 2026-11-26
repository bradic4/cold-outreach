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
        "company": "Poliklinika Polimedika",
        "url": "https://polimedika.rs",
        "email": "medikainterna@gmail.com",
        "contact_name": "Poliklinika Polimedika",
        "role": "Specijalistička poliklinika, interna medicina i ultrazvuk Kula",
        "query": "poliklinika interna medicina ultrazvuk dijagnostika kula polimedika",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 590,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Bela Vila",
        "url": "https://belavila.rs",
        "email": "restoranlovac@belavila.rs",
        "contact_name": "Restoran Bela Vila",
        "role": "Restoran i elegantna svečana sala za proslave i svadbe Kikinda",
        "query": "restoran svecana sala za svadbe proslave kikinda bela vila",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 610,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Gačević Nameštaj",
        "url": "https://namestajgacevic.rs",
        "email": "gacevicnikola7@gmail.com",
        "contact_name": "Gačević Nameštaj",
        "role": "Projektovanje i unikatna izrada kuhinja i nameštaja po meri Požega",
        "query": "namestaj kuhinje po meri ugradni plakari pozega gacevic",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 630,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Neurobalans Ordinacija",
        "url": "https://neurobalans.rs",
        "email": "ordinacija@neurobalans.rs",
        "contact_name": "Neurobalans Ordinacija",
        "role": "Specijalistička neurološka ordinacija i kolor dopler dijagnostika Pančevo",
        "query": "specijalisticka neuroloska ordinacija dijagnostika pancevo neurobalans",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 520,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Jelen Salaš",
        "url": "https://jelensalas.com",
        "email": "kontakt@jelensalas.com",
        "contact_name": "Jelen Salaš",
        "role": "Salaš, restoran i organizacija proslava i svadbi na otvorenom Palić",
        "query": "salas restoran sala za proslave svadbe palic jelen salas",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 570,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Alta Medika",
        "url": "https://altamedika.com",
        "email": "dcaltamedika@gmail.com",
        "contact_name": "Poliklinika Alta Medika",
        "role": "Specijalistički dijagnostički centar i poliklinika Požega",
        "query": "dijagnosticki centar poliklinika laboratorija pozega alta medika",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 540,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Garden House Apatin",
        "url": "https://gardenhouseapatin.com",
        "email": "gardenhouseapatin@gmail.com",
        "contact_name": "Garden House Apatin",
        "role": "Ekskluzivna svečana sala i event centar za venčanja Apatin",
        "query": "svecana sala za svadbe event centar proslave apatin garden house",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Opšta Bolnica Sveti Nikola",
        "url": "https://bolnicasvnikola.co.rs",
        "email": "svnikolaj@mts.rs",
        "contact_name": "Opšta Bolnica Sveti Nikola",
        "role": "Privatna bolnica, hirurgija i savremena dijagnostika Kraljevo",
        "query": "privatna bolnica hirurgija dijagnostika kraljevo sveti nikola",
        "lighthouse_score": 45,
        "lcp_ms": 5400,
        "tbt_ms": 510,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Elitte Palić Mala Gostiona",
        "url": "https://elittepalic.rs",
        "email": "office@elittepalic.rs",
        "contact_name": "Elitte Palić Mala Gostiona",
        "role": "Tradicionalan restoran i organizacija gala svadbi i svečanosti Palić",
        "query": "restoran sala za svadbe proslave palic elitte mala gostiona",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Odžaci",
        "url": "https://poliklinikaodzaci.rs",
        "email": "poliklinika.odzaci@gmail.com",
        "contact_name": "Poliklinika Odžaci",
        "role": "Specijalistička poliklinika, laboratorija i ultrazvuk Odžaci",
        "query": "poliklinika specijalisticki pregledi ultrazvuk laboratorija odzaci",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 202.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
