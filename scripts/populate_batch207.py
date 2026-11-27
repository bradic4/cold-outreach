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
        "company": "Imperium Hall Beograd",
        "url": "https://imperiumhall.rs",
        "email": "info@imperiumhall.rs",
        "contact_name": "Imperium Hall Beograd",
        "role": "Ekskluzivna svečana sala i luksuzan event centar za svadbe Beograd",
        "query": "svecana sala za svadbe vencanja proslave beograd imperium hall",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Millenium Medic",
        "url": "https://milleniummedic.rs",
        "email": "ordinacija@milleniummedic.rs",
        "contact_name": "Poliklinika Millenium Medic",
        "role": "Specijalistička poliklinika i savremeni dijagnostički pregledi Beograd",
        "query": "poliklinika dijagnostika specijalisticki pregledi beograd millenium medic",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 520,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Primavera Enterijeri",
        "url": "https://primavera.rs",
        "email": "info@primavera.rs",
        "contact_name": "Primavera Enterijeri",
        "role": "Projektovanje i unikatna izrada vrhunskih kuhinja i nameštaja po meri Beograd",
        "query": "namestaj kuhinje po meri ugradni plakari beograd primavera",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Azzaro Event Centar",
        "url": "https://azzaroclub.rs",
        "email": "prodaja@azzaroclub.rs",
        "contact_name": "Azzaro Event Centar",
        "role": "Moderan event centar i sale za venčanja i korporativne proslave Beograd",
        "query": "event centar svecana sala svadbe proslave beograd azzaro",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 530,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Badawi",
        "url": "https://badawi.rs",
        "email": "poliklinika@badawi.rs",
        "contact_name": "Poliklinika Badawi",
        "role": "Specijalistička poliklinika, interna medicina i savremena dijagnostika Subotica",
        "query": "poliklinika specijalisticki pregledi dijagnostika subotica badawi",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 580,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Stefany Nameštaj",
        "url": "https://stefany.rs",
        "email": "stefanymilcentar@gmail.com",
        "contact_name": "Stefany Nameštaj",
        "role": "Proizvodnja i prodaja kvalitetnog nameštaja i kuhinja za dom Kruševac",
        "query": "namestaj po meri kuhinje spavace sobe krusevac stefany",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 640,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Lovac",
        "url": "https://restoranlovac.rs",
        "email": "info@restoranlovac.rs",
        "contact_name": "Restoran Lovac",
        "role": "Kultni beogradski restoran i organizacija privatnih i poslovnih svečanosti Vračar",
        "query": "restoran proslave poslovni ruckovi vencanja beograd vracar lovac",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Rea Medika",
        "url": "https://reamedika.rs",
        "email": "info@reamedika.rs",
        "contact_name": "Poliklinika Rea Medika",
        "role": "Ekskluzivna poliklinika za estetsku medicinu i antiejdžing Beograd",
        "query": "poliklinika estetska medicina tretmani dermatologija beograd rea medika",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 570,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "M Dizajn i Arhitektura",
        "url": "https://mdizajnarhitektura.co.rs",
        "email": "kontakt@mdizajnarhitektura.co.rs",
        "contact_name": "M Dizajn i Arhitektura",
        "role": "Arhitektonsko projektovanje i izrada unikatnog enterijerskog nameštaja Novi Sad",
        "query": "enterijer arhitektura izrada namestaja po meri novi sad m dizajn",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 540,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Careva Ćuprija",
        "url": "https://carevacuprija.rs",
        "email": "info@carevacuprija.rs",
        "contact_name": "Restoran Careva Ćuprija",
        "role": "Istorijski restoran domaće kuhinje i organizacija proslava i venčanja Beograd",
        "query": "restoran organizacija svadbi proslava beograd senjak careva cuprija",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 207.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
