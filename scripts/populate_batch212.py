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
        "company": "Poliklinika Primea",
        "url": "https://primea.rs",
        "email": "info@primea.rs",
        "contact_name": "Poliklinika Primea",
        "role": "Savremena poliklinika i tim vrhunskih lekara specijalista Beograd",
        "query": "poliklinika specijalisticki pregledi dijagnostika beograd primea",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "WoodSteel Nameštaj",
        "url": "https://woodsteel.rs",
        "email": "office@woodsteel.rs",
        "contact_name": "WoodSteel Nameštaj",
        "role": "Unikatna izrada masivnog nameštaja po meri i dizajn enterijera Beograd",
        "query": "namestaj po meri drvo metal masiv beograd woodsteel",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 590,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "DIVA Event Hall",
        "url": "https://divaevent.rs",
        "email": "info@divaevent.rs",
        "contact_name": "DIVA Event Hall",
        "role": "Luksuzan event centar i ekskluzivna sala za venčanja i proslave Batajnica",
        "query": "event centar svecana sala svadbe proslave batajnica beograd diva",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 640,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Vračar",
        "url": "https://poliklinikavracar.rs",
        "email": "info@poliklinikavracar.rs",
        "contact_name": "Poliklinika Vračar",
        "role": "Specijalistička poliklinika, interna medicina i dijagnostika Vračar",
        "query": "poliklinika interna medicina ultrazvuk dijagnostika vracar beograd",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 510,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Drvolux Nameštaj",
        "url": "https://drvolux.rs",
        "email": "office@drvolux.rs",
        "contact_name": "Drvolux Nameštaj",
        "role": "Projektovanje i unikatna izrada modernih kuhinja i nameštaja po meri Beograd",
        "query": "namestaj kuhinje po meri ugradni plakari beograd drvolux",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Svečana Sala Tea",
        "url": "https://svecanasalatea.rs",
        "email": "info@svecanasalatea.rs",
        "contact_name": "Svečana Sala Tea",
        "role": "Elegantna svečana sala i organizacija svadbi i proslava Čukarica",
        "query": "svecana sala za svadbe proslave vencanja cukarica beograd tea",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 530,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "AB Medical Poliklinika",
        "url": "https://abmedical.rs",
        "email": "poliklinika@abmedical.rs",
        "contact_name": "AB Medical Poliklinika",
        "role": "Specijalistička poliklinika i savremeni lekarski pregledi Dorćol",
        "query": "poliklinika specijalisticki pregledi dijagnostika dorcol beograd ab medical",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Kuhinje Beograd",
        "url": "https://kuhinjebeograd.rs",
        "email": "kuhinjebg@gmail.com",
        "contact_name": "Kuhinje Beograd",
        "role": "Dizajn i kvalitetna izrada modernih kuhinja po meri Beograd",
        "query": "kuhinje po meri izrada montaza beograd kuhinje beograd",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Da Medika",
        "url": "https://damedika.rs",
        "email": "info@damedika.rs",
        "contact_name": "Poliklinika Da Medika",
        "role": "Specijalistička poliklinika i kompletna ultrazvučna dijagnostika Novi Beograd",
        "query": "poliklinika ultrazvuk pregledi dijagnostika novi beograd da medika",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Rustik Enterijer",
        "url": "https://rustik.rs",
        "email": "goranrustik@gmail.com",
        "contact_name": "Rustik Enterijer",
        "role": "Proizvodnja i unikatna izrada stilskog nameštaja i enterijera po meri Niš",
        "query": "namestaj po meri kuhinje enterijer nis rustik",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 212.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
