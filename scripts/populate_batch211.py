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
        "company": "Restoran Piknik",
        "url": "https://piknik.rs",
        "email": "info@piknik.rs",
        "contact_name": "Restoran Piknik",
        "role": "Poznati restoran na Dunavu i organizacija venčanja i proslava Novi Sad",
        "query": "restoran proslave svecana sala vencanja novi sad ribarac piknik",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Specijalistička ordinacija Dr Vuković",
        "url": "https://drvukovic.rs",
        "email": "stomatologijavukovic@gmail.com",
        "contact_name": "Specijalistička ordinacija Dr Vuković",
        "role": "Specijalistička stomatološka ordinacija i estetska implantologija Novi Sad",
        "query": "ordinacija stomatologija implantologija estetika novi sad dr vukovic",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 590,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Bionique Biro",
        "url": "https://bionique.rs",
        "email": "office@bionique.rs",
        "contact_name": "Bionique Biro",
        "role": "Dizajn studio za arhitekturu enterijera i unikatni nameštaj po meri Beograd",
        "query": "arhitektura dizajn enterijera izrada namestaja po meri beograd bionique",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 640,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Morava",
        "url": "https://restoranmorava.rs",
        "email": "restoranmorava@gmail.com",
        "contact_name": "Restoran Morava",
        "role": "Tradicionalan restoran domaće kuhinje i organizacija proslava Čačak",
        "query": "restoran svecana sala proslave vencanja cacak morava",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 510,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Atina",
        "url": "https://poliklinikaatina.rs",
        "email": "atinans@yahoo.com",
        "contact_name": "Poliklinika Atina",
        "role": "Specijalistička poliklinika, ginekologija i ultrazvučna dijagnostika Novi Sad",
        "query": "poliklinika ginekologija ultrazvuk dijagnostika novi sad atina",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Elegant Render",
        "url": "https://elegantrender.rs",
        "email": "info@elegantrender.com",
        "contact_name": "Elegant Render",
        "role": "Projektovanje enterijera, 3D vizuelizacija i nameštaj po meri Beograd",
        "query": "dizajn enterijera 3d render namestaj po meri beograd elegant render",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 530,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Bajka",
        "url": "https://restoranbajka.rs",
        "email": "rezervacije@restoranbajka.rs",
        "contact_name": "Restoran Bajka",
        "role": "Ekskluzivan restoran i bajkovita svečana sala za svadbe Košutnjak",
        "query": "restoran svecana sala za svadbe proslave kosutnjak beograd bajka",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Salas 137",
        "url": "https://salas137.rs",
        "email": "info@salas137.rs",
        "contact_name": "Restoran Salas 137",
        "role": "Autentični vojvođanski salaš i organizacija venčanja i proslava Čenej",
        "query": "salas proslave svecana sala vencanja novi sad cenej salas 137",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Sumadijski Kutak",
        "url": "https://sumadijskikutak.rs",
        "email": "office@sumadijskikutak.net",
        "contact_name": "Restoran Sumadijski Kutak",
        "role": "Etno restoran i prelepa svečana sala za venčanja i događaje Barajevo",
        "query": "etno restoran svecana sala svadbe proslave barajevo sumadijski kutak",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Zvezdara Teatar",
        "url": "https://restoranzvezdarateatar.com",
        "email": "restoranzvezdarateatar@gmail.com",
        "contact_name": "Restoran Zvezdara Teatar",
        "role": "Urbani restoran domaće kuhinje i organizacija proslava Zvezdara",
        "query": "restoran proslave vencanja poslovni ruckovi beograd zvezdara teatar",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
        "tbt_ms": 630,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 211.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
