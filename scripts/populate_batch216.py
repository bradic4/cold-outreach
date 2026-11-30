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
        "company": "Med Medik Ordinacija Pančevo",
        "url": "https://medmedik.rs",
        "email": "dulladin@gmail.com",
        "contact_name": "Med Medik Ordinacija Pančevo",
        "role": "Privatna specijalistička ordinacija i ultrazvučna dijagnostika Pančevo",
        "query": "ordinacija pregledi dijagnostika pancevo med medik",
        "lighthouse_score": 41,
        "lcp_ms": 5700,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Kovač Beograd",
        "url": "https://restorankovac.com",
        "email": "info@kovacgroup.com",
        "contact_name": "Restoran Kovač Beograd",
        "role": "Tradicionalni restoran visoke gastronomije i organizacija svečanosti Beograd",
        "query": "restoran proslave vencanja poslovni ruckovi beograd kovac",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Ordinacija Oko i Zdravlje Zrenjanin",
        "url": "https://okoizdravlje.rs",
        "email": "ordinacija@okoizdravlje.rs",
        "contact_name": "Ordinacija Oko i Zdravlje Zrenjanin",
        "role": "Specijalistička oftalmološka ordinacija i kompletna dijagnostika Zrenjanin",
        "query": "oftalmologija pregledi ordinacija zrenjanin oko i zdravlje",
        "lighthouse_score": 43,
        "lcp_ms": 5500,
        "tbt_ms": 510,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Linea Milanović Beograd",
        "url": "https://lineamilanovic.com",
        "email": "studio@uniarchdesign.com",
        "contact_name": "Linea Milanović Beograd",
        "role": "Studio za projektovanje enterijera i luksuzni nameštaj po meri Beograd",
        "query": "namestaj enterijeri kuhinje po meri beograd linea milanovic",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 630,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Ginekološka Ordinacija Dr Mirković Valjevo",
        "url": "https://ginekoloskaordinacijapoliklinikadrmirkovic.rs",
        "email": "batan.mirkovic@gmail.com",
        "contact_name": "Ginekološka Ordinacija Dr Mirković Valjevo",
        "role": "Specijalistička ginekološka ordinacija i savremeni pregledi Valjevo",
        "query": "ginekologija pregledi ultrazvuk valjevo dr mirkovic",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 640,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Stolarska Radionica Hrast Kragujevac",
        "url": "https://hrastnamestaj.rs",
        "email": "hrastnamestaj@gmail.com",
        "contact_name": "Stolarska Radionica Hrast Kragujevac",
        "role": "Izrada unikatnog nameštaja od punog drveta i kuhinja po meri Kragujevac",
        "query": "namestaj po meri kuhinje stolarija kragujevac hrast",
        "lighthouse_score": 42,
        "lcp_ms": 5600,
        "tbt_ms": 530,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Ordinacija Medik B Šabac",
        "url": "https://medikb.rs",
        "email": "ordinacijamedicb@gmail.com",
        "contact_name": "Ordinacija Medik B Šabac",
        "role": "Privatna specijalistička lekarska ordinacija i dijagnostika Šabac",
        "query": "ordinacija lekarski pregledi ultrazvuk sabac medik b",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Royal Medik Šabac",
        "url": "https://royalmedik.rs",
        "email": "info@royalmedik.rs",
        "contact_name": "Poliklinika Royal Medik Šabac",
        "role": "Savremena poliklinika i tim vrhunskih lekara specijalista Šabac",
        "query": "poliklinika pregledi dijagnostika laboratorija sabac royal medik",
        "lighthouse_score": 44,
        "lcp_ms": 5400,
        "tbt_ms": 490,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Estetika Dent Poliklinika Novi Sad",
        "url": "https://estetikadent.rs",
        "email": "info@estetikadent.rs",
        "contact_name": "Estetika Dent Poliklinika Novi Sad",
        "role": "Specijalistička stomatološka poliklinika i savremena protetika Novi Sad",
        "query": "stomatologija poliklinika zubar implantologija novi sad estetika dent",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 570,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika M Sremska Mitrovica",
        "url": "https://poliklinikam.rs",
        "email": "poliklinikam.sm@gmail.com",
        "contact_name": "Poliklinika M Sremska Mitrovica",
        "role": "Privatna poliklinika i kompletni specijalistički pregledi Sremska Mitrovica",
        "query": "poliklinika pregledi dijagnostika sremska mitrovica poliklinika m",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
        "tbt_ms": 610,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 216.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
