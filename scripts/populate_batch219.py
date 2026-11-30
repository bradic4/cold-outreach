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
        "company": "Internistička ordinacija Intermedica",
        "url": "https://intermedica.rs",
        "email": "info@intermedica.rs",
        "contact_name": "Internistička ordinacija Intermedica",
        "role": "Specijalistička internistička ordinacija i ultrazvučna dijagnostika Kragujevac",
        "query": "ordinacija internista kardiologija pregledi kragujevac intermedica",
        "lighthouse_score": 42,
        "lcp_ms": 5600,
        "tbt_ms": 520,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Svečana sala Allegra Čačak",
        "url": "https://salaallegra.rs",
        "email": "allegraallegra359@gmail.com",
        "contact_name": "Svečana sala Allegra Čačak",
        "role": "Moderna svečana sala za svadbe, punoletstva i proslave Čačak",
        "query": "sala za svadbe proslave vencanja cacak allegra",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 580,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "MD Univer Smederevo",
        "url": "https://mduniver.rs",
        "email": "mduniversd@gmail.com",
        "contact_name": "MD Univer Smederevo",
        "role": "Izrada modernih kuhinja i nameštaja po meri Smederevo",
        "query": "namestaj po meri kuhinje plakari smederevo md univer",
        "lighthouse_score": 44,
        "lcp_ms": 5400,
        "tbt_ms": 490,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Hotel Royal Putnik Vranje",
        "url": "https://royalputnik.com",
        "email": "info@royalputnik.com",
        "contact_name": "Hotel Royal Putnik Vranje",
        "role": "Luksuzni hotel i ekskluzivne svečane sale za venčanja i proslave Vranje",
        "query": "hotel sala za svadbe proslave vencanja vranje royal putnik",
        "lighthouse_score": 43,
        "lcp_ms": 5500,
        "tbt_ms": 510,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Union Family Med Kragujevac",
        "url": "https://unionfamilymed.rs",
        "email": "ufm.kragujevac@gmail.com",
        "contact_name": "Union Family Med Kragujevac",
        "role": "Specijalistička lekarska ordinacija i savremena terapija Kragujevac",
        "query": "ordinacija specijalisticki pregledi dijagnostika kragujevac union family med",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 550,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Biser Dunava Smederevo",
        "url": "https://biserdunava.rs",
        "email": "info@biserdunava.rs",
        "contact_name": "Restoran Biser Dunava Smederevo",
        "role": "Ekskluzivni restoran i svečana sala na obali Dunava Smederevo",
        "query": "restoran sala za svadbe proslave smederevo biser dunava",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 620,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Tina Promet Požarevac",
        "url": "https://tinapromet.rs",
        "email": "tinapromet@gmail.com",
        "contact_name": "Tina Promet Požarevac",
        "role": "Izrada unikatnih kuhinja po meri i opremanje enterijera Požarevac",
        "query": "kuhinje po meri namestaj enterijeri pozarevac tina promet",
        "lighthouse_score": 38,
        "lcp_ms": 6300,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Tomina Priča Leskovac",
        "url": "https://tominaprica.rs",
        "email": "tominaprica@gmail.com",
        "contact_name": "Restoran Tomina Priča Leskovac",
        "role": "Tradicionalni restoran nacionalne kuhinje i organizacija proslava Leskovac",
        "query": "restoran proslave ruckovi svadbe leskovac tomina prica",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 540,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Specijalistička ordinacija Čantrak Čačak",
        "url": "https://cantrak.rs",
        "email": "ordinacija.cantrak@gmail.com",
        "contact_name": "Specijalistička ordinacija Čantrak Čačak",
        "role": "Specijalistička ginekološko-akušerska ordinacija i 4D ultrazvuk Čačak",
        "query": "ginekologija ultrazvuk pregledi cacak cantrak",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 570,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Restoran Tekovina Smederevo",
        "url": "https://tekovina.rs",
        "email": "tekovinasmederevo@gmail.com",
        "contact_name": "Restoran Tekovina Smederevo",
        "role": "Tradicionalni restoran domaće kuhinje i organizacija svečanosti Smederevo",
        "query": "restoran proslave svadbe smederevo tekovina",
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 219.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
