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

candidates = [
    # Preostala 2 iz prethodnog pula
    {
        "company": "Ćetković Dental Studio Novi Sad",
        "url": "https://cetkovicdentalstudio.rs",
        "email": "cetkovicdental@gmail.com",
        "role": "Specijalistička stomatološka ordinacija Novi Sad",
        "query": "stomatolog zubar novi sad cetkovic dental studio",
        "niche": "poliklinika"
    },
    {
        "company": "In Dental Novi Sad",
        "url": "https://indental.rs",
        "email": "indentalinfo@gmail.com",
        "role": "Savremena stomatološka ordinacija i protetika Novi Sad",
        "query": "stomatolog protetika novi sad in dental",
        "niche": "poliklinika"
    },

    # --- POLIKLINIKE / ORDINACIJE ---
    {
        "company": "Niš Dental Ordinacija",
        "url": "https://nisdental.rs",
        "email": "info@nisdental.rs",
        "role": "Stomatološka ordinacija Niš",
        "query": "stomatolog ordinacija nis dental",
        "niche": "poliklinika"
    },
    {
        "company": "Stomatološka poliklinika NaDent Niš",
        "url": "https://nadent.rs",
        "email": "info@nadent.rs",
        "role": "Stomatološka poliklinika i implantologija Niš",
        "query": "stomatoloska poliklinika nis nadent",
        "niche": "poliklinika"
    },
    {
        "company": "Pedijatrijska ordinacija Dr Vukoje Novi Sad",
        "url": "https://pedijatrijavukoje.rs",
        "email": "ordinacija.vukoje@gmail.com",
        "role": "Specijalistička pedijatrijska ordinacija Novi Sad",
        "query": "pedijatar ordinacija novi sad dr vukoje",
        "niche": "poliklinika"
    },
    {
        "company": "Academia Pediatrica Novi Sad",
        "url": "https://academiapediatrica.rs",
        "email": "ordinacija@academiapediatrica.rs",
        "role": "Pedijatrijska ordinacija Novi Sad",
        "query": "pedijatar ordinacija novi sad academia pediatrica",
        "niche": "poliklinika"
    },
    {
        "company": "Pedijatrijska ordinacija Dr Šarac Novi Sad",
        "url": "https://sarac.rs",
        "email": "pedijatar.drsarac@gmail.com",
        "role": "Specijalistička pedijatrijska ordinacija Novi Sad",
        "query": "pedijatar ordinacija novi sad dr sarac",
        "niche": "poliklinika"
    },
    {
        "company": "Aja Medika Niš",
        "url": "https://ajamedika.rs",
        "email": "ordinacija@ajamedika.rs",
        "role": "Pedijatrijska ordinacija Niš",
        "query": "pedijatar ordinacija nis aja medika",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Poligin Niš",
        "url": "https://poliklinikapoligin.rs",
        "email": "info@poliklinikapoligin.rs",
        "role": "Poliklinika za ginekologiju i pedijatriju Niš",
        "query": "poliklinika ginekologija pedijatrija nis poligin",
        "niche": "poliklinika"
    },
    {
        "company": "Ginekološka ordinacija etRA Niš",
        "url": "https://ginekologijaetra.rs",
        "email": "info@ginekologijaetra.rs",
        "role": "Specijalistička ginekološka ordinacija Niš",
        "query": "ginekolog ordinacija nis etra",
        "niche": "poliklinika"
    },
    {
        "company": "Pedijatrijska ordinacija Dr Dudica Niš",
        "url": "https://drdudica.rs",
        "email": "info@drdudica.rs",
        "role": "Specijalistička pedijatrijska ordinacija Niš",
        "query": "pedijatar ordinacija nis dr dudica",
        "niche": "poliklinika"
    },
    {
        "company": "Dom zdravlja Life Care Kragujevac",
        "url": "https://domzdravljalifecare.rs",
        "email": "office@domzdravljalifecare.rs",
        "role": "Poliklinika i dom zdravlja Kragujevac",
        "query": "poliklinika dom zdravlja kragujevac life care",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Brana Kovačević Novi Sad",
        "url": "https://poliklinika-branakovacevic.rs",
        "email": "office@poliklinika-branakovacevic.rs",
        "role": "Poliklinika za kardiologiju i internističke preglede Novi Sad",
        "query": "poliklinika kardiologija novi sad brana kovacevic",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Dijana Kovačević Novi Sad",
        "url": "https://ordinacija-dijanakovacevic.rs",
        "email": "dijanakovacevicsajt@gmail.com",
        "role": "Internistička ordinacija Novi Sad",
        "query": "internista ordinacija novi sad dijana kovacevic",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Kardio Medika Niš",
        "url": "https://kardiomedika.com",
        "email": "info@kardiomedika.com",
        "role": "Poliklinika za kardiologiju i hipertenziju Niš",
        "query": "poliklinika kardiologija nis kardio medika",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Dr Aleksandar Niš",
        "url": "https://poliklinikadraleksandar.rs",
        "email": "kontakt@poliklinikadraleksandar.rs",
        "role": "Poliklinika za kardiologiju i internu medicinu Niš",
        "query": "poliklinika kardiologija nis dr aleksandar",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Aviva Niš",
        "url": "https://poliklinikaaviva.rs",
        "email": "info@poliklinikaaviva.rs",
        "role": "Poliklinika za kardiologiju i ultrazvučnu dijagnostiku Niš",
        "query": "poliklinika kardiologija ultrazvuk nis aviva",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Medikotim Puls Niš",
        "url": "https://medikotimpuls.rs",
        "email": "info@medikotimpuls.rs",
        "role": "Specijalistička internistička ordinacija Niš",
        "query": "internista ordinacija nis medikotim puls",
        "niche": "poliklinika"
    },
    {
        "company": "Ordinacija Lumbago Beograd",
        "url": "https://lumbago.rs",
        "email": "office@lumbago.rs",
        "role": "Specijalistička ordinacija za fizikalnu medicinu i rehabilitaciju Beograd",
        "query": "fizikalna medicina rehabilitacija beograd lumbago",
        "niche": "poliklinika"
    },
    {
        "company": "BeoFizio Centar Novi Beograd",
        "url": "https://beofizio.rs",
        "email": "novibeograd@beofizio.rs",
        "role": "Centar za fizikalnu terapiju i ortopediju Novi Beograd",
        "query": "fizikalna terapija ortopedija novi beograd beofizio",
        "niche": "poliklinika"
    },
    {
        "company": "Fizio Point Beograd",
        "url": "https://fiziopoint.rs",
        "email": "kontakt@fiziopoint.rs",
        "role": "Ambulanta za rehabilitaciju i fizikalnu terapiju Beograd",
        "query": "fizikalna terapija rehabilitacija banovo brdo fizio point",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Orto MD Novi Sad",
        "url": "https://ortomd.rs",
        "email": "ortopedijamd@gmail.com",
        "role": "Poliklinika za ortopediju i fizikalnu terapiju Novi Sad",
        "query": "ortopedija fizikalna terapija novi sad orto md",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Vaša Ortopedija Novi Sad",
        "url": "https://ortoped.rs",
        "email": "vasaortopedskaklinika@gmail.com",
        "role": "Poliklinika za ortopediju i rehabilitaciju Novi Sad",
        "query": "ortopedija rehabilitacija novi sad vasa ortopedija",
        "niche": "poliklinika"
    },
    {
        "company": "Ambulanta Petričević Novi Sad",
        "url": "https://ambulantapetricevic.rs",
        "email": "ambulantapetricevic@gmail.com",
        "role": "Ambulanta za fizikalnu medicinu i rehabilitaciju Novi Sad",
        "query": "fizikalna medicina rehabilitacija novi sad petricevic",
        "niche": "poliklinika"
    },
    {
        "company": "MI Medical Poliklinika Novi Sad",
        "url": "https://mimedical.rs",
        "email": "ordinacijamimedical@gmail.com",
        "role": "Centar za ortopediju i fizikalnu medicinu Novi Sad",
        "query": "ortopedija fizikalna medicina novi sad mi medical",
        "niche": "poliklinika"
    },
    {
        "company": "Dental International Center Vračar",
        "url": "https://dentalinternationalcenter.com",
        "email": "office@dentalinternationalcenter.com",
        "role": "Stomatološka ordinacija Vračar Beograd",
        "query": "stomatolog vracar beograd dental international center",
        "niche": "poliklinika"
    },
    {
        "company": "Crown Dental Vračar",
        "url": "https://crowndental.rs",
        "email": "office@crowndental.rs",
        "role": "Stomatološka ordinacija Vračar Beograd",
        "query": "stomatolog vracar beograd crown dental",
        "niche": "poliklinika"
    },
    {
        "company": "Allure Dent Vračar",
        "url": "https://allure.rs",
        "email": "ordinacija@allure.rs",
        "role": "Stomatološka ordinacija Vračar Beograd",
        "query": "stomatolog vracar beograd allure dent",
        "niche": "poliklinika"
    },
    {
        "company": "M Dental Practice Novi Beograd",
        "url": "https://mdentalpractice.com",
        "email": "ordinacija@mdentalpractice.com",
        "role": "Stomatološka ordinacija Novi Beograd",
        "query": "stomatolog novi beograd m dental practice",
        "niche": "poliklinika"
    },

    # --- SALE ZA SVADBE / EVENT CENTRI ---
    {
        "company": "Restoran Romansa Niš",
        "url": "https://romansa.rs",
        "email": "info@romansa.rs",
        "role": "Restoran i svečana sala za svadbe i proslave Niš",
        "query": "restoran sala za svadbe proslave nis romansa",
        "niche": "sala za svadbe"
    },
    {
        "company": "Vilin Restoran Niš",
        "url": "https://restoranvilin.rs",
        "email": "info@restoranvilin.rs",
        "role": "Restoran i sala za proslave Niš",
        "query": "restoran sala za proslave nis vilin",
        "niche": "sala za svadbe"
    },
    {
        "company": "Blackberry Events Center Niš",
        "url": "https://blackberryevents.rs",
        "email": "info@blackberryevents.rs",
        "role": "Event centar i sala za svadbe Niš",
        "query": "event centar sala za svadbe nis blackberry",
        "niche": "sala za svadbe"
    },
    {
        "company": "Kompleks Apostolović Leskovac",
        "url": "https://kompleksapostolovic.rs",
        "email": "kompleksapostolovic@gmail.com",
        "role": "Restoran i svečana sala za proslave Leskovac",
        "query": "restoran sala za svadbe leskovac apostolovic",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restorani Groš Leskovac",
        "url": "https://restorangros.com",
        "email": "info@restorangros.com",
        "role": "Restoran i sala za proslave i svadbe Leskovac",
        "query": "restoran sala za svadbe leskovac gros",
        "niche": "sala za svadbe"
    },
    {
        "company": "K2 Restoran Zemun",
        "url": "https://k2-restoran.co.rs",
        "email": "info@k2-restoran.co.rs",
        "role": "Restoran i svečana sala za proslave Zemun",
        "query": "restoran sala za proslave zemun k2",
        "niche": "sala za svadbe"
    },
    {
        "company": "Svečane sale Nera Beograd",
        "url": "https://salazasvadbu.rs",
        "email": "nerabeograd@gmail.com",
        "role": "Svečane sale za svadbe i proslave Beograd",
        "query": "svecana sala za svadbe beograd nera",
        "niche": "sala za svadbe"
    },

    # --- NAMEŠTAJ I KUHINJE PO MERI ---
    {
        "company": "Marin Čačak",
        "url": "https://marincacak.rs",
        "email": "prodaja@marincacak.rs",
        "role": "Sečenje pločastih materijala i izrada nameštaja po meri Čačak",
        "query": "namestaj po meri plocasti materijali cacak marin",
        "niche": "namestaj"
    },
    {
        "company": "Tasić Enterijeri Užice",
        "url": "https://tasicenterijeri.rs",
        "email": "tasicenterijeri@gmail.com",
        "role": "Izrada kuhinja, plakara i nameštaja po meri Užice",
        "query": "kuhinje po meri namestaj uzice tasic enterijeri",
        "niche": "namestaj"
    },
    {
        "company": "Nameštaj Detlić Užice",
        "url": "https://namestajdetlic.rs",
        "email": "namestajdetlic@gmail.com",
        "role": "Dizajn i izrada nameštaja po meri Užice",
        "query": "namestaj po meri kuhinje uzice detlic",
        "niche": "namestaj"
    },
    {
        "company": "Nameštaj Vuković Valjevo",
        "url": "https://namestajvukovic.co.rs",
        "email": "namestajvuk@gmail.com",
        "role": "Proizvodnja nameštaja i kuhinja po meri Valjevo",
        "query": "namestaj po meri kuhinje valjevo vukovic",
        "niche": "namestaj"
    },
    {
        "company": "Euro Stil Valjevo",
        "url": "https://euro-stil.co.rs",
        "email": "eurostil.va@gmail.com",
        "role": "Izrada nameštaja po meri i uređenje enterijera Valjevo",
        "query": "namestaj po meri enterijer valjevo euro stil",
        "niche": "namestaj"
    },
    {
        "company": "Nameštaj Lamida Zrenjanin",
        "url": "https://namestajlamida.rs",
        "email": "info@namestajlamida.rs",
        "role": "Kuhinje, klizni plakari i opremanje enterijera Zrenjanin",
        "query": "kuhinje po meri plakari zrenjanin lamida",
        "niche": "namestaj"
    },
    {
        "company": "FAN Enterijer Zrenjanin",
        "url": "https://namestajzrenjanin.rs",
        "email": "fanenterijer@gmail.com",
        "role": "Proizvodnja nameštaja i kuhinja po meri Zrenjanin",
        "query": "namestaj po meri kuhinje zrenjanin fan enterijer",
        "niche": "namestaj"
    },
    {
        "company": "Igoda Kikinda",
        "url": "https://igoda.rs",
        "email": "igoda@sbb.rs",
        "role": "Izrada nameštaja po meri i sečenje pločastih materijala Kikinda",
        "query": "namestaj po meri plocasti materijali kikinda igoda",
        "niche": "namestaj"
    }
]

qualified = []
seen_emails = set()
seen_domains = set()

for c in candidates:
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
    qualified.append(c)
    print(f"VALID [{len(qualified)}]: {c['company']} -> {em}")

print(f"\nTOTAL QUALIFIED: {len(qualified)}")
with open("scripts/pool_dec01.json", "w", encoding="utf-8") as f:
    json.dump(qualified, f, ensure_ascii=False, indent=2)
