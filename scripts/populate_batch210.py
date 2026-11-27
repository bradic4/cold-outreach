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
        "company": "Restoran Bella Vista",
        "url": "https://bellavista.rs",
        "email": "office@bellavista.rs",
        "contact_name": "Restoran Bella Vista",
        "role": "Prestižan restoran na obali reke i svečana sala za venčanja Beograd",
        "query": "restoran svecana sala svadbe vencanja proslave beograd bella vista",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Vukadinović",
        "url": "https://vukadinovic.rs",
        "email": "info@vladanvukadinovic.com",
        "contact_name": "Poliklinika Vukadinović",
        "role": "Specijalistička poliklinika i savremena maksilofacijalna dijagnostika Beograd",
        "query": "poliklinika specijalisticki pregledi dijagnostika beograd vukadinovic",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 590,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Horizon Interiors",
        "url": "http://horizon-interiors.rs",
        "email": "office@horizon-interiors.rs",
        "contact_name": "Horizon Interiors",
        "role": "Projektovanje i unikatna izrada vrhunskog enterijerskog nameštaja po meri Beograd",
        "query": "namestaj enterijer po meri ugradni plakari kuhinje beograd horizon",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Biomedica",
        "url": "https://biomedica.rs",
        "email": "biomedicanb@biomedicazavod.rs",
        "contact_name": "Poliklinika Biomedica",
        "role": "Zavod za laboratorijsku dijagnostiku i poliklinika Beograd",
        "query": "laboratorija dijagnostika pregledi analize beograd biomedica",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 520,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Home Solutions Emporio",
        "url": "https://homesolutions.rs",
        "email": "office@homesolutions.rs",
        "contact_name": "Home Solutions Emporio",
        "role": "Dizajn i unikatna izrada modernih kuhinja i nameštaja po meri Beograd",
        "query": "namestaj kuhinje po meri plakari opremanje enterijera beograd home solutions",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 640,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Studio Pilastro",
        "url": "http://www.pilastro.rs",
        "email": "office@pilastro.rs",
        "contact_name": "Studio Pilastro",
        "role": "Arhitektonski studio za projektovanje enterijera i luksuzni nameštaj po meri Beograd",
        "query": "arhitektura enterijer namestaj po meri luksuz beograd pilastro",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 530,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "MZ Studio",
        "url": "https://www.mzstudio.rs",
        "email": "office@mzstudio.rs",
        "contact_name": "MZ Studio",
        "role": "Projektovanje, 3D vizuelizacija i izrada nameštaja po meri za stanove i lokale Beograd",
        "query": "dizajn enterijera 3d render namestaj po meri beograd mz studio",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Extent Studio",
        "url": "https://extent.rs",
        "email": "studio@extent.rs",
        "contact_name": "Extent Studio",
        "role": "Studio za kompletan enterijer i proizvodnju autorskog nameštaja po meri Beograd",
        "query": "enterijer arhitektura izrada namestaja po meri beograd extent studio",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Arcezio Studio",
        "url": "https://arcezio.rs",
        "email": "office@arcezio.rs",
        "contact_name": "Arcezio Studio",
        "role": "Arhitektura enterijera, dizajn i opremanje prostora nameštajem po meri Beograd",
        "query": "arhitektura enterijera izrada namestaja po meri beograd arcezio",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Biarh Biro",
        "url": "https://biarh.rs",
        "email": "biljana@biarh.rs",
        "contact_name": "Biarh Biro",
        "role": "Projektantski biro za unutrašnju arhitekturu i opremanje enterijera Beograd",
        "query": "biro arhitektura enterijer opremanje namestaj beograd biarh",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 210.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
