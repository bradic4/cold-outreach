import sys, os, dns.resolver
sys.path.insert(0, 'src')
from outreach import mailer

with open('.mp/sent_emails_history.txt', 'r', encoding='utf-8') as f:
    history = set(line.strip().lower() for line in f if line.strip())

candidates = [
    # Poliklinike
    {"company": "Poliklinika Primea", "url": "https://primea.rs", "email": "info@primea.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Poliklinika Vračar", "url": "https://poliklinikavracar.rs", "email": "info@poliklinikavracar.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "AB Medical Poliklinika", "url": "https://abmedical.rs", "email": "poliklinika@abmedical.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Poliklinika Jović", "url": "https://poliklinikajovic.rs", "email": "info@poliklinikajovic.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Poliklinika Da Medika", "url": "https://damedika.rs", "email": "info@damedika.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Poliklinika Dr Raketić", "url": "https://dr-raketic.rs", "email": "poliklinika@dr-raketic.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Imedic Poliklinika", "url": "https://imedic.rs", "email": "imedic.rs@gmail.com", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Moja Poliklinika", "url": "https://mojapoliklinika.rs", "email": "info@mojapoliklinika.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Poliklinika Medica Stepanović", "url": "https://medicastepanovic.rs", "email": "medica.stepanovic@gmail.com", "city": "Trstenik", "niche": "poliklinika"},
    {"company": "Poliklinika Beograd", "url": "https://poliklinika-beograd.rs", "email": "info@poliklinika-beograd.rs", "city": "Beograd", "niche": "poliklinika"},

    # Event centri i sale
    {"company": "Event Centar S", "url": "https://eventcentars.rs", "email": "kontakt@eventcentars.rs", "city": "Zemun", "niche": "sala za svadbe"},
    {"company": "DIVA Event Hall", "url": "https://divaevent.rs", "email": "info@divaevent.rs", "city": "Batajnica", "niche": "sala za svadbe"},
    {"company": "Svečana Sala Tea", "url": "https://svecanasalatea.rs", "email": "info@svecanasalatea.rs", "city": "Beograd", "niche": "sala za svadbe"},
    {"company": "Svečana Sala Park", "url": "https://svecanasalapark.rs", "email": "parksvecanasala@gmail.com", "city": "Zrenjanin", "niche": "sala za svadbe"},

    # Nameštaj i kuhinje
    {"company": "WoodSteel Nameštaj", "url": "https://woodsteel.rs", "email": "office@woodsteel.rs", "city": "Beograd", "niche": "namestaj"},
    {"company": "Drvolux Nameštaj", "url": "https://drvolux.rs", "email": "office@drvolux.rs", "city": "Beograd", "niche": "namestaj"},
    {"company": "SjajLux Nameštaj", "url": "https://sjajlux.rs", "email": "kontakt@sjajlux.rs", "city": "Novi Sad", "niche": "namestaj"},
    {"company": "Rustik Enterijer", "url": "https://rustik.rs", "email": "goranrustik@gmail.com", "city": "Niš", "niche": "namestaj"},
    {"company": "Kuhinje Beograd", "url": "https://kuhinjebeograd.rs", "email": "kuhinjebg@gmail.com", "city": "Beograd", "niche": "kuhinje"},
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

print(f"\nTotal verified golden leads: {len(verified)}")
import json
with open('scripts/golden_verified.json', 'w', encoding='utf-8') as f:
    json.dump(verified, f, indent=2, ensure_ascii=False)
