import re
import urllib.request
import urllib.error
import urllib.parse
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

def get_root_domain(url_or_email):
    text = url_or_email.lower().strip()
    if '@' in text:
        text = text.split('@')[-1]
    elif '://' in text:
        text = urllib.parse.urlparse(text).netloc
    text = text.split(':')[0]
    parts = text.split('.')
    if len(parts) > 2 and parts[-2] in ['co', 'org', 'edu', 'ac', 'gov', 'in']:
        return '.'.join(parts[-3:])
    return '.'.join(parts[-2:]) if len(parts) >= 2 else text

history_domains = {get_root_domain(x) for x in history}

candidates = [
    # Already found from quick test:
    {"company": "Restoran Šaran Zemun", "url": "https://saran.co.rs", "city": "Zemun", "niche": "restoran za proslave", "known_emails": ["inforestoransaran@gmail.com"]},
    {"company": "Restoran Franš", "url": "https://frans.rs", "city": "Beograd", "niche": "restoran za proslave", "known_emails": ["pr@frans.rs"]},

    # Poliklinike i bolnice
    {"company": "Opšta Bolnica Aurora", "url": "https://aurorabolnica.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Poliklinika Santa Maria", "url": "https://santamaria.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Poliklinika Cardiovita", "url": "https://cardiovita.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Poliklinika Alfa Medic", "url": "https://alfamedic.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Poliklinika Sana Medic", "url": "https://sanamedic.rs", "city": "Kragujevac", "niche": "poliklinika"},
    {"company": "Poliklinika Smart Med", "url": "https://smartmed.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Specijalna bolnica Sveti Luka", "url": "https://bolnicasvetiluka.rs", "city": "Petrovaradin", "niche": "poliklinika"},

    # Nameštaj po meri
    {"company": "Darex Home", "url": "https://darexhome.rs", "city": "Beograd", "niche": "namestaj"},
    {"company": "Art Wood Nameštaj", "url": "https://artwood.rs", "city": "Beograd", "niche": "namestaj"},
    {"company": "Urban Line Nameštaj", "url": "https://urbanline.rs", "city": "Beograd", "niche": "namestaj"},
    {"company": "Sofa Style", "url": "https://sofa-style.rs", "city": "Beograd", "niche": "namestaj"},
    {"company": "Eurohrast Nameštaj", "url": "https://eurohrast.rs", "city": "Kragujevac", "niche": "namestaj"},

    # Restorani i event centri
    {"company": "Svečana Sala Dionis", "url": "https://dionis.rs", "city": "Beograd", "niche": "sala za svadbe"},
    {"company": "Svečana Sala Kruna", "url": "https://kruna.rs", "city": "Kragujevac", "niche": "sala za svadbe"},
    {"company": "Restoran Dunavska Terasa", "url": "https://dunavskaterasa.rs", "city": "Smederevo", "niche": "restoran za proslave"},
    {"company": "Restoran Obala", "url": "https://restoranobala.rs", "city": "Beograd", "niche": "restoran za proslave"},
]

EMAIL_REGEX = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'

def scrape_emails(url):
    urls_to_try = [url, url.rstrip('/') + '/kontakt', url.rstrip('/') + '/contact', url.rstrip('/') + '/o-nama', url.rstrip('/') + '/about']
    found = set()
    for u in urls_to_try:
        try:
            req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
            with urllib.request.urlopen(req, timeout=7, context=ctx) as resp:
                html = resp.read().decode('utf-8', errors='ignore')
                matches = re.findall(EMAIL_REGEX, html)
                for m in matches:
                    m_lower = m.lower().strip('.')
                    if any(m_lower.endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg', '.css', '.js']):
                        continue
                    if any(dummy in m_lower for dummy in ['sentry', 'wix', 'example', 'domain', 'format', 'wght', 'polyfill', 'lodash', 'schema', 'email.com', 'user@']):
                        continue
                    found.add(m_lower)
        except Exception:
            pass
    return list(found)

def check_mx(email):
    domain = email.split('@')[1]
    try:
        answers = dns.resolver.resolve(domain, 'MX')
        return bool(answers)
    except Exception:
        return False

verified_candidates = []

for c in candidates:
    domain = get_root_domain(c['url'])
    if domain in history_domains:
        print(f"[-] Domain {domain} already in history. Skipping.")
        continue

    print(f"\nScanning {c['company']} ({c['url']})...")
    emails = scrape_emails(c['url'])
    if c.get("known_emails"):
        for ke in c["known_emails"]:
            if ke not in emails:
                emails.append(ke)
    print(f"  Found emails: {emails}")

    valid_email = None
    for em in emails:
        if em in history:
            print(f"  Email {em} already in history.")
            continue
        em_domain = get_root_domain(em)
        if em_domain in history_domains and em_domain not in ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com']:
            print(f"  Email domain {em_domain} already in history.")
            continue
        if not check_mx(em):
            print(f"  Email {em} failed MX check.")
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
            print(f"  [-] SMTP error for {em}: {e}")

    if valid_email:
        verified_candidates.append({
            "company": c['company'],
            "url": c['url'],
            "email": valid_email,
            "city": c['city'],
            "niche": c['niche']
        })
        print(f"===> QUALIFIED: {c['company']} -> {valid_email}")

print(f"\n==========================================")
print(f"Total Qualified: {len(verified_candidates)}")
import json
with open('scripts/qualified_batch209.json', 'w', encoding='utf-8') as f:
    json.dump(verified_candidates, f, indent=2, ensure_ascii=False)
