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

def get_root_domain(text):
    text = text.lower().strip()
    if '@' in text: text = text.split('@')[-1]
    elif '://' in text: text = urllib.parse.urlparse(text).netloc
    text = text.split(':')[0]
    parts = text.split('.')
    if len(parts) > 2 and parts[-2] in ['co', 'org', 'edu', 'ac', 'gov', 'in']:
        return '.'.join(parts[-3:])
    return '.'.join(parts[-2:]) if len(parts) >= 2 else text

history_domains = {get_root_domain(x) for x in history}

candidates = [
    # Arhitektonski i enterijerski studiji / nameštaj
    {"company": "PUJO Design", "url": "https://pujo.rs", "city": "Beograd", "niche": "namestaj"},
    {"company": "A4 Studio", "url": "https://a4studio.rs", "city": "Beograd", "niche": "namestaj"},
    {"company": "Line Studio Enterijer", "url": "https://linestudio.rs", "city": "Beograd", "niche": "namestaj"},
    {"company": "Studio OBE", "url": "https://studioobe.com", "city": "Beograd", "niche": "namestaj"},
    {"company": "Synthesis Quatro", "url": "https://synthesisquatro.com", "city": "Beograd", "niche": "namestaj"},
    {"company": "Modus Enterijeri", "url": "https://modusenterijeri.rs", "city": "Beograd", "niche": "namestaj"},
    {"company": "Drvo Dizajn", "url": "https://drvodizajn.rs", "city": "Novi Sad", "niche": "namestaj"},
    {"company": "Kuhinje Dama", "url": "https://damakuhinje.rs", "city": "Beograd", "niche": "kuhinje"},

    # Restorani i sale za svadbe
    {"company": "Restoran Kumbara", "url": "https://kumbara.rs", "city": "Beograd", "niche": "restoran za proslave"},
    {"company": "Restoran Bajka", "url": "https://restoranbajka.rs", "city": "Beograd", "niche": "restoran za proslave"},
    {"company": "Restoran Pahuljica", "url": "https://restoranpahuljica.rs", "city": "Beograd", "niche": "restoran za proslave"},
    {"company": "Restoran Dačo", "url": "https://restorandaco.rs", "city": "Beograd", "niche": "restoran za proslave"},
    {"company": "Restoran Kolarac", "url": "https://restorankolarac.rs", "city": "Beograd", "niche": "restoran"},
    {"company": "Restoran Mikan", "url": "https://restoranmikan.rs", "city": "Beograd", "niche": "restoran"},

    # Poliklinike
    {"company": "Poliklinika Sanitas", "url": "https://sanitas.rs", "city": "Jagodina", "niche": "poliklinika"},
    {"company": "Poliklinika Medicus", "url": "https://medicus.rs", "city": "Ćuprija", "niche": "poliklinika"},
    {"company": "Poliklinika Zdravlje", "url": "https://zdravljevaljevo.rs", "city": "Valjevo", "niche": "poliklinika"},
    {"company": "Poliklinika Hipokrat", "url": "https://hipokratcacak.rs", "city": "Čačak", "niche": "poliklinika"},
]

EMAIL_REGEX = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'

def scrape_emails(url):
    urls_to_try = [url, url.rstrip('/') + '/kontakt', url.rstrip('/') + '/kontakt/', url.rstrip('/') + '/contact', url.rstrip('/') + '/o-nama']
    found = set()
    for u in urls_to_try:
        try:
            req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=5, context=ctx) as resp:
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

verified = []

for c in candidates:
    dom = get_root_domain(c['url'])
    if dom in history_domains:
        print(f"[-] Domain {dom} already in history. Skipping.")
        continue

    print(f"\nScanning {c['company']} ({c['url']})...")
    emails = scrape_emails(c['url'])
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
        verified.append({
            "company": c['company'],
            "url": c['url'],
            "email": valid_email,
            "city": c['city'],
            "niche": c['niche']
        })
        print(f"===> QUALIFIED: {c['company']} -> {valid_email}")

print(f"\n==========================================")
print(f"Total Qualified: {len(verified)}")
import json
with open('scripts/qualified_batch211_extra.json', 'w', encoding='utf-8') as f:
    json.dump(verified, f, indent=2, ensure_ascii=False)
