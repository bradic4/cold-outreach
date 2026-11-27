import sys, os, dns.resolver
sys.path.insert(0, 'src')
from outreach import mailer

with open('.mp/sent_emails_history.txt', 'r', encoding='utf-8') as f:
    history = set(line.strip().lower() for line in f if line.strip())

candidates = [
    # Čačak & Kruševac Poliklinike
    {"company": "Park Poliklinika", "url": "https://parkpoliklinika.rs", "email": "info@parkpoliklinika.rs", "city": "Čačak", "niche": "poliklinika"},
    {"company": "Poliklinika Žaklina Med", "url": "https://poliklinikazaklinamed.rs", "email": "poliklinikazaklinamed@gmail.com", "city": "Čačak", "niche": "poliklinika"},
    {"company": "Poliklinika Materna", "url": "https://materna.rs", "email": "ordinacija@materna.rs", "city": "Čačak", "niche": "poliklinika"},
    {"company": "Moja Poliklinika Kruševac", "url": "https://mojalabks.rs", "email": "office@mojalabks.rs", "city": "Kruševac", "niche": "poliklinika"},

    # Nameštaj po meri
    {"company": "Nameštaj po meri Novi Sad", "url": "https://namestajpomeri-novisad.rs", "email": "kontakt@namestajpomeri-novisad.rs", "city": "Novi Sad", "niche": "namestaj"},

    # Restorani i sale za svadbe
    {"company": "Restoran Romansa", "url": "https://romansa.rs", "email": "info@romansa.rs", "city": "Niš", "niche": "sala za svadbe"},
    {"company": "Restoran Porta Crveni Pevac", "url": "https://portacrvenipevac.rs", "email": "rezervacije@portacrvenipevac.rs", "city": "Niš", "niche": "restoran za proslave"},
    {"company": "Restoran Stambolijski", "url": "https://restoranstambolijski.rs", "email": "info@restoranstambolijski.rs", "city": "Niš", "niche": "restoran za proslave"},
    {"company": "Sophora Restoran", "url": "https://sophora.rs", "email": "info@sophora.rs", "city": "Subotica", "niche": "restoran za proslave"},
    {"company": "Gostiona Gurinović", "url": "https://visitsubotica.rs", "email": "gurinovic@mts.rs", "city": "Subotica", "niche": "restoran za proslave"},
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
        print(f"[-] Already in history: {c['company']}")
        continue
    if not check_mx(em):
        print(f"[-] MX failed for {em}")
        continue
    try:
        if mailer.verify_mailbox_smtp(em, 'ivanbradic.biz@gmail.com'):
            print(f"[+] SMTP OK: {c['company']} -> {em}")
            verified.append(c)
        else:
            print(f"[-] SMTP failed for {em}")
    except Exception as e:
        print(f"[-] Error for {em}: {e}")

print(f"\nTotal verified batch 214 leads: {len(verified)}")
import json
with open('scripts/batch214_verified.json', 'w', encoding='utf-8') as f:
    json.dump(verified, f, indent=2, ensure_ascii=False)
