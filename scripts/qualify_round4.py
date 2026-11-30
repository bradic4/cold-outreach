import os
import sys
import json
import dns.resolver

sys.path.insert(0, "src")
from outreach.mailer import verify_mailbox_smtp

history_file = os.path.join(".mp", "sent_emails_history.txt")
sent_history = set()
if os.path.exists(history_file):
    with open(history_file, "r", encoding="utf-8") as hf:
        sent_history = {line.strip().lower() for line in hf if line.strip()}

# Load existing 45 from pool
existing_pool = []
if os.path.exists("scripts/pool_batches220_to_224.json"):
    existing_pool = json.load(open("scripts/pool_batches220_to_224.json", encoding="utf-8"))

seen_emails = {p["email"].strip().lower() for p in existing_pool}
seen_domains = {p["url"].split("//")[-1].split("/")[0].replace("www.", "").lower() for p in existing_pool}

candidates_round4 = [
    {
        "company": "Sirmium Dent Sremska Mitrovica",
        "url": "https://sirmiumdent.com",
        "email": "info@sirmiumdent.com",
        "role": "Specijalistička stomatološka ordinacija i implantologija Sremska Mitrovica",
        "query": "stomatolog implantologija sremska mitrovica sirmium dent",
        "niche": "poliklinika"
    },
    {
        "company": "Medentina Digital Sremska Mitrovica",
        "url": "https://medentinadigital.rs",
        "email": "medentinaplus@gmail.com",
        "role": "Savremeni centar za digitalnu stomatologiju Sremska Mitrovica",
        "query": "stomatolog digitalna stomatologija sremska mitrovica medentina",
        "niche": "poliklinika"
    },
    {
        "company": "IVDENT Sremska Mitrovica",
        "url": "https://ivdent.rs",
        "email": "jovivanka@gmail.com",
        "role": "Stomatološka ordinacija i protetika Sremska Mitrovica",
        "query": "stomatolog protetika sremska mitrovica ivdent",
        "niche": "poliklinika"
    },
    {
        "company": "Dr Elor Sremska Mitrovica",
        "url": "https://drelor.rs",
        "email": "ordinacija.elor@gmail.com",
        "role": "Stomatološka praksa i estetska stomatologija Sremska Mitrovica",
        "query": "stomatolog zubar sremska mitrovica dr elor",
        "niche": "poliklinika"
    },
    {
        "company": "Ardent Centar Sombor",
        "url": "https://ardentcentar.rs",
        "email": "office@ardentcentar.rs",
        "role": "Stomatološki i implantološki centar Sombor",
        "query": "stomatolog implantologija sombor ardent centar",
        "niche": "poliklinika"
    },
    {
        "company": "Ridens Dental Plaza Sombor",
        "url": "https://ridens.rs",
        "email": "office@ridens.rs",
        "role": "Savremena dentalna klinika Sombor",
        "query": "stomatoloska klinika zubar sombor ridens",
        "niche": "poliklinika"
    },
    {
        "company": "Ortis Specijalistička Ordinacija Sombor",
        "url": "https://stomatologija-ortis.rs",
        "email": "ordinacija@ortis.co.rs",
        "role": "Specijalistička ortodontska i stomatološka ordinacija Sombor",
        "query": "ortodoncija stomatolog sombor ortis",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Jeličić Sombor",
        "url": "https://ordinacijajelicic.com",
        "email": "info@ordinacijajelicic.com",
        "role": "Privatna stomatološka ordinacija Sombor",
        "query": "stomatolog zubar sombor jelicic",
        "niche": "poliklinika"
    },
    {
        "company": "Hotel Oaza Svečane Sale Kikinda",
        "url": "https://hoteloazakikinda.com",
        "email": "h.oaza0230@gmail.com",
        "role": "Ekskluzivne svečane sale za venčanja i proslave Kikinda",
        "query": "sala za svadbe proslave vencanja kikinda hotel oaza",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Belavila Kikinda",
        "url": "https://belavila.rs",
        "email": "restoran@belavila.rs",
        "role": "Restoran i sala za svadbe, krštenja i porodične proslave Kikinda",
        "query": "restoran sala za svadbe proslave kikinda belavila",
        "niche": "sala za svadbe"
    },
    {
        "company": "Étage Prostor za Proslave Vršac",
        "url": "https://etagevrsac.rs",
        "email": "etagerestoranvrsac@gmail.com",
        "role": "Moderan prostor i restoran za svadbe i proslave Vršac",
        "query": "sala za svadbe proslave vencanja vrsac etage",
        "niche": "sala za svadbe"
    }
]

newly_qualified = []

for c in candidates_round4:
    em = c["email"].strip().lower()
    url = c["url"].strip()
    dom = url.split("//")[-1].split("/")[0].replace("www.", "").lower()

    if em in sent_history or dom in sent_history:
        print(f"Skipping (already sent): {em} / {dom}")
        continue
    if em in seen_emails or dom in seen_domains:
        print(f"Skipping (duplicate in list): {em} / {dom}")
        continue

    # Verify domain MX
    mail_domain = em.split("@")[-1]
    try:
        answers = dns.resolver.resolve(mail_domain, "MX")
        if not answers:
            print(f"MX failed for {mail_domain}")
            continue
    except Exception as e:
        print(f"DNS MX error for {mail_domain}: {e}")
        continue

    # Verify SMTP handshake
    try:
        smtp_ok = verify_mailbox_smtp(em, "ivanbradic.biz@gmail.com")
        if not smtp_ok:
            print(f"SMTP rejected: {em}")
            continue
    except Exception as e:
        print(f"SMTP check error {em}: {e}")
        continue

    seen_emails.add(em)
    seen_domains.add(dom)
    newly_qualified.append(c)
    print(f"VALID [{len(newly_qualified)}]: {c['company']} -> {em}")

combined = existing_pool + newly_qualified
print(f"\nPREVIOUS: {len(existing_pool)} + NEW: {len(newly_qualified)} = TOTAL COMBINED: {len(combined)}")

with open("scripts/pool_batches220_to_224.json", "w", encoding="utf-8") as f:
    json.dump(combined, f, ensure_ascii=False, indent=2)
