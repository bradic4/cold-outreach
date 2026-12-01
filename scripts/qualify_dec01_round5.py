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

candidates_round5 = [
    # Stomatologija Zrenjanin, Kraljevo, Krusevac, Jagodina
    {
        "company": "Stomatološka ordinacija Dr Popović Zrenjanin",
        "url": "https://drpopovic.rs",
        "email": "ordinacija@drpopovic.rs",
        "role": "Specijalistička stomatološka ordinacija Zrenjanin",
        "query": "stomatolog ordinacija zrenjanin dr popovic",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Dr Subu Zrenjanin",
        "url": "https://drsubu.rs",
        "email": "ordinacija@drsubu.rs",
        "role": "Stomatološka ordinacija Zrenjanin",
        "query": "stomatolog ordinacija zrenjanin dr subu",
        "niche": "poliklinika"
    },
    {
        "company": "S Dental Clinic Drndarski Zrenjanin",
        "url": "https://sdentalclinic.rs",
        "email": "drndarski.dr@gmail.com",
        "role": "Stomatološka klinika Zrenjanin",
        "query": "stomatolog zrenjanin drndarski",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Radosavljević Kraljevo",
        "url": "https://zubarkraljevo.com",
        "email": "stom.ordinacijaradosavljevic@gmail.com",
        "role": "Specijalistička stomatološka ordinacija Kraljevo",
        "query": "stomatolog zubar kraljevo radosavljevic",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka ordinacija Dr Lopičić Kraljevo",
        "url": "https://stomatologijalopicic.com",
        "email": "info@stomatologijalopicic.com",
        "role": "Stomatološka ordinacija Kraljevo",
        "query": "stomatolog kraljevo dr lopicic",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatologija Milosavljević Kraljevo",
        "url": "https://stomatologijamilosavljevic.com",
        "email": "info@stomatologijamilosavljevic.com",
        "role": "Stomatološka ordinacija Kraljevo",
        "query": "stomatolog kraljevo milosavljevic",
        "niche": "poliklinika"
    },
    {
        "company": "Erdoglija Dental Kraljevo",
        "url": "https://erdoglijadental.com",
        "email": "erdoglijadental@gmail.com",
        "role": "Stomatološka ordinacija Kraljevo",
        "query": "stomatolog kraljevo erdoglija dental",
        "niche": "poliklinika"
    },
    {
        "company": "BATIKO Stomatološka ordinacija Kruševac",
        "url": "https://ordinacijabatiko.com",
        "email": "ordinacijabatiko@gmail.com",
        "role": "Stomatološka ordinacija Kruševac",
        "query": "stomatolog ordinacija krusevac batiko",
        "niche": "poliklinika"
    },
    {
        "company": "Radix Duo Kruševac",
        "url": "https://stomatoloska-ordinacija.rs",
        "email": "info@stomatoloska-ordinacija.rs",
        "role": "Stomatološka ordinacija Kruševac",
        "query": "stomatolog ordinacija krusevac radix duo",
        "niche": "poliklinika"
    },
    {
        "company": "Euro Dent Kruševac",
        "url": "https://eurodent.rs",
        "email": "office@eurodent.rs",
        "role": "Stomatološka ordinacija Kruševac",
        "query": "stomatolog ordinacija krusevac euro dent",
        "niche": "poliklinika"
    },
    {
        "company": "Dento Exclusive Kruševac",
        "url": "https://dentoexclusive.com",
        "email": "dentoexclusive@gmail.com",
        "role": "Stomatološka ordinacija Kruševac",
        "query": "stomatolog krusevac dento exclusive",
        "niche": "poliklinika"
    },
    {
        "company": "Extra Dent Jagodina",
        "url": "https://stomatoloskaordinacijajagodina.com",
        "email": "extradent035@gmail.com",
        "role": "Stomatološka ordinacija Jagodina",
        "query": "stomatolog ordinacija jagodina extra dent",
        "niche": "poliklinika"
    },
    {
        "company": "Viktorija Dental & Aesthetic Jagodina",
        "url": "https://viktorijadental.rs",
        "email": "drviktorija.dental@gmail.com",
        "role": "Stomatologija i estetika Jagodina",
        "query": "stomatolog estetika jagodina viktorija dental",
        "niche": "poliklinika"
    },
    # Dermatologija
    {
        "company": "Lugonja Cosmetics Novi Sad",
        "url": "https://lugonja.co.rs",
        "email": "info@lugonja.co.rs",
        "role": "Specijalistička dermatovenerološka ordinacija Novi Sad",
        "query": "dermatolog ordinacija novi sad lugonja",
        "niche": "poliklinika"
    },
    {
        "company": "Kutanova Plus Kragujevac",
        "url": "https://kutanovaderma.co.rs",
        "email": "info@kutanovaderma.co.rs",
        "role": "Centar za negu kože i dermatologiju Kragujevac",
        "query": "dermatolog ordinacija kragujevac kutanova",
        "niche": "poliklinika"
    },
    {
        "company": "Dermatološka ordinacija Margo medica Kragujevac",
        "url": "https://margomedica.rs",
        "email": "margo.medica@gmail.com",
        "role": "Dermatološka ordinacija Kragujevac",
        "query": "dermatolog ordinacija kragujevac margo medica",
        "niche": "poliklinika"
    },
    # Nameštaj
    {
        "company": "NS Stolarija Novi Sad",
        "url": "https://nsstolarija.com",
        "email": "nsstolarija021@gmail.com",
        "role": "Izrada nameštaja po meri i stolarija Novi Sad",
        "query": "namestaj po meri stolarija novi sad",
        "niche": "namestaj"
    },
    {
        "company": "Sodamo Kragujevac",
        "url": "https://sodamo.com",
        "email": "sodamo.kg@gmail.com",
        "role": "Izrada nameštaja i kuhinja po meri Kragujevac",
        "query": "namestaj po meri kuhinje kragujevac sodamo",
        "niche": "namestaj"
    },
    {
        "company": "Oblik Nameštaj Kragujevac",
        "url": "https://obliknamestaj.rs",
        "email": "obliknamestaj@gmail.com",
        "role": "Izrada nameštaja po meri Kragujevac",
        "query": "namestaj po meri kragujevac oblik",
        "niche": "namestaj"
    },
    {
        "company": "Nameštaj Carević Kragujevac",
        "url": "https://namestajcarevic.rs",
        "email": "carevicnamestaj@gmail.com",
        "role": "Izrada nameštaja i kuhinja po meri Kragujevac",
        "query": "namestaj po meri kragujevac carevic",
        "niche": "namestaj"
    },
    # Sale za svadbe
    {
        "company": "Restoran Carigradski Drum Smederevo",
        "url": "https://carigradski-drum.rs",
        "email": "kontakt@carigradski-drum.rs",
        "role": "Restoran i svečana sala za svadbe Smederevo",
        "query": "restoran sala za svadbe smederevo carigradski drum",
        "niche": "sala za svadbe"
    },
    {
        "company": "Vila Jugovo S Smederevo",
        "url": "https://villajugovo.rs",
        "email": "stefanspasov.vilajugovos@gmail.com",
        "role": "Svečana sala na obali Dunava Smederevo",
        "query": "sala za svadbe smederevo vila jugovo",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Rivera Šabac",
        "url": "https://rivera.rs",
        "email": "info@rivera.rs",
        "role": "Restoran i prostor za proslave Šabac",
        "query": "restoran proslave sabac rivera",
        "niche": "sala za svadbe"
    },
    {
        "company": "Svečana sala i Vila Dukat Valjevo",
        "url": "https://dukat-valjevo.com",
        "email": "Dukat.Va@gmail.com",
        "role": "Svečana sala za svadbe i proslave Valjevo",
        "query": "sala za svadbe valjevo vila dukat",
        "niche": "sala za svadbe"
    },
    {
        "company": "Konak Požarevac",
        "url": "https://konakpozarevac.rs",
        "email": "office@konakpozarevac.rs",
        "role": "Svečana sala za svadbe i proslave Požarevac",
        "query": "sala za svadbe proslave pozarevac konak",
        "niche": "sala za svadbe"
    }
]

newly_qualified = []

for c in candidates_round5:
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
