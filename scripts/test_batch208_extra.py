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
    # Poliklinike
    {"company": "Poliklinika Atina", "url": "https://poliklinikaatina.rs", "city": "Novi Sad", "niche": "poliklinika"},
    {"company": "Poliklinika Hipokrat", "url": "https://hipokrat.rs", "city": "Novi Sad", "niche": "poliklinika"},
    {"company": "Poliklinika Biomedica", "url": "https://biomedica.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Poliklinika Vizim", "url": "https://vizim.co.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Specijalistička ordinacija Dr Žutić", "url": "https://drzutic.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Ordinacija Femina", "url": "https://ordinacijafemina.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Poliklinika Life Medic", "url": "https://lifemedic.rs", "city": "Beograd", "niche": "poliklinika"},

    # Restorani i sale za svadbe
    {"company": "Restoran Šešir Moj", "url": "https://sesirmoj.rs", "city": "Beograd", "niche": "restoran", "direct_email": "info@sesirmoj.rs"},
    {"company": "Restoran Dva Jelena", "url": "https://dvajelena.rs", "city": "Beograd", "niche": "restoran"},
    {"company": "Restoran Klub Književnika", "url": "https://klubknjizevnika.rs", "city": "Beograd", "niche": "restoran"},
    {"company": "Restoran Sinđelić", "url": "https://restoransindjelic.rs", "city": "Beograd", "niche": "restoran"},
    {"company": "Restoran Đorđe", "url": "https://restorandjordje.rs", "city": "Beograd", "niche": "restoran"},
    {"company": "Restoran Tabor", "url": "https://restorantabor.rs", "city": "Beograd", "niche": "restoran"},
    {"company": "Restoran Lorenzo & Kakalamba", "url": "https://lk.rs", "city": "Beograd", "niche": "restoran"},
    {"company": "Restoran Topčiderac", "url": "https://topciderac.rs", "city": "Beograd", "niche": "sala za svadbe"},

    # Nameštaj po meri
    {"company": "Nameštaj Kiki", "url": "https://namestajkiki.rs", "city": "Beograd", "niche": "namestaj"},
    {"company": "Mima Nameštaj", "url": "https://mimanamestaj.rs", "city": "Kraljevo", "niche": "namestaj"},
    {"company": "Nameštaj Bane", "url": "https://namestajbane.rs", "city": "Kragujevac", "niche": "namestaj"},
    {"company": "Enterijer Božić", "url": "https://enterijerbozic.rs", "city": "Čačak", "niche": "namestaj"},
    {"company": "Kuhinje po meri Beograd", "url": "https://kuhinjepomeri.co.rs", "city": "Beograd", "niche": "kuhinje"},
    {"company": "Saga Nameštaj", "url": "https://saganamestaj.rs", "city": "Beograd", "niche": "namestaj"}
]

EMAIL_REGEX = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'

def scrape_emails(url):
    urls_to_try = [url, url.rstrip('/') + '/kontakt', url.rstrip('/') + '/contact', url.rstrip('/') + '/o-nama', url.rstrip('/') + '/about']
    found = set()
    for u in urls_to_try:
        try:
            req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'})
            with urllib.request.urlopen(req, timeout=8, context=ctx) as resp:
                html = resp.read().decode('utf-8', errors='ignore')
                matches = re.findall(EMAIL_REGEX, html)
                for m in matches:
                    m_lower = m.lower().strip('.')
                    if any(m_lower.endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg', '.css', '.js']):
                        continue
                    if any(dummy in m_lower for dummy in ['sentry', 'wix', 'example', 'domain', 'format', 'wght', 'polyfill', 'lodash', 'schema', 'email.com']):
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
    if c.get("direct_email"):
        emails.append(c["direct_email"])
    print(f"  Found emails: {emails}")

    valid_email = None
    for em in emails:
        if em in history:
            print(f"  Email {em} already in history.")
            continue
        em_domain = get_root_domain(em)
        if em_domain in history_domains:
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
with open('scripts/qualified_batch208_extra.json', 'w', encoding='utf-8') as f:
    json.dump(verified_candidates, f, indent=2, ensure_ascii=False)
