import sys, os, dns.resolver
sys.path.insert(0, 'src')
from outreach import mailer

with open('.mp/sent_emails_history.txt', 'r', encoding='utf-8') as f:
    history = set(line.strip().lower() for line in f if line.strip())

candidates = [
    # Event halls / wedding venues / restaurants
    {"company": "Exclusive Event Center Kragujevac", "url": "https://exclusive-event.rs", "email": "info@exclusive-event.rs", "niche": "sala za svadbe", "city": "Kragujevac"},
    {"company": "Hotel i Restoran Ženeva LUX", "url": "https://zenevalux.com", "email": "office@zenevalux.com", "niche": "sala za svadbe", "city": "Kragujevac"},
    {"company": "Woodland Resort Kragujevac", "url": "https://woodland.rs", "email": "office@woodland.rs", "niche": "sala za svadbe", "city": "Kragujevac"},
    {"company": "Restoran Vidovdan Niš", "url": "https://restoranvidovdan.rs", "email": "vidovdannis@gmail.com", "niche": "restoran za proslave", "city": "Niš"},
    {"company": "Event Centar S Zemun", "url": "https://eventcentars.rs", "email": "kontakt@eventcentars.rs", "niche": "sala za svadbe", "city": "Beograd"},
    {"company": "Diamond Garden Event Centar", "url": "https://diamondgarden.rs", "email": "office@diamondgarden.rs", "niche": "sala za svadbe", "city": "Beograd"},
    {"company": "Perla Event Hall", "url": "https://perlahall.com", "email": "info@perlahall.com", "niche": "sala za svadbe", "city": "Beograd"},
    {"company": "Svadbeni Salon Javor", "url": "https://salezasvadbebeograd.com", "email": "svadbenisalonjavor@gmail.com", "niche": "sala za svadbe", "city": "Beograd"},
    {"company": "Restoran Radmilovac", "url": "https://radmilovac.com", "email": "info@radmilovac.com", "niche": "sala za svadbe", "city": "Beograd"},

    # Furniture / kitchens / interiors
    {"company": "Design PLUS Čačak", "url": "https://designplus.rs", "email": "office@designplus.rs", "niche": "namestaj", "city": "Čačak"},
    {"company": "Merano Interiors Čačak", "url": "https://merano.co.rs", "email": "office@merano.co.rs", "niche": "namestaj", "city": "Čačak"},
    {"company": "Tasić Enterijeri Užice", "url": "https://tasicenterijeri.rs", "email": "tasicenterijeri@gmail.com", "niche": "namestaj", "city": "Užice"},
    {"company": "Mikron Nameštaj Kragujevac", "url": "https://mikronnamestaj.rs", "email": "mikron.namestaj@gmail.com", "niche": "namestaj", "city": "Kragujevac"},
    {"company": "Sofix Nameštaj Niš", "url": "https://namestaj-po-meri-nis.rs", "email": "sofixnis@gmail.com", "niche": "namestaj", "city": "Niš"},
    {"company": "Alekstyle Nameštaj Niš", "url": "https://alekstyle.rs", "email": "office@alekstyle.rs", "niche": "namestaj", "city": "Niš"},
    {"company": "Kuhinje po meri Beograd", "url": "https://kuhinjepomeri.rs", "email": "info@kuhinjepomeri.rs", "niche": "namestaj", "city": "Beograd"},
    {"company": "Nameštaj Catra Home", "url": "https://catrahome.com", "email": "catraloft@gmail.com", "niche": "namestaj", "city": "Vranje"},

    # Clinics / Medical
    {"company": "Poliklinika Human Niš", "url": "https://poliklinikahuman.rs", "email": "info@poliklinikahuman.rs", "niche": "poliklinika", "city": "Niš"},
    {"company": "Poliklinika dr Brana Kovačević", "url": "https://poliklinika-branakovacevic.rs", "email": "office@poliklinika-branakovacevic.rs", "niche": "poliklinika", "city": "Novi Sad"},
    {"company": "Poliklinika Anđelić Novi Sad", "url": "https://drandjelic.rs", "email": "ordinacija@drandjelic.rs", "niche": "poliklinika", "city": "Novi Sad"},
    {"company": "Srećna Ordinacija Beograd", "url": "https://srecnaordinacija.rs", "email": "info@srecnaordinacija.rs", "niche": "poliklinika", "city": "Beograd"},
    {"company": "Stomatološka ordinacija KDent Beograd", "url": "https://kdent.rs", "email": "info@kdent.rs", "niche": "poliklinika", "city": "Beograd"},
    {"company": "Ginekološka ordinacija Raović Vračar", "url": "https://raovic.rs", "email": "ordinacijaraovic@gmail.com", "niche": "poliklinika", "city": "Beograd"},
    {"company": "Specijalistička ordinacija Beloševac", "url": "https://belosevac.co.rs", "email": "ordinacija@belosevac.co.rs", "niche": "poliklinika", "city": "Beograd"},
    {"company": "Ginekološka ordinacija D Medica Slavija", "url": "https://dmedica.rs", "email": "ordinacija@dmedica.rs", "niche": "poliklinika", "city": "Beograd"},
]

def check_mx(email):
    domain = email.split('@')[1]
    try:
        answers = dns.resolver.resolve(domain, 'MX')
        return bool(answers)
    except Exception:
        return False

verified = []

for c in candidates:
    em = c['email'].lower().strip()
    dom = c['url'].split('//')[-1].split('/')[0].replace('www.', '').lower()
    if em in history or dom in history:
        print(f"[-] In history: {c['company']} ({em})")
        continue
    if not check_mx(em):
        print(f"[-] MX failed: {c['company']} ({em})")
        continue
    try:
        ok = mailer.verify_mailbox_smtp(em, 'ivanbradic.biz@gmail.com')
        if ok:
            print(f"[+] SMTP OK: {c['company']} -> {em}")
            verified.append(c)
        else:
            print(f"[-] SMTP rejected: {c['company']} ({em})")
    except Exception as e:
        print(f"[-] Error: {c['company']} ({em}): {e}")

print(f"\nTotal verified candidates ready: {len(verified)}")
import json
with open('scripts/massive_pool_verified.json', 'w', encoding='utf-8') as f:
    json.dump(verified, f, indent=2, ensure_ascii=False)
