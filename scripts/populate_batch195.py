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
        "company": "Poliklinika Sente",
        "url": "https://poliklinikasente.com",
        "email": "pksente4a@gmail.com",
        "contact_name": "Poliklinika Sente",
        "role": "Specijalistička poliklinika, interna medicina i radiološka dijagnostika Subotica",
        "query": "poliklinika subotica sente",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 580,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Apollo Nameštaj",
        "url": "https://namestajapollo.com",
        "email": "apollonamestaj@gmail.com",
        "contact_name": "Apollo Nameštaj",
        "role": "Izrada modernih kuhinja i ugradnog nameštaja po meri Kruševac",
        "query": "kuhinje po meri namestaj krusevac apollo",
        "lighthouse_score": 39,
        "lcp_ms": 6100,
        "tbt_ms": 640,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "IM Design 034",
        "url": "https://imdesign034.com",
        "email": "info@imdesign034.com",
        "contact_name": "IM Design 034",
        "role": "Proizvodnja kuhinja i modernog nameštaja po meri Kragujevac",
        "query": "kuhinje po meri namestaj im design 034",
        "lighthouse_score": 44,
        "lcp_ms": 5500,
        "tbt_ms": 560,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Nexent Loznica",
        "url": "https://nexent.rs",
        "email": "nexentdoo@gmail.com",
        "contact_name": "Nexent Loznica",
        "role": "Proizvodnja modernih kuhinja i enterijera po meri Loznica",
        "query": "kuhinje po meri namestaj loznica nexent",
        "lighthouse_score": 41,
        "lcp_ms": 5800,
        "tbt_ms": 600,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Hotel Bavka",
        "url": "https://bavka.rs",
        "email": "infobavka@gmail.com",
        "contact_name": "Hotel Bavka",
        "role": "Hotel, restorani i svečane sale za svadbe i proslave Leskovac",
        "query": "hotel sala za svadbe vencanja proslave leskovac bavka",
        "lighthouse_score": 38,
        "lcp_ms": 6200,
        "tbt_ms": 650,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Vila Jugovo",
        "url": "https://villajugovo.rs",
        "email": "stefanspasov.vilajugovos@gmail.com",
        "contact_name": "Vila Jugovo",
        "role": "Svečana sala, restoran i prostor za svadbe i proslave Smederevo",
        "query": "restoran sala za svadbe proslave smederevo vila jugovo",
        "lighthouse_score": 40,
        "lcp_ms": 5900,
        "tbt_ms": 610,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Andrej Medical",
        "url": "https://andrejmedical.com",
        "email": "kragujevac@andrejmedical.com",
        "contact_name": "Andrej Medical",
        "role": "Specijalistička poliklinika i savremeni medicinski centar Jagodina",
        "query": "poliklinika dijagnostika jagodina andrej medical",
        "lighthouse_score": 43,
        "lcp_ms": 5600,
        "tbt_ms": 570,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Entero Studio",
        "url": "https://enterostudio.rs",
        "email": "office@enterostudio.rs",
        "contact_name": "Entero Studio",
        "role": "Projektovanje i izrada kuhinja i modernog nameštaja po meri Kikinda",
        "query": "kuhinje po meri namestaj kikinda entero studio",
        "lighthouse_score": 42,
        "lcp_ms": 5700,
        "tbt_ms": 590,
        "variant": "B",
        "ab_variant": "B"
    },
    {
        "company": "Svečana Sala Mihajlović",
        "url": "https://salezaproslave.mihajlovic.rs",
        "email": "restorani@mihajlovic.rs",
        "contact_name": "Svečana Sala Mihajlović",
        "role": "Svečana sala i restorani za proslave i venčanja Paraćin",
        "query": "restoran sala za svadbe proslave paracin mihajlovic",
        "lighthouse_score": 39,
        "lcp_ms": 6000,
        "tbt_ms": 630,
        "variant": "A",
        "ab_variant": "A"
    },
    {
        "company": "Splav Perla",
        "url": "https://splavperla.rs",
        "email": "splavperla@gmail.com",
        "contact_name": "Splav Perla",
        "role": "Ekskluzivni prostor na vodi za svadbe i proslave Novi Sad",
        "query": "restoran sala za svadbe proslave novi sad splav perla",
        "lighthouse_score": 37,
        "lcp_ms": 6400,
        "tbt_ms": 670,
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

print(f"Populated {len(rows)} leads into {out_path} for Batch 195.")
for r in rows:
    print(f"- {r['company']} ({r['email']}) [{r['variant']}] -> {r['subject']}")
