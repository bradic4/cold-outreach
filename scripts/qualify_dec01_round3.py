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
if os.path.exists("scripts/pool_dec01.json"):
    existing_pool = json.load(open("scripts/pool_dec01.json", encoding="utf-8"))

seen_emails = {p["email"].strip().lower() for p in existing_pool}
seen_domains = {p["url"].split("//")[-1].split("/")[0].replace("www.", "").lower() for p in existing_pool}

candidates_round3 = [
    {
        "company": "Pedijatrijska ordinacija Dr&Dr Palilula",
        "url": "https://pedijatrijska-ordinacija.rs",
        "email": "pedijatrijskaordinacija@outlook.com",
        "role": "Pedijatrijska ordinacija Palilula Beograd",
        "query": "pedijatar ordinacija palilula beograd dr dr",
        "niche": "poliklinika"
    },
    {
        "company": "Lekarska ordinacija Safe Medic Stari Grad",
        "url": "https://lekarskaordinacija.rs",
        "email": "office@safemedical.rs",
        "role": "Privatna lekarska ordinacija Stari grad Beograd",
        "query": "lekarska ordinacija stari grad beograd safe medic",
        "niche": "poliklinika"
    },
    {
        "company": "Hirurška ordinacija Vene Medik Savski venac",
        "url": "https://venemedik.rs",
        "email": "info@venemedik.rs",
        "role": "Specijalistička hirurška ordinacija Savski venac Beograd",
        "query": "hirurska ordinacija savski venac beograd vene medik",
        "niche": "poliklinika"
    },
    {
        "company": "Mala Fabrika Nameštaja Čukarica",
        "url": "https://mfn.rs",
        "email": "malafbn@gmail.com",
        "role": "Izrada nameštaja, kuhinja i plakara po meri Čukarica",
        "query": "namestaj po meri kuhinje cukarica beograd mala fabrika",
        "niche": "namestaj"
    },
    {
        "company": "Adapt BG Enterijer Beograd",
        "url": "https://adaptbg.rs",
        "email": "tim@adapt.rs",
        "role": "Uređenje enterijera i izrada kuhinja po meri Beograd",
        "query": "kuhinje po meri enterijer beograd adapt bg",
        "niche": "namestaj"
    },
    {
        "company": "Restoran Palilula Beograd",
        "url": "https://restoranpalilula.rs",
        "email": "restoranpalilula@eunet.rs",
        "role": "Restoran i svečana sala za proslave Palilula Beograd",
        "query": "restoran sala za proslave palilula beograd",
        "niche": "sala za svadbe"
    },
    {
        "company": "Oftalmološka ordinacija Glaukos Niš",
        "url": "https://glaukos.rs",
        "email": "ordinacija@glaukos.rs",
        "role": "Specijalistička oftalmološka ordinacija Niš",
        "query": "oftalmolog ordinacija nis glaukos",
        "niche": "poliklinika"
    },
    {
        "company": "Očna klinika Veselinović Niš",
        "url": "https://klinikaveselinovic.rs",
        "email": "info@klinikaveselinovic.rs",
        "role": "Očna klinika i oftalmologija Niš",
        "query": "ocna klinika oftalmolog nis veselinovic",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Maja Niš",
        "url": "https://klinikamaja.rs",
        "email": "info@klinikamaja.rs",
        "role": "Poliklinika i oftalmologija Niš",
        "query": "poliklinika oftalmologija nis maja",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Dr Milena Vujanović Niš",
        "url": "https://drmilena-optotimnis.rs",
        "email": "info@drmilena-optotimnis.rs",
        "role": "Specijalistička oftalmološka ordinacija Niš",
        "query": "oftalmolog ordinacija nis dr milena",
        "niche": "poliklinika"
    },
    {
        "company": "Opto Lens Niš",
        "url": "https://optolens.rs",
        "email": "info@optolens.rs",
        "role": "Oftalmologija i optika Niš",
        "query": "oftalmolog optika nis opto lens",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Human Niš",
        "url": "https://poliklinikahuman.rs",
        "email": "humanmed@poliklinikahuman.rs",
        "role": "Privatna poliklinika i laboratorija Niš",
        "query": "poliklinika laboratorija nis human",
        "niche": "poliklinika"
    },
    {
        "company": "Očna kuća Vizus Kragujevac",
        "url": "https://vizuskg.rs",
        "email": "kgvizus@gmail.com",
        "role": "Oftalmološka ordinacija i optika Kragujevac",
        "query": "oftalmolog ocna kuca kragujevac vizus",
        "niche": "poliklinika"
    },
    {
        "company": "Perfect Vision Subotica",
        "url": "https://perfectvision.rs",
        "email": "oftalmologija@perfectvision.rs",
        "role": "Centar za lasersku hirurgiju oka Subotica",
        "query": "oftalmolog laserska hirurgija subotica perfect vision",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Badawi Subotica",
        "url": "https://badawi.rs",
        "email": "poliklinika@badawi.rs",
        "role": "Privatna poliklinika i specijalistički pregledi Subotica",
        "query": "poliklinika pregledi subotica badawi",
        "niche": "poliklinika"
    }
]

newly_qualified = []

for c in candidates_round3:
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

with open("scripts/pool_dec01.json", "w", encoding="utf-8") as f:
    json.dump(combined, f, ensure_ascii=False, indent=2)
