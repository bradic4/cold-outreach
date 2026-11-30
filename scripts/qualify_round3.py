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

# Load existing 36 from pool
existing_pool = []
if os.path.exists("scripts/pool_batches220_to_224.json"):
    existing_pool = json.load(open("scripts/pool_batches220_to_224.json", encoding="utf-8"))

seen_emails = {p["email"].strip().lower() for p in existing_pool}
seen_domains = {p["url"].split("//")[-1].split("/")[0].replace("www.", "").lower() for p in existing_pool}

candidates_round3 = [
    # --- STOMATOLOGIJA & POLIKLINIKE ---
    {
        "company": "Dental World Valjevo",
        "url": "https://dentalworld.rs",
        "email": "dentalworld.rs@gmail.com",
        "role": "Savremena stomatološka ordinacija i implantologija Valjevo",
        "query": "stomatolog implantologija valjevo dental world",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Divjak Valjevo",
        "url": "https://ordinacijadivjak.rs",
        "email": "info@ordinacijadivjak.rs",
        "role": "Specijalistička stomatološka ordinacija i protetika Valjevo",
        "query": "stomatolog protetika valjevo divjak",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Dr Rale Loznica",
        "url": "https://dr-rale.rs",
        "email": "ordinacija@dr-rale.rs",
        "role": "Savremena stomatološka ordinacija i estetska stomatologija Loznica",
        "query": "stomatolog zubar loznica dr rale",
        "niche": "poliklinika"
    },
    {
        "company": "Dental Duo Loznica",
        "url": "https://dentalduo.rs",
        "email": "dentalduolo@gmail.com",
        "role": "Specijalistička stomatološka praksa Loznica",
        "query": "stomatolog ordinacija loznica dental duo",
        "niche": "poliklinika"
    },
    {
        "company": "AS Dental Clinic Čačak",
        "url": "https://asdental.rs",
        "email": "as.dental.cacak@gmail.com",
        "role": "Stomatološka poliklinika i savremeni dentalni centar Čačak",
        "query": "stomatoloska poliklinika cacak as dental",
        "niche": "poliklinika"
    },
    {
        "company": "Maja Dental Care Čačak",
        "url": "https://maja.rs",
        "email": "office@maja.rs",
        "role": "Savremeni centar za stomatologiju i negu zuba Čačak",
        "query": "stomatolog zubar cacak maja dental care",
        "niche": "poliklinika"
    },
    {
        "company": "Stoma ordinacija Kragujevac",
        "url": "https://stomaordinacija.rs",
        "email": "info@stomaordinacija.rs",
        "role": "Dentalni i estetski centar Kragujevac",
        "query": "stomatolog estetika kragujevac stoma ordinacija",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Dr Rakić Kragujevac",
        "url": "https://drrakic.co.rs",
        "email": "ordinacijadrrakic@gmail.com",
        "role": "Privatna stomatološka ordinacija i implantologija Kragujevac",
        "query": "stomatolog zubar kragujevac dr rakic",
        "niche": "poliklinika"
    },

    # --- SALE ZA SVADBE & EVENT CENTRI ---
    {
        "company": "ExtAzzA Svečana Sala Inđija",
        "url": "https://extazza.rs",
        "email": "rezervacije@extazza.rs",
        "role": "Svečana sala i luksuzni restoran za venčanja i proslave Inđija",
        "query": "sala za svadbe proslave vencanja indjija extazza",
        "niche": "sala za svadbe"
    },
    {
        "company": "IN Club Svečana Sala Inđija",
        "url": "https://inclub.rs",
        "email": "rezervacijeinclub@gmail.com",
        "role": "Moderna svečana sala i event prostor Inđija",
        "query": "sala za svadbe proslave indjija in club",
        "niche": "sala za svadbe"
    },
    {
        "company": "Garnet Event Centar Ruma",
        "url": "https://garnetcentar.com",
        "email": "office@garnetcentar.com",
        "role": "Ekskluzivni event centar i svečana sala za proslave Ruma",
        "query": "event centar sala za svadbe proslave ruma garnet",
        "niche": "sala za svadbe"
    },
    {
        "company": "Vila Atina Stara Pazova",
        "url": "https://vilaatina.com",
        "email": "office@vilaatina.com",
        "role": "Kompleks svečanih sala za venčanja i svečanosti Stara Pazova",
        "query": "sala za svadbe proslave vencanja stara pazova vila atina",
        "niche": "sala za svadbe"
    },
    {
        "company": "Svečana sala Bečkerek Zrenjanin",
        "url": "https://svecanasalabeckerek.rs",
        "email": "slobodan.lojpur@gmail.com",
        "role": "Velika svečana dvorana za svadbe i svečanosti Zrenjanin",
        "query": "sala za svadbe proslave vencanja zrenjanin beckerek",
        "niche": "sala za svadbe"
    },
    {
        "company": "Svečana sala Madonna Subotica",
        "url": "https://madonna.rs",
        "email": "rezervacije@madonna.rs",
        "role": "Luksuzna svečana sala za svadbe i punoletstva Subotica",
        "query": "sala za svadbe proslave vencanja subotica madonna",
        "niche": "sala za svadbe"
    },
    {
        "company": "Majkin Salaš Palić",
        "url": "https://majkinsalas.co.rs",
        "email": "majkinsalas@gmail.com",
        "role": "Autentični salaš i restoran za venčanja i proslave Palić",
        "query": "salas restoran vencanja proslave palic majkin salas",
        "niche": "sala za svadbe"
    },

    # --- NAMEŠTAJ & ENTERIJER ---
    {
        "company": "IVER DOO Stara Pazova",
        "url": "https://iverbanovci.rs",
        "email": "iverbanovci@gmail.com",
        "role": "Projektovanje i izrada modernih kuhinja i enterijera Stara Pazova",
        "query": "kuhinje po meri namestaj stara pazova iver",
        "niche": "namestaj"
    },
    {
        "company": "Paše Enterijeri Ruma",
        "url": "https://pase.rs",
        "email": "office@pase.rs",
        "role": "Izrada visokokvalitetnog nameštaja po meri i kuhinja Ruma",
        "query": "namestaj po meri kuhinje ruma pase",
        "niche": "namestaj"
    },
    {
        "company": "Srem Dekor Sremska Mitrovica",
        "url": "https://sremdekor.rs",
        "email": "info@sremdekor.rs",
        "role": "Izrada modernih kuhinja, plakara i enterijera po meri Sremska Mitrovica",
        "query": "namestaj po meri kuhinje sremska mitrovica srem dekor",
        "niche": "namestaj"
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
