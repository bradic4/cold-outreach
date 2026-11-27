import sys
import dns.resolver

sys.path.insert(0, 'src')
from outreach import mailer

with open('.mp/sent_emails_history.txt', 'r', encoding='utf-8') as f:
    history = set(line.strip().lower() for line in f if line.strip())

candidates = [
    {"company": "Restoran Sokače", "url": "https://sokace.rs", "city": "Novi Sad", "niche": "restoran za proslave", "emails": ['sokace.rezervacije@gmail.com']},
    {"company": "Restoran Lanterna", "url": "https://lanterna.rs", "city": "Novi Sad", "niche": "restoran za proslave", "emails": ['office@lanterna.rs']},
    {"company": "Restoran Dvor", "url": "https://restorandvor.rs", "city": "Bačka Palanka", "niche": "restoran za proslave", "emails": ['tanja@restorandvor.rs', 'vukadinovic.goran@gmail.com']},
    {"company": "Restoran Fontana", "url": "https://restoranfontana.com", "city": "Novi Sad", "niche": "restoran za proslave", "emails": ['info@hotelfontana.rs']},
    {"company": "Enterijer Janković", "url": "https://enterijer-jankovic.co.rs", "city": "Novi Sad", "niche": "namestaj", "emails": ['office@enterijer-jankovic.co.rs', 'sales@ej-group.com']},
    {"company": "Stil Les Nameštaj", "url": "https://stilles.rs", "city": "Novi Sad", "niche": "namestaj", "emails": ['office@stilles.rs', 'namestaj@stilles.rs']},
    {"company": "Poliklinika Vaša Kuća Zdravlja", "url": "https://vasakucazdravlja.rs", "city": "Novi Sad", "niche": "poliklinika", "emails": ['poliklinika@vasakucazdravlja.rs']},
]

def check_mx(email):
    domain = email.split('@')[1]
    try:
        answers = dns.resolver.resolve(domain, 'MX')
        return bool(answers)
    except Exception:
        return False

qualified = []

for c in candidates:
    print(f"\nChecking {c['company']}...")
    valid_email = None
    for em in c['emails']:
        if em in history:
            print(f"  Email {em} already in history.")
            continue
        if not check_mx(em):
            print(f"  Email {em} failed MX.")
            continue
        print(f"  Testing SMTP for {em}...")
        try:
            if mailer.verify_mailbox_smtp(em, 'ivanbradic.biz@gmail.com'):
                print(f"  [+] SMTP OK for {em}")
                valid_email = em
                break
            else:
                print(f"  [-] SMTP failed for {em}")
        except Exception as e:
            print(f"  [-] Exception for {em}: {e}")
            
    if valid_email:
        qualified.append({
            "company": c['company'],
            "url": c['url'],
            "email": valid_email,
            "city": c['city'],
            "niche": c['niche']
        })
        print(f"===> QUALIFIED: {c['company']} -> {valid_email}")

print(f"\nTotal newly qualified: {len(qualified)}")
for q in qualified:
    print(q)
