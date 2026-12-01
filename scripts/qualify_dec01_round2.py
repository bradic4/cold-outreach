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

candidates_round2 = [
    {
        "company": "Poliklinika InterMed Plus Zemun",
        "url": "https://intermedplus.rs",
        "email": "intermedpoliklinika@gmail.com",
        "role": "Poliklinika i specijalistički pregledi Zemun",
        "query": "poliklinika zemun intermed plus",
        "niche": "poliklinika"
    },
    {
        "company": "Radiološka ordinacija Zemun",
        "url": "https://ordinacija-s.com",
        "email": "radioloskaordinacijas@gmail.com",
        "role": "Specijalistička radiološka ordinacija Zemun",
        "query": "radiologija ultrazvuk zemun ordinacija",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Galadon Voždovac",
        "url": "https://galadon.rs",
        "email": "ordinacija@galadon.rs",
        "role": "Specijalistička ordinacija dentalne medicine Voždovac",
        "query": "stomatolog vozdovac beograd galadon",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Beograd Zvezdara",
        "url": "https://poliklinika-beograd.rs",
        "email": "info@poliklinika-beograd.rs",
        "role": "Privatna poliklinika Zvezdara Beograd",
        "query": "poliklinika zvezdara beograd",
        "niche": "poliklinika"
    },
    {
        "company": "Special Medic Zvezdara",
        "url": "https://specialmedic.rs",
        "email": "info@specialmedic.rs",
        "role": "Specijalistička lekarska ordinacija Zvezdara",
        "query": "ordinacija pregledi zvezdara special medic",
        "niche": "poliklinika"
    },
    {
        "company": "ORL Ordinacija Dr Dragutinović Zvezdara",
        "url": "https://orl-dragutinovic.rs",
        "email": "ordinacijadragutinovic@gmail.com",
        "role": "Specijalistička ORL ordinacija Zvezdara",
        "query": "orl ordinacija zvezdara beograd dragutinovic",
        "niche": "poliklinika"
    },
    {
        "company": "Royal Estetska Hirurgija Beograd",
        "url": "https://estetskahirurgija.rs",
        "email": "info@estetikahirurgija.rs",
        "role": "Klinika za estetsku i plastičnu hirurgiju Novi Beograd",
        "query": "estetska hirurgija novi beograd royal",
        "niche": "poliklinika"
    },
    {
        "company": "Diva Poliklinika Beograd",
        "url": "https://divaclinic.com",
        "email": "kontakt@divaclinic.com",
        "role": "Poliklinika za dermatologiju i estetsku medicinu Beograd",
        "query": "dermatologija estetska medicina beograd diva",
        "niche": "poliklinika"
    },
    {
        "company": "Estetika Rakić Vračar",
        "url": "https://dr-rakic.rs",
        "email": "rakicdrvesna@gmail.com",
        "role": "Ordinacija za plastičnu i estetsku hirurgiju Vračar",
        "query": "estetska hirurgija vracar beograd rakic",
        "niche": "poliklinika"
    },
    {
        "company": "Estetik Ramita Beograd",
        "url": "https://estetikramita.rs",
        "email": "info@estetikramita.com",
        "role": "Klinika za plastičnu i estetsku hirurgiju Beograd",
        "query": "plasticna hirurgija beograd estetik ramita",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Visage Novi Sad",
        "url": "https://visagedermatology.rs",
        "email": "ordinacija@visagedermatology.rs",
        "role": "Ordinacija za estetsku medicinu i dermatologiju Novi Sad",
        "query": "dermatologija estetska medicina novi sad visage",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Pekić Novi Sad",
        "url": "https://poliklinika.rs",
        "email": "novisad@poliklinika.rs",
        "role": "Poliklinika za estetsku hirurgiju i dermatologiju Novi Sad",
        "query": "poliklinika estetska hirurgija novi sad pekic",
        "niche": "poliklinika"
    },
    {
        "company": "Dr Miroslav Tomić Novi Sad",
        "url": "https://plasticnihirurg.rs",
        "email": "tomic@plasticnihirurg.rs",
        "role": "Specijalistička ordinacija za plastičnu hirurgiju Novi Sad",
        "query": "plasticni hirurg novi sad tomic",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Dr Nikolić Novi Sad",
        "url": "https://drnikolic.com",
        "email": "ordinacijanikolic@yahoo.com",
        "role": "Poliklinika za urologiju, endokrinologiju i neurologiju Novi Sad",
        "query": "poliklinika urologija endokrinologija novi sad dr nikolic",
        "niche": "poliklinika"
    },

    # --- KUHINJE I NAMEŠTAJ PO MERI ---
    {
        "company": "Kuhinje 011 Novi Beograd",
        "url": "https://kuhinje-po-meri.rs",
        "email": "kuhinje011@gmail.com",
        "role": "Izrada kuhinja i američkih plakara po meri Novi Beograd",
        "query": "kuhinje po meri plakari novi beograd 011",
        "niche": "namestaj"
    },
    {
        "company": "Home Line Plus Zemun",
        "url": "https://homelineplus.rs",
        "email": "crevarvesna@gmail.com",
        "role": "Izrada kuhinja po meri i američkih plakara Zemun",
        "query": "kuhinje po meri plakari zemun home line plus",
        "niche": "namestaj"
    },
    {
        "company": "Forma Plus Studio Voždovac",
        "url": "https://namestajpomeri-formaplus.com",
        "email": "formaplus.studio1@gmail.com",
        "role": "Kuhinje po meri, klizni plakari i enterijer Voždovac",
        "query": "kuhinje po meri plakari vozdovac forma plus",
        "niche": "namestaj"
    },
    {
        "company": "AndreaVD Nameštaj po meri Zemun",
        "url": "https://namestaj-po-meri-beograd.com",
        "email": "namestajandreavd@gmail.com",
        "role": "Izrada kuhinja, plakara i garderobera po meri Zemun",
        "query": "namestaj po meri kuhinje zemun andreavd",
        "niche": "namestaj"
    },
    {
        "company": "Kuhinje Beograd",
        "url": "https://kuhinjebeograd.rs",
        "email": "kuhinjebg@gmail.com",
        "role": "Dizajn i izrada kuhinja i nameštaja po meri Beograd",
        "query": "kuhinje po meri beograd dizajn",
        "niche": "namestaj"
    },

    # --- SALE ZA SVADBE / EVENT CENTRI ---
    {
        "company": "Ribarsko Ostrvo Event Centar Novi Sad",
        "url": "https://ribarskoostrvo.rs",
        "email": "prodaja@ribarskoostrvo.rs",
        "role": "Event centar i svečane sale za proslave Novi Sad",
        "query": "event centar sala za svadbe novi sad ribarsko ostrvo",
        "niche": "sala za svadbe"
    },
    {
        "company": "Eventland Novi Sad",
        "url": "https://eventland.org",
        "email": "office@eventland.org",
        "role": "Event centar za proslave i venčanja Novi Sad",
        "query": "event centar proslave novi sad eventland",
        "niche": "sala za svadbe"
    },
    {
        "company": "Svečana sala Kristal Veternik",
        "url": "https://kristalsvecanasala.rs",
        "email": "kristalveternik021@gmail.com",
        "role": "Svečana sala za svadbe i proslave Veternik Novi Sad",
        "query": "sala za svadbe veternik novi sad kristal",
        "niche": "sala za svadbe"
    },
    {
        "company": "Dvorana Petrovaradin",
        "url": "https://zakaziveselje.com",
        "email": "office@zakaziveselje.rs",
        "role": "Svečana dvorana za proslave i venčanja Petrovaradin",
        "query": "sala za svadbe petrovaradin novi sad",
        "niche": "sala za svadbe"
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

with open("scripts/pool_dec01.json", "w", encoding="utf-8") as f:
    json.dump(combined, f, ensure_ascii=False, indent=2)
