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
        "company": "Poliklinika Expert Medic",
        "url": "https://expertmedic.rs",
        "email": "info@expertmedic.rs",
        "contact_name": "Poliklinika Expert Medic",
        "role": "Specijalistička poliklinika i savremena dijagnostika Sremska Mitrovica",
        "query": "poliklinika dijagnostika sremska mitrovica expert medic",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 590,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Rumedik",
        "url": "https://rumedik.rs",
        "email": "rumedik777@gmail.com",
        "contact_name": "Poliklinika Rumedik",
        "role": "Specijalistička poliklinika i ultrazvučna dijagnostika Ruma",
        "query": "poliklinika dijagnostika ruma rumedik",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 570,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Dr Višnjevac",
        "url": "https://poliklinikadrvisnjevac.rs",
        "email": "ordinacija@poliklinikadrvisnjevac.rs",
        "contact_name": "Poliklinika Dr Višnjevac",
        "role": "Specijalistička poliklinika i 4D ultrazvučna dijagnostika Inđija",
        "query": "poliklinika dijagnostika indjija dr visnjevac",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Ordinacija Zdravlje",
        "url": "https://ordinacijazdravlje.rs",
        "email": "kontakt@ordinacijazdravlje.rs",
        "contact_name": "Ordinacija Zdravlje",
        "role": "Specijalistička ordinacija, digitalna radiologija i interna medicina Stara Pazova",
        "query": "ordinacija radiologija stara pazova zdravlje",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Soul Design Enterijer",
        "url": "https://souldesignenterijer.com",
        "email": "souldesignenterijer@gmail.com",
        "contact_name": "Soul Design Enterijer",
        "role": "Projektovanje i izrada modernih kuhinja i enterijera po meri Ruma",
        "query": "kuhinje po meri enterijer ruma soul design",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 630,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Stolarija Hrast",
        "url": "https://stolarijahrast.rs",
        "email": "kontakt@stolarijahrast.rs",
        "contact_name": "Stolarija Hrast",
        "role": "Izrada luksuznih kuhinja po meri i enterijera",
        "query": "kuhinje po meri namestaj stolarija hrast",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 560,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Vila Atina",
        "url": "https://vilaatina.com",
        "email": "office@vilaatina.com",
        "contact_name": "Vila Atina",
        "role": "Restorani i luksuzne svečane sale za svadbe i proslave Stara Pazova",
        "query": "restoran sala za svadbe proslave stara pazova vila atina",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 660,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Salaš Isailovi",
        "url": "https://salas-isailovi.rs",
        "email": "salas.isailovi@gmail.com",
        "contact_name": "Salaš Isailovi",
        "role": "Autentičan salaš i prostor za svadbe i proslave Sremska Mitrovica",
        "query": "salas restoran za svadbe proslave sremska mitrovica isailovi",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 600,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Hotel Srbija Vršac",
        "url": "https://hotelsrbija.rs",
        "email": "office@hotelsrbija.rs",
        "contact_name": "Hotel Srbija Vršac",
        "role": "Hotel i ekskluzivne banket sale za svadbe i proslave Vršac",
        "query": "hotel banket sala za svadbe vencanja vrsac srbija",
        "lighthouse_score": 37,
        "lcp_ms": 6400,
        "tbt_ms": 680,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Megdan",
        "url": "https://restoranmegdan.com",
        "email": "info@restoranmegdan.com",
        "contact_name": "Restoran Megdan",
        "role": "Restoran i svečana sala za proslave i svadbe Požarevac",
        "query": "restoran sala za proslave svadbe pozarevac megdan",
        "lighthouse_score": 40,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 196.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
