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
        "company": "Restoran Franš",
        "url": "https://frans.rs",
        "email": "pr@frans.rs",
        "contact_name": "Restoran Franš",
        "role": "Prestižni beogradski restoran i organizacija proslava i venčanja Autokomanda",
        "query": "restoran svecana sala proslave vencanja beograd autokomanda frans",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Opšta Bolnica Aurora",
        "url": "https://aurorabolnica.rs",
        "email": "info@aurorabolnica.rs",
        "contact_name": "Opšta Bolnica Aurora",
        "role": "Savremena privatna bolnica i vrhunski dijagnostički centar Beograd",
        "query": "bolnica poliklinika operacije dijagnostika pregledi beograd aurora",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 520,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Darex Home",
        "url": "https://darexhome.rs",
        "email": "prodaja@darexhome.rs",
        "contact_name": "Darex Home",
        "role": "Kompletna izrada kuhinja i nameštaja po meri i pločasti materijali Beograd",
        "query": "namestaj kuhinje po meri ugradni plakari beograd darex home",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 610,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Šaran Zemun",
        "url": "https://saran.co.rs",
        "email": "inforestoransaran@gmail.com",
        "contact_name": "Restoran Šaran Zemun",
        "role": "Čuveni riblji restoran na Dunavu i organizacija proslava i svečanosti Zemun",
        "query": "restoran proslave vencanja na dunavu zemun saran",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 530,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Poliklinika Cardiovita",
        "url": "https://cardiovita.rs",
        "email": "ordinacija.cardiovita@gmail.com",
        "contact_name": "Poliklinika Cardiovita",
        "role": "Specijalistička kardiološka poliklinika i ultrazvučna dijagnostika Beograd",
        "query": "poliklinika kardiologija ultrazvuk pregledi beograd cardiovita",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 580,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Urban Line Nameštaj",
        "url": "https://urbanline.rs",
        "email": "office@urbanline.rs",
        "contact_name": "Urban Line Nameštaj",
        "role": "Dizajn i kvalitetna proizvodnja modernog nameštaja i kuhinja Beograd",
        "query": "namestaj po meri dizajn enterijera kuhinje beograd urban line",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 640,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Madera",
        "url": "https://maderarestoran.com",
        "email": "maderabg@eunet.rs",
        "contact_name": "Restoran Madera",
        "role": "Istorijski beogradski restoran na Tašmajdanu i proslave svečanosti Beograd",
        "query": "restoran proslave poslovni ruckovi vencanja beograd tasmajdan madera",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Diva",
        "url": "https://divaclinic.com",
        "email": "kontakt@divaclinic.com",
        "contact_name": "Poliklinika Diva",
        "role": "Specijalistička poliklinika i savremena laserska dermatologija Beograd",
        "query": "poliklinika laserska dermatologija pregledi beograd diva clinic",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 570,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Zaplet",
        "url": "https://zaplet.rs",
        "email": "info@zaplet.rs",
        "contact_name": "Restoran Zaplet",
        "role": "Poznati restoran savremene gastronomije i organizacija događaja Vračar",
        "query": "restoran proslave gastronomija vencanja beograd vracar zaplet",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 540,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Kalemegdanska Terasa",
        "url": "https://kalemegdanskaterasa.com",
        "email": "beogradoffice@kalemegdanskaterasa.com",
        "contact_name": "Restoran Kalemegdanska Terasa",
        "role": "Ekskluzivan restoran sa pogledom na ušće i sala za venčanja Kalemegdan",
        "query": "restoran proslave svecana sala vencanja beograd kalemegdan terasa",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 209.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
