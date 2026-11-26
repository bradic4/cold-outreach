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
    if len(parts) >= 2:
        if parts[-2] in ['co', 'org', 'in', 'edu', 'gov'] and len(parts) >= 3:
            return '.'.join(parts[-3:])
        return '.'.join(parts[-2:])
    return text

history_domains = set()
for item in history:
    history_domains.add(get_root_domain(item))

print(f"History contains {len(history)} items and {len(history_domains)} unique domains.")

candidates = [
    # Poliklinike i ordinacije
    {"company": "Poliklinika Živanović", "url": "https://poliklinikazivanovic.com", "city": "Kragujevac", "niche": "poliklinika"},
    {"company": "Dom Zdravlja Life Care", "url": "https://domzdravljalifecare.rs", "city": "Kragujevac", "niche": "poliklinika"},
    {"company": "Capitol Medical", "url": "https://capitolmedical.rs", "city": "Kragujevac", "niche": "poliklinika"},
    {"company": "Poliklinika Dr Mijatović", "url": "https://poliklinikadrmijatovic.rs", "city": "Kragujevac", "niche": "poliklinika"},
    {"company": "Tesla Medic MR", "url": "https://teslamedic.rs", "city": "Kragujevac", "niche": "dijagnostika"},
    {"company": "Ordinacija PulsMedic", "url": "https://pulsmedic.rs", "city": "Gornji Milanovac", "niche": "ordinacija"},

    # Event centri i restorani za svadbe
    {"company": "Exclusive Event Center", "url": "https://exclusive-event.rs", "city": "Kragujevac", "niche": "event centar"},
    {"company": "Hotel Ženeva LUX", "url": "https://zenevalux.com", "city": "Kragujevac", "niche": "sala za svadbe"},
    {"company": "Restoran Jezero", "url": "https://restoranjezero.rs", "city": "Kragujevac", "niche": "restoran za proslave"},
    {"company": "Woodland Resort", "url": "https://woodland.rs", "city": "Kragujevac", "niche": "event centar"},

    # Nameštaj i kuhinje po meri
    {"company": "Mikron Nameštaj", "url": "https://mikronnamestaj.rs", "city": "Kragujevac", "niche": "namestaj"},
    {"company": "Iverta Furniture", "url": "https://iverta.rs", "city": "Kragujevac", "niche": "kuhinje"},
    {"company": "Univer Prof", "url": "https://univerprof.rs", "city": "Kragujevac", "niche": "kuhinje"},
    {"company": "Stamenković Nameštaj", "url": "https://namestajstamenkovic.com", "city": "Kragujevac", "niche": "namestaj"}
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
                    if any(dummy in m_lower for dummy in ['vas@email', 'yourmail', 'email@mail', 'sve@domen', 'domen.com', 'example.com', 'name@email.com']):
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
    print(f"  Found emails: {emails}")

    valid_email = None
    for em in emails:
        if em in history:
            print(f"  Email {em} already in history.")
            continue
        if not check_mx(em):
            print(f"  Email {em} failed MX check.")
            continue
        print(f"  Testing SMTP for {em}...")
        if mailer.verify_mailbox_smtp(em, 'ivanbradic.biz@gmail.com'):
            print(f"  [+] SMTP OK for {em}")
            valid_email = em
            break
        else:
            print(f"  [-] SMTP failed for {em}")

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
