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
        "company": "Prestige Restoran",
        "url": "https://prestigerestoranleskovac.com",
        "email": "prestige84a@gmail.com",
        "contact_name": "Prestige Restoran",
        "role": "Restoran i moderna svečana sala za svadbe i proslave Leskovac",
        "query": "restoran za svadbe proslave leskovac prestige",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 640,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Medilek",
        "url": "https://medilek.rs",
        "email": "office@medilek.rs",
        "contact_name": "Poliklinika Medilek",
        "role": "Specijalistička poliklinika, interna medicina i dijagnostika Čačak",
        "query": "poliklinika cacak medilek interna medicina",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Penumbra Dijagnostika",
        "url": "https://penumbra.rs",
        "email": "penumbra.sabac@gmail.com",
        "contact_name": "Penumbra Dijagnostika",
        "role": "Radiološki dijagnostički centar, magnetna rezonanca i MSCT Šabac",
        "query": "radioloski dijagnosticki centar magnetna rezonanca sabac penumbra",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 600,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Zdravlje Plus",
        "url": "https://zdravljeplus.rs",
        "email": "info@zdravljeplus.rs",
        "contact_name": "Zdravlje Plus",
        "role": "Dom zdravlja i poliklinika sa laboratorijom i specijalistima Šabac",
        "query": "poliklinika dom zdravlja laboratorija sabac zdravlje plus",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 520,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "MediCare Lo",
        "url": "https://medicarelo.rs",
        "email": "medicarelo2024@gmail.com",
        "contact_name": "MediCare Lo",
        "role": "Privatna specijalistička ordinacija i ultrazvučna dijagnostika Loznica",
        "query": "specijalisticka ordinacija dijagnostika loznica medicare",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 660,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Svečana Sala Živojinović",
        "url": "https://zivojinovicvaljevo.com",
        "email": "konak@zivojinovicvaljevo.com",
        "contact_name": "Svečana Sala Živojinović",
        "role": "Konak, restoran i ekskluzivna svečana sala za venčanja Valjevo",
        "query": "svecana sala za svadbe konak valjevo zivojinovic",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 590,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Ilić Enterijer",
        "url": "https://ilicenterijer.rs",
        "email": "ilicmilosrs@gmail.com",
        "contact_name": "Ilić Enterijer",
        "role": "Projektovanje i unikatna izrada kuhinja i nameštaja po meri Valjevo",
        "query": "namestaj kuhinje po meri 3d projektovanje valjevo ilic",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 540,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Svečana Sala Bečkerek",
        "url": "https://svecanasalabeckerek.rs",
        "email": "slobodan.lojpur@gmail.com",
        "contact_name": "Svečana Sala Bečkerek",
        "role": "Svečana sala i elegantan prostor za svadbe i bankete Zrenjanin",
        "query": "svecana sala za svadbe zrenjanin beckerek",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
        "tbt_ms": 630,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "LUMIAmedica",
        "url": "https://lumiamedica.rs",
        "email": "ordinacija@lumiamedica.rs",
        "contact_name": "LUMIAmedica",
        "role": "Specijalistička internistička ordinacija i ultrazvuk Jagodina",
        "query": "internisticka ordinacija dijagnostika jagodina lumiamedica",
        "lighthouse_score": 45,
        "lcp_ms": 5400,
        "tbt_ms": 510,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Medikus Plus",
        "url": "https://medikus.rs",
        "email": "info@medikus.rs",
        "contact_name": "Poliklinika Medikus Plus",
        "role": "Specijalistička poliklinika, hirurgija i ultrazvučna dijagnostika Ćuprija",
        "query": "poliklinika hirurgija ultrazvuk cuprija medikus plus",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 200.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
