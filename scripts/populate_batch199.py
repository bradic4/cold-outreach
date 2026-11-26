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
        "company": "Poliklinika NMedic",
        "url": "https://nmedic.rs",
        "email": "poliklinika@nmedic.rs",
        "contact_name": "Poliklinika NMedic",
        "role": "Specijalistička poliklinika i savremena dijagnostika Knjaževac",
        "query": "poliklinika dijagnostika knjazevac nmedic",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 580,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Florida Resort",
        "url": "https://floridaresortbp.rs",
        "email": "direktor@floridaresortbp.rs",
        "contact_name": "Florida Resort",
        "role": "Resort, ekskluzivan restoran i sala za venčanja Bačka Palanka",
        "query": "restoran sala za svadbe vencanja backa palanka florida",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Bios Lab",
        "url": "https://poliklinikabioslab.rs",
        "email": "cubojan@gmail.com",
        "contact_name": "Poliklinika Bios Lab",
        "role": "Specijalistička poliklinika, laboratorija i 4D ultrazvuk Bačka Palanka",
        "query": "poliklinika laboratorija backa palanka bios lab",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Grand Hotel",
        "url": "https://grandhotelrestoran.rs",
        "email": "hotelgrandrecepcija@gmail.com",
        "contact_name": "Grand Hotel",
        "role": "Hotel, restoran i svečane sale za svadbe i proslave Bačka Palanka",
        "query": "hotel restoran sala za svadbe backa palanka grand",
        "lighthouse_score": 37,
        "lcp_ms": 6400,
        "tbt_ms": 680,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Echomedica",
        "url": "https://poliklinikaechomedica.rs",
        "email": "ordinacija.echomedica@gmail.com",
        "contact_name": "Poliklinika Echomedica",
        "role": "Interna medicina, kardiologija i ultrazvučna dijagnostika Vrbas",
        "query": "poliklinika kardiologija vrbas echomedica",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 570,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Salaš Orah",
        "url": "https://salasorah.com",
        "email": "info@salasorah.com",
        "contact_name": "Salaš Orah",
        "role": "Autentičan vojvođanski salaš i prostor za svadbe i proslave Vrbas",
        "query": "salas restoran za svadbe proslave vrbas orah",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 630,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Polomed",
        "url": "https://polomed.rs",
        "email": "polomedbecej@gmail.com",
        "contact_name": "Poliklinika Polomed",
        "role": "Specijalistička poliklinika i medicinski pregledi Bečej",
        "query": "poliklinika becej polomed",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 590,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Hotel Tiski Cvet",
        "url": "https://tiskicvet.com",
        "email": "tiskicvet@gmail.com",
        "contact_name": "Hotel Tiski Cvet",
        "role": "Hotel i velika restoranska sala za svadbe i svečanosti",
        "query": "hotel sala za svadbe vencanja novi becej tiski cvet",
        "lighthouse_score": 40,
        "lcp_ms": 6000,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Medica Netter",
        "url": "https://medicanetter.com",
        "email": "info@medicanetter.com",
        "contact_name": "Medica Netter",
        "role": "Specijalistički medicinski centar i rehabilitacija Senta",
        "query": "poliklinika medicinski centar senta medica netter",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Dr Boroš Djevi",
        "url": "https://poliklinikaborosdjevi.rs",
        "email": "poliklinikaborosdjevi@gmail.com",
        "contact_name": "Poliklinika Dr Boroš Djevi",
        "role": "Specijalistička poliklinika, radiologija i kardiologija Senta",
        "query": "poliklinika radiologija senta dr boros djevi",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 199.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
