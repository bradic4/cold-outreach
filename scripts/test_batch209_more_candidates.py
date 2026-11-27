import re
import urllib.request
import urllib.error
import ssl
import sys
import dns.resolver

sys.path.insert(0, 'src')
from outreach import mailer

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

with open('.mp/sent_emails_history.txt', 'r', encoding='utf-8') as f:
    history = set(line.strip().lower() for line in f if line.strip())

candidates = [
    # Poliklinike
    {"company": "Poliklinika Marić", "url": "https://poliklinikamaric.rs", "city": "Novi Sad", "niche": "poliklinika"},
    {"company": "Poliklinika Cardios", "url": "https://cardios.rs", "city": "Novi Sad", "niche": "poliklinika"},
    {"company": "Poliklinika Sana Medic", "url": "https://sanamedic.rs", "city": "Kragujevac", "niche": "poliklinika"},
    {"company": "Poliklinika Medic", "url": "https://poliklinikamedic-kg.com", "city": "Kragujevac", "niche": "poliklinika"},
    {"company": "Poliklinika Ginobsesis", "url": "https://ginobsesis.rs", "city": "Niš", "niche": "poliklinika"},
    {"company": "Poliklinika Alfa Medic", "url": "https://alfamedic.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Poliklinika Santa Maria", "url": "https://santamaria.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Poliklinika Biomedica", "url": "https://biomedica.rs", "city": "Beograd", "niche": "poliklinika", "test_emails": ["lab.bg@biomedica.rs", "info@biomedicazavod.rs"]},

    # Nameštaj i kuhinje
    {"company": "Art Wood Nameštaj", "url": "https://artwood.rs", "city": "Beograd", "niche": "namestaj"},
    {"company": "Nameštaj Kiki", "url": "https://namestajkiki.rs", "city": "Beograd", "niche": "namestaj"},
    {"company": "Sofa Style Nameštaj", "url": "https://sofa-style.rs", "city": "Beograd", "niche": "namestaj"},
    {"company": "Nameštaj Marković", "url": "https://namestaj-markovic.rs", "city": "Kragujevac", "niche": "namestaj"},
    {"company": "Kuhinje po meri Beograd", "url": "https://kuhinjepomeri.co.rs", "city": "Beograd", "niche": "kuhinje"},
    {"company": "Drvo Dekor Nameštaj", "url": "https://drvodekor.rs", "city": "Novi Sad", "niche": "namestaj"},

    # Restorani i sale
    {"company": "Restoran Kalemegdanska Terasa", "url": "https://kalemegdanskaterasa.com", "city": "Beograd", "niche": "restoran za proslave"},
    {"company": "Restoran Stari Fijaker", "url": "https://starifijaker.rs", "city": "Novi Sad", "niche": "restoran za proslave"},
    {"company": "Restoran Sokak", "url": "https://restoransokak.rs", "city": "Kragujevac", "niche": "restoran za proslave"},
    {"company": "Restoran Dunavska Terasa", "url": "https://dunavskaterasa.rs", "city": "Smederevo", "niche": "restoran za proslave"},
    {"company": "Svečana Sala Dionis", "url": "https://dionis.rs", "city": "Beograd", "niche": "sala za svadbe"},
]

EMAIL_REGEX = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'

verified = []

for c in candidates:
    url = c['url']
    dom = url.split('//')[-1].split('/')[0].replace('www.', '').lower()
    if dom in history:
        continue
    found_emails = set(c.get('test_emails', []))
    for path in ['', '/kontakt', '/kontakt/', '/contact', '/contact-us', '/o-nama']:
        try:
            req = urllib.request.Request(url.rstrip('/') + path, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=4, context=ctx) as r:
                html = r.read().decode('utf-8', errors='ignore')
                matches = re.findall(EMAIL_REGEX, html)
                for m in matches:
                    m_lower = m.lower().strip('.')
                    if any(m_lower.endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg', '.css', '.js']):
                        continue
                    if any(dummy in m_lower for dummy in ['sentry', 'wix', 'example', 'domain', 'format', 'wght', 'polyfill', 'lodash', 'schema', 'email.com', 'user@']):
                        continue
                    found_emails.add(m_lower)
        except Exception:
            pass
    print(f"{c['company']} ({url}) -> found {found_emails}")
    for em in found_emails:
        if em in history:
            continue
        try:
            em_domain = em.split('@')[1]
            if em_domain in history and em_domain not in ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com']:
                continue
            if not dns.resolver.resolve(em_domain, 'MX'):
                continue
            if mailer.verify_mailbox_smtp(em, 'ivanbradic.biz@gmail.com'):
                print(f"[+] SMTP OK: {c['company']} -> {em}")
                verified.append({'company': c['company'], 'url': url, 'email': em, 'city': c['city'], 'niche': c['niche']})
                break
        except Exception as e:
            pass

print(f"\nTotal verified: {len(verified)}")
for v in verified:
    print(v)
import json
with open('scripts/qualified_batch209_more.json', 'w', encoding='utf-8') as f:
    json.dump(verified, f, indent=2, ensure_ascii=False)
