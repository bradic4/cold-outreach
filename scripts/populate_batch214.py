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
        "company": "Park Poliklinika",
        "url": "https://parkpoliklinika.rs",
        "email": "info@parkpoliklinika.rs",
        "contact_name": "Park Poliklinika",
        "role": "Savremena poliklinika i tim vrhunskih specijalista Čačak",
        "query": "poliklinika specijalisticki pregledi dijagnostika cacak park",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Stambolijski",
        "url": "https://restoranstambolijski.rs",
        "email": "info@restoranstambolijski.rs",
        "contact_name": "Restoran Stambolijski",
        "role": "Prestižni restoran visoke gastronomije i proslave svečanosti Niš",
        "query": "restoran gastronomija proslave vencanja poslovni ruckovi nis stambolijski",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 590,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Moja Poliklinika",
        "url": "https://mojapoliklinika.rs",
        "email": "info@mojapoliklinika.rs",
        "contact_name": "Moja Poliklinika",
        "role": "Specijalistička poliklinika i savremeni lekarski pregledi Batajnica",
        "query": "poliklinika pregledi dijagnostika laboratorija batajnica moja poliklinika",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 640,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "VIP Medical",
        "url": "https://vipmedical.rs",
        "email": "domzdravljavipvranje@gmail.com",
        "contact_name": "VIP Medical",
        "role": "Savremeni privatni dom zdravlja i kompletna dijagnostika Vranje",
        "query": "dom zdravlja poliklinika pregledi dijagnostika vranje vip medical",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 510,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Restoran Porta Crveni Pevac",
        "url": "https://portacrvenipevac.rs",
        "email": "rezervacije@portacrvenipevac.rs",
        "contact_name": "Restoran Porta Crveni Pevac",
        "role": "Tradicionalna kafana i restoran za proslave i svečanosti Niš",
        "query": "restoran kafana proslave rodjendani vencanja nis porta crveni pevac",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 620,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Spebo Specijalna Bolnica",
        "url": "https://spebo.co.rs",
        "email": "info@spebo.co.rs",
        "contact_name": "Spebo Specijalna Bolnica",
        "role": "Specijalna bolnica za lečenje steriliteta i ginekologiju Leskovac",
        "query": "specijalna bolnica ginekologija sterilitet vto leskovac spebo",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 530,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Gostiona Gurinović",
        "url": "https://visitsubotica.rs",
        "email": "gurinovic@mts.rs",
        "contact_name": "Gostiona Gurinović",
        "role": "Autentična vojvođanska gostiona i organizacija svečanosti Subotica",
        "query": "restoran gostiona svadbe proslave tradicija subotica gurinovic",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Materna",
        "url": "https://materna.rs",
        "email": "ordinacija@materna.rs",
        "contact_name": "Poliklinika Materna",
        "role": "Specijalistička ginekološka ordinacija i 4D ultrazvučna dijagnostika Čačak",
        "query": "ginekologija ultrazvuk dijagnostika ordinacija cacak materna",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Tim Medical",
        "url": "https://timmedical.rs",
        "email": "timmedical016info@gmail.com",
        "contact_name": "Tim Medical",
        "role": "Privatni dom zdravlja i savremena medicinska dijagnostika Leskovac",
        "query": "dom zdravlja pregledi laboratorija dijagnostika leskovac tim medical",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Geraco HBO Poliklinika",
        "url": "https://geracohbo.rs",
        "email": "poliklinikageraco@gmail.com",
        "contact_name": "Geraco HBO Poliklinika",
        "role": "Specijalistička poliklinika i hiperbarična oksigenacija Leskovac",
        "query": "poliklinika hiperbaricna komora pregledi leskovac geraco hbo",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 214.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
