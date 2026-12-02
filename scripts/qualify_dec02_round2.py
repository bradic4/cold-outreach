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

existing_pool = []
if os.path.exists("scripts/pool_dec02.json"):
    existing_pool = json.load(open("scripts/pool_dec02.json", encoding="utf-8"))

seen_emails = {p["email"].strip().lower() for p in existing_pool}
seen_domains = {p["url"].split("//")[-1].split("/")[0].replace("www.", "").lower() for p in existing_pool}

candidates_round2 = [
    {
        "company": "Solar Medical Center Novi Beograd",
        "url": "https://solarmedical.rs",
        "email": "info@solarmedical.rs",
        "role": "Poliklinika Novi Beograd",
        "query": "poliklinika novi beograd solar medical",
        "niche": "poliklinika"
    },
    {
        "company": "Dorćol Dental Beograd",
        "url": "https://dorcoldental.com",
        "email": "dorcoldental@gmail.com",
        "role": "Stomatološka ordinacija Stari grad Beograd",
        "query": "stomatolog dorcol stari grad beograd",
        "niche": "poliklinika"
    },
    {
        "company": "Dental Centar BP Beograd",
        "url": "https://dentalcentarbp.rs",
        "email": "dentalcentarbp@gmail.com",
        "role": "Stomatološka ordinacija Stari grad Beograd",
        "query": "stomatolog stari grad beograd dental centar bp",
        "niche": "poliklinika"
    },
    {
        "company": "Nameštaj po meri Novi Sad Info",
        "url": "https://namestajpomeri-novisad.com",
        "email": "info@namestajpomeri-novisad.com",
        "role": "Projektovanje i izrada kuhinja i nameštaja po meri Novi Sad",
        "query": "namestaj po meri kuhinje novi sad",
        "niche": "namestaj"
    },
    {
        "company": "Restoran Zvezdara Teatar Beograd",
        "url": "https://restoranzvezdarateatar.com",
        "email": "restoranzvezadarateatar@gmail.com",
        "role": "Restoran za proslave i venčanja Beograd",
        "query": "restoran proslave vencanja vracar beograd zvezdara teatar",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Pečat Vračar",
        "url": "https://pecatrestoran.rs",
        "email": "restoranpecat@gmail.com",
        "role": "Restoran za proslave Vračar Beograd",
        "query": "restoran proslave vracar beograd pecat",
        "niche": "sala za svadbe"
    },
    {
        "company": "Amphora Event Centar Novi Beograd",
        "url": "https://restoranamphora.co.rs",
        "email": "restoranamphora@gmail.com",
        "role": "Event centar i sala za svadbe Novi Beograd",
        "query": "event centar sala za svadbe novi beograd amphora",
        "niche": "sala za svadbe"
    },
    {
        "company": "Svečana sala Avenija Novi Beograd",
        "url": "https://avenija.rs",
        "email": "info@avenija.rs",
        "role": "Svečana sala za svadbe i proslave Novi Beograd",
        "query": "sala za svadbe novi beograd avenija",
        "niche": "sala za svadbe"
    },
    {
        "company": "Neopediatrica Beograd",
        "url": "https://neopediatrica.rs",
        "email": "info@neopediatrica.rs",
        "role": "Pedijatrijska ordinacija Vračar Beograd",
        "query": "pedijatar ordinacija vracar beograd neopediatrica",
        "niche": "poliklinika"
    },
    {
        "company": "Dimedica Novi Beograd",
        "url": "https://dimedica.rs",
        "email": "info@dimedica.rs",
        "role": "Pedijatrijska ordinacija Novi Beograd",
        "query": "pedijatar novi beograd dimedica",
        "niche": "poliklinika"
    },
    {
        "company": "Mali Svet Zvezdara",
        "url": "https://poms.rs",
        "email": "ordinacija@poms.rs",
        "role": "Pedijatrijska ordinacija Zvezdara Beograd",
        "query": "pedijatar zvezdara beograd mali svet",
        "niche": "poliklinika"
    },
    {
        "company": "Pediatrium Beograd",
        "url": "https://pediatrium.rs",
        "email": "zakazivanje@pediatrium.rs",
        "role": "Pedijatrijska ordinacija Beograd",
        "query": "pedijatar ordinacija beograd pediatrium",
        "niche": "poliklinika"
    },
    {
        "company": "NeoKids Senjak Beograd",
        "url": "https://neokids.rs",
        "email": "neokids@neokids.rs",
        "role": "Pedijatrijska ordinacija Senjak Beograd",
        "query": "pedijatar senjak beograd neokids",
        "niche": "poliklinika"
    },
    {
        "company": "ORL Medic Vidikovac Beograd",
        "url": "https://orlmedic.rs",
        "email": "info@orlmedic.rs",
        "role": "Specijalistička ORL ordinacija Beograd",
        "query": "orl ordinacija vidikovac beograd orl medic",
        "niche": "poliklinika"
    },
    {
        "company": "ORL Centar Stari grad Beograd",
        "url": "https://orlcentar.rs",
        "email": "info@orlcentar.rs",
        "role": "Specijalistička ORL ordinacija Stari grad Beograd",
        "query": "orl ordinacija stari grad beograd orl centar",
        "niche": "poliklinika"
    },
    {
        "company": "Centar za sluh i ravnotežu Beograd",
        "url": "https://csr.rs",
        "email": "info@csr.rs",
        "role": "ORL ordinacija Stari grad Beograd",
        "query": "orl ordinacija stari grad beograd centar za sluh",
        "niche": "poliklinika"
    },
    {
        "company": "Eurosleep Beograd",
        "url": "https://eurosleep.co.rs",
        "email": "office@eurosleep.co.rs",
        "role": "Specijalistička ORL ordinacija Beograd",
        "query": "orl ordinacija beograd eurosleep",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Dr Mirjana Lukić Novi Sad",
        "url": "https://pedijatrija-lukic.rs",
        "email": "ordinacija.mirjanalukic@gmail.com",
        "role": "Specijalistička pedijatrijska ordinacija Novi Sad",
        "query": "pedijatar novi sad dr mirjana lukic",
        "niche": "poliklinika"
    }
]

newly_qualified = []

for c in candidates_round2:
    em = c["email"].strip().lower()
    url = c["url"].strip()
    dom = url.split("//")[-1].split("/")[0].replace("www.", "").lower()

    if em in sent_history or dom in sent_history:
        print(f"Skipping (already sent): {em} / {dom}")
        continue
    if em in seen_emails or dom in seen_domains:
        print(f"Skipping (duplicate in list): {em} / {dom}")
        continue

    mail_domain = em.split("@")[-1]
    try:
        answers = dns.resolver.resolve(mail_domain, "MX")
        if not answers:
            print(f"MX failed for {mail_domain}")
            continue
    except Exception as e:
        print(f"DNS MX error for {mail_domain}: {e}")
        continue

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

with open("scripts/pool_dec02.json", "w", encoding="utf-8") as f:
    json.dump(combined, f, ensure_ascii=False, indent=2)
