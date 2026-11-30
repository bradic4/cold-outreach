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

# Load existing 21 from pool
existing_pool = []
if os.path.exists("scripts/pool_batches220_to_224.json"):
    existing_pool = json.load(open("scripts/pool_batches220_to_224.json", encoding="utf-8"))

seen_emails = {p["email"].strip().lower() for p in existing_pool}
seen_domains = {p["url"].split("//")[-1].split("/")[0].replace("www.", "").lower() for p in existing_pool}

candidates_round2 = [
    # --- NAMESTAJ & KUHINJE ---
    {
        "company": "Pametan Prostor Pančevo",
        "url": "https://pametanprostor.rs",
        "email": "kontakt@pametanprostor.rs",
        "role": "Izrada modernih kuhinja i plakara po meri Pančevo",
        "query": "kuhinje po meri plakari pancevo pametan prostor",
        "niche": "namestaj"
    },
    {
        "company": "BN Dizajn Pančevo",
        "url": "https://bndizajn.rs",
        "email": "office@bndizajn.rs",
        "role": "Pločasti materijali i izrada nameštaja po meri Pančevo",
        "query": "namestaj po meri kuhinje pancevo bn dizajn",
        "niche": "namestaj"
    },
    {
        "company": "Geppetto Nameštaj Pančevo",
        "url": "https://geppetto.rs",
        "email": "prodaja@geppetto.rs",
        "role": "Salon i proizvodnja kvalitetnog nameštaja po meri Pančevo",
        "query": "namestaj po meri kuhinje pancevo geppetto",
        "niche": "namestaj"
    },
    {
        "company": "Dekor Zona Home Pančevo",
        "url": "https://dekorzona.rs",
        "email": "office@dekorzona.rs",
        "role": "Izrada unikatnog nameštaja i kuhinja po meri Pančevo",
        "query": "namestaj po meri enterijer pancevo dekor zona",
        "niche": "namestaj"
    },
    {
        "company": "Vimeks Smederevo",
        "url": "https://vimeks.rs",
        "email": "info@vimeks.rs",
        "role": "Projektovanje i izrada pločastog nameštaja i kuhinja Smederevo",
        "query": "namestaj po meri kuhinje smederevo vimeks",
        "niche": "namestaj"
    },
    {
        "company": "Ivox Smederevo",
        "url": "https://ivox.rs",
        "email": "info@ivox.rs",
        "role": "Pločasti materijali i projektovanje nameštaja po meri Smederevo",
        "query": "namestaj po meri kuhinje smederevo ivox",
        "niche": "namestaj"
    },
    {
        "company": "Stolarija Čeko Smederevo",
        "url": "https://stolarijaceko.rs",
        "email": "cekostolarija@gmail.com",
        "role": "Izrada kuhinja, plakara i nameštaja po meri Smederevo",
        "query": "stolar kuhinje po meri plakari smederevo ceko",
        "niche": "namestaj"
    },
    {
        "company": "Enel Enterijer Požarevac",
        "url": "https://enel.rs",
        "email": "office@enel.rs",
        "role": "Opremanje enterijera i izrada nameštaja po meri Požarevac",
        "query": "namestaj po meri kuhinje enterijer pozarevac enel",
        "niche": "namestaj"
    },
    {
        "company": "Nameštaj po meri Niš",
        "url": "https://namestaj-po-meri.com",
        "email": "aleksa@namestaj-po-meri.com",
        "role": "Izrada modernih kuhinja i plakara po meri Niš",
        "query": "kuhinje po meri namestaj nis aleksa",
        "niche": "namestaj"
    },
    {
        "company": "Sofix Nameštaj Niš",
        "url": "https://namestaj-po-meri-nis.rs",
        "email": "sofixnis@gmail.com",
        "role": "Izrada kuhinja i pločastog nameštaja po meri Niš",
        "query": "kuhinje po meri plocasti namestaj nis sofix",
        "niche": "namestaj"
    },
    {
        "company": "Moj Stolar Niš",
        "url": "https://mojstolar.rs",
        "email": "office@mojstolar.rs",
        "role": "Proizvodnja i montaža kuhinja i nameštaja po meri Niš",
        "query": "kuhinje po meri stolar namestaj nis moj stolar",
        "niche": "namestaj"
    },

    # --- SALE ZA SVADBE & PROSLAVE ---
    {
        "company": "Konoba 32 Pančevo",
        "url": "https://konoba32.rs",
        "email": "mihajlo@konoba32.rs",
        "role": "Restoran i svečana sala za proslave i veselja Pančevo",
        "query": "restoran proslave svadbe pancevo konoba 32",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Sorriso Club Čačak",
        "url": "https://sorrisorestoran.rs",
        "email": "restoransorrisocacak1@gmail.com",
        "role": "Restoran i moderna sala za svečanosti i proslave Čačak",
        "query": "restoran sala za proslave vencanja cacak sorriso club",
        "niche": "sala za svadbe"
    },
    {
        "company": "Hotel Siesta Užice",
        "url": "https://hotelsiesta.rs",
        "email": "office@hotelsiesta.rs",
        "role": "Hotelski restoran i moderna banket sala za proslave Užice",
        "query": "hotel restoran sala za proslave vencanja uzice siesta",
        "niche": "sala za svadbe"
    },
    {
        "company": "Hotel Albo Bor",
        "url": "https://hotel-albo.rs",
        "email": "office@hotel-albo.rs",
        "role": "Svečana sala za venčanja i korporativne događaje Bor",
        "query": "hotel sala za svadbe proslave vencanja bor albo",
        "niche": "sala za svadbe"
    },
    {
        "company": "Event Centar Nora Bor",
        "url": "https://eventcentarnora.rs",
        "email": "noraeventcentar@gmail.com",
        "role": "Svečana dvorana za svadbe, krštenja i proslave Bor",
        "query": "event centar sala za svadbe proslave bor nora",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Dva Brata Zaječar",
        "url": "https://dvabrata.rs",
        "email": "restdvabrata@yahoo.com",
        "role": "Tradicionalni restoran i sala za proslave i veselja Zaječar",
        "query": "restoran proslave vencanja zajecar dva brata",
        "niche": "sala za svadbe"
    },
    {
        "company": "Hotel Inex Negotin",
        "url": "https://hotelinexnegotin.com",
        "email": "inexhotel@live.com",
        "role": "Hotelska svečana dvorana za svadbe i proslave Negotin",
        "query": "hotel sala za svadbe proslave vencanja negotin inex",
        "niche": "sala za svadbe"
    },

    # --- POLIKLINIKE & ORDINACIJE ---
    {
        "company": "Ordinacija Dr Paunković Zaječar",
        "url": "https://drpaunkovic.rs",
        "email": "poliklinika.paunkovic@gmail.com",
        "role": "Specijalistička ordinacija interne medicine i dijagnostike Zaječar",
        "query": "internista ordinacija dijagnostika zajecar dr paunkovic",
        "niche": "poliklinika"
    },
    {
        "company": "Ginekološka ordinacija Harmony Zaječar",
        "url": "https://harmony.co.rs",
        "email": "harmonyzajecar@gmail.com",
        "role": "Specijalistička ginekološko-akušerska ordinacija Zaječar",
        "query": "ginekolog ordinacija ultrazvuk zajecar harmony",
        "niche": "poliklinika"
    },
    {
        "company": "Kostić Medik Zaječar",
        "url": "https://kosticmedik.rs",
        "email": "spec.ordinacija.kostic@gmail.com",
        "role": "Specijalistička ordinacija fizikalne medicine i rehabilitacije Zaječar",
        "query": "fizikalna medicina rehabilitacija zajecar kostic medik",
        "niche": "poliklinika"
    },
    {
        "company": "Bormedic Dom Zdravlja Bor",
        "url": "https://bormedic.rs",
        "email": "office@bormedic.rs",
        "role": "Privatni dom zdravlja, laboratorija i specijalistički pregledi Bor",
        "query": "dom zdravlja poliklinika pregledi bor bormedic",
        "niche": "poliklinika"
    },
    {
        "company": "Specijalistička ordinacija Dr Cukanić Vršac",
        "url": "https://drcukanic.rs",
        "email": "info@drcukanic.rs",
        "role": "Specijalistička medicinska praksa i dijagnostika Vršac",
        "query": "ordinacija pregledi dijagnostika vrsac dr cukanic",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Baltis Sombor",
        "url": "https://baltispoliklinika.rs",
        "email": "office@baltispoliklinika.rs",
        "role": "Specijalistička poliklinika i savremeni medicinski pregledi Sombor",
        "query": "poliklinika dijagnostika sombor baltis",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Consilium MP Sombor",
        "url": "https://consilium.co.rs",
        "email": "consiliummp@gmail.com",
        "role": "Privatna poliklinika i ultrazvučna dijagnostika Sombor",
        "query": "poliklinika pregledi sombor consilium mp",
        "niche": "poliklinika"
    },
    {
        "company": "Opšta bolnica Vuković Sombor",
        "url": "https://bolnicavukovic.rs",
        "email": "info@bolnicavukovic.rs",
        "role": "Privatna opšta bolnica i hirurški centar Sombor",
        "query": "privatna bolnica hirurgija sombor vukovic",
        "niche": "poliklinika"
    },
    {
        "company": "MRI System Sombor",
        "url": "https://mrisystem.rs",
        "email": "sombor@mrisystem.rs",
        "role": "Specijalistička radiološka dijagnostika i magnetna rezonanca Sombor",
        "query": "magnetna rezonanca radiologija sombor mri system",
        "niche": "poliklinika"
    },
    {
        "company": "Oftalmologika Specijalistička Ordinacija Beograd",
        "url": "https://oftalmologika.rs",
        "email": "kontakt@oftalmologika.rs",
        "role": "Specijalistička oftalmološka ordinacija i kabinet za vid Beograd",
        "query": "oftalmolog pregled ociju beograd oftalmologika",
        "niche": "poliklinika"
    },
    {
        "company": "Specijalistička oftalmologija Dr Sandra Jovanović Novi Sad",
        "url": "https://drsandrajovanovic.rs",
        "email": "info@drsandrajovanovic.rs",
        "role": "Specijalistička oftalmološka ordinacija i lasersko lečenje Novi Sad",
        "query": "oftalmolog oci novi sad dr sandra jovanovic",
        "niche": "poliklinika"
    },
    {
        "company": "Klinika Bulevar Novi Sad",
        "url": "https://klinikabulevar.rs",
        "email": "info@klinikabulevar.rs",
        "role": "Specijalna bolnica i centar za lasersko skidanje dioptrije Novi Sad",
        "query": "klinika laser dioptrija novi sad bulevar",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Regena Novi Sad",
        "url": "https://regena.rs",
        "email": "office@regena.rs",
        "role": "Specijalistička poliklinika, oftamologija i regenerativna medicina Novi Sad",
        "query": "poliklinika oftalmologija novi sad regena",
        "niche": "poliklinika"
    },
    {
        "company": "Očni centar Bjelica Novi Sad",
        "url": "https://ocnicentarbjelica.rs",
        "email": "info@ocnicentarbjelica.rs",
        "role": "Savremeni oftamološki dijagnostički centar Novi Sad",
        "query": "oftalmolog pregled ociju novi sad bjelica",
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
