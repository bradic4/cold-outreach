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

candidates_round9 = [
    {
        "company": "SanjaDent Vidikovac Čukarica",
        "url": "https://sanjadent.rs",
        "email": "sanjadent011@gmail.com",
        "role": "Stomatološka ordinacija Čukarica Beograd",
        "query": "stomatolog cukarica beograd sanjadent",
        "niche": "poliklinika"
    },
    {
        "company": "Ema Dent Žarkovo Čukarica",
        "url": "https://emadent.rs",
        "email": "emadentbgd@gmail.com",
        "role": "Stomatološka ordinacija Čukarica Beograd",
        "query": "stomatolog cukarica beograd ema dent",
        "niche": "poliklinika"
    },
    {
        "company": "Eurodent Čukarica Beograd",
        "url": "https://eurodent-bg.rs",
        "email": "eurodent.ord@gmail.com",
        "role": "Stomatološka ordinacija Čukarica Beograd",
        "query": "stomatolog cukarica beograd eurodent",
        "niche": "poliklinika"
    },
    {
        "company": "3 Ag Dent Banovo brdo",
        "url": "https://3agdent.rs",
        "email": "3agdent@gmail.com",
        "role": "Stomatološka ordinacija Banovo brdo Beograd",
        "query": "stomatolog banovo brdo 3 ag dent",
        "niche": "poliklinika"
    },
    {
        "company": "Umiljenović Dental Rakovica",
        "url": "https://umiljenovicdental.rs",
        "email": "umiljenovic.dental@gmail.com",
        "role": "Stomatološka ordinacija Rakovica Beograd",
        "query": "stomatolog rakovica beograd umiljenovic",
        "niche": "poliklinika"
    },
    {
        "company": "NK Poliklinika Plus Novi Sad",
        "url": "https://nkpoliklinika.co.rs",
        "email": "nkpoliklinika@gmail.com",
        "role": "Poliklinika za kardiologiju i internu medicinu Novi Sad",
        "query": "poliklinika kardiologija novi sad nk",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Kardiologija Dr Tisa Novi Sad",
        "url": "https://kardiologija.in.rs",
        "email": "drtisakojadinovic@gmail.com",
        "role": "Kardiološka i endokrinološka ordinacija Novi Sad",
        "query": "kardiologija endokrinologija novi sad dr tisa",
        "niche": "poliklinika"
    },
    {
        "company": "MiNi-Kom nameštaj Kragujevac",
        "url": "https://mini-kom.co.rs",
        "email": "minikomnamestaj@gmail.com",
        "role": "Izrada kuhinja i nameštaja po meri Kragujevac",
        "query": "kuhinje po meri namestaj kragujevac mini-kom",
        "niche": "namestaj"
    },
    {
        "company": "Salon nameštaja Meblano Kragujevac",
        "url": "https://meblano.com",
        "email": "meblano@gmail.com",
        "role": "Kuhinje i opremanje enterijera Kragujevac",
        "query": "namestaj kuhinje kragujevac meblano",
        "niche": "namestaj"
    },
    {
        "company": "Nemit Nameštaj Niš",
        "url": "https://nemitnamestaj.rs",
        "email": "nemitnamestaj@gmail.com",
        "role": "Izrada nameštaja po meri Niš",
        "query": "namestaj po meri nis nemit",
        "niche": "namestaj"
    },
    {
        "company": "Mobex Nameštaj Niš",
        "url": "https://mobex.rs",
        "email": "dulicamobex@gmail.com",
        "role": "Proizvodnja kuhinja i nameštaja po meri Niš",
        "query": "kuhinje po meri namestaj nis mobex",
        "niche": "namestaj"
    },
    {
        "company": "Prava Priča Event Centar Voždovac",
        "url": "https://pravaprica011.rs",
        "email": "restoranpravaprica011@gmail.com",
        "role": "Restoran i svečana sala za proslave Voždovac Beograd",
        "query": "event centar sala za svadbe vozdovac beograd prava prica",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Žuta Greda Vračar",
        "url": "https://restorangreda.rs",
        "email": "restoranzutagreda@gmail.com",
        "role": "Restoran za proslave Vračar Beograd",
        "query": "restoran proslave vracar beograd zuta greda",
        "niche": "sala za svadbe"
    },
    {
        "company": "Etno krčma Didara Zemun",
        "url": "https://etnokrcmadidara.rs",
        "email": "didaraetno@gmail.com",
        "role": "Restoran za proslave Zemun Beograd",
        "query": "restoran proslave zemun beograd didara",
        "niche": "sala za svadbe"
    }
]

newly_qualified = []

for c in candidates_round9:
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
