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
    # Sombor / Apatin
    {"company": "MRI System Sombor", "url": "https://mrisystem.rs", "city": "Sombor", "niche": "radiologija"},
    {"company": "Poliklinika Consilium", "url": "http://consilium.co.rs", "city": "Sombor", "niche": "poliklinika"},
    {"company": "Studio Soul Kitchen", "url": "https://studiosoulkitchen.rs", "city": "Sombor", "niche": "kuhinje"},
    {"company": "Nameštaj Strale", "url": "https://namestaj-strale.com", "city": "Sombor", "niche": "namestaj"},
    {"company": "Barcode Event Hall", "url": "https://barcodeeventhall.rs", "city": "Sombor", "niche": "event centar"},
    {"company": "Svečana Sala 025", "url": "https://svecanasala025.com", "city": "Sombor", "niche": "sala za svadbe"},
    
    # Južna Srbija (Pirot, Leskovac, Vranje)
    {"company": "Poliklinika Deva Med", "url": "https://devamed.rs", "city": "Pirot", "niche": "poliklinika"},
    {"company": "Dom Zdravlja DCM", "url": "https://domzdravljadcm.rs", "city": "Leskovac", "niche": "dijagnostika"},
    {"company": "VIP Medical", "url": "https://vipmedical.rs", "city": "Vranje", "niche": "poliklinika"},
    {"company": "BN 016 Nameštaj", "url": "https://namestaj-po-meri-leskovac.rs", "city": "Leskovac", "niche": "namestaj"},
    {"company": "Prestige Restoran", "url": "https://prestigerestoranleskovac.com", "city": "Leskovac", "niche": "restoran za svadbe"},

    # Zapadna i Centralna Srbija (Čačak, Užice, Požega, Kraljevo)
    {"company": "Poliklinika Dr Lune", "url": "https://drlune.rs", "city": "Užice", "niche": "poliklinika"},
    {"company": "Park Poliklinika", "url": "https://parkpoliklinika.rs", "city": "Čačak", "niche": "poliklinika"},
    {"company": "Poliklinika Žaklina Med", "url": "https://poliklinikazaklinamed.rs", "city": "Čačak", "niche": "poliklinika"},
    {"company": "Poliklinika Medilek", "url": "https://medilek.rs", "city": "Čačak", "niche": "poliklinika"},
    {"company": "Bravura Nameštaj", "url": "https://bravura.rs", "city": "Čačak", "niche": "namestaj"},
    {"company": "Enterijer Đokić", "url": "https://enterijerdjokic.rs", "city": "Čačak", "niche": "kuhinje"},
    {"company": "Nameštaj Detlić", "url": "https://namestajdetlic.rs", "city": "Užice", "niche": "namestaj"},
    {"company": "Royal Residence", "url": "https://royalresidence.rs", "city": "Čačak", "niche": "event centar"},
    {"company": "Svečana Sala Bulevar", "url": "https://salabulevar.rs", "city": "Čačak", "niche": "sala za svadbe"},
    {"company": "Event Centar Sky", "url": "https://eventcentarsky.rs", "city": "Užice", "niche": "event centar"},

    # Šabac / Valjevo / Loznica
    {"company": "Penumbra Dijagnostika", "url": "https://penumbra.rs", "city": "Šabac", "niche": "dijagnostika"},
    {"company": "Poliklinika Jović", "url": "https://poliklinikajovic.rs", "city": "Šabac", "niche": "poliklinika"},
    {"company": "Zdravlje Plus", "url": "https://zdravljeplus.rs", "city": "Šabac", "niche": "poliklinika"},
    {"company": "Poliklinika Naše Zdravlje", "url": "https://zdravljepoliklinika.com", "city": "Valjevo", "niche": "poliklinika"},
    {"company": "Poliklinika Jokić", "url": "https://jokic.rs", "city": "Valjevo", "niche": "poliklinika"},
    {"company": "Dijagnostički Centar Loznica", "url": "https://dcloznica.rs", "city": "Loznica", "niche": "dijagnostika"},
    {"company": "MediCare Lo", "url": "https://medicarelo.rs", "city": "Loznica", "niche": "poliklinika"},
    {"company": "Svečana Sala Živojinović", "url": "https://zivojinovicvaljevo.com", "city": "Valjevo", "niche": "sala za svadbe"},
    {"company": "Ilić Enterijer", "url": "https://ilicenterijer.rs", "city": "Valjevo", "niche": "namestaj"},
    {"company": "Euro-Stil Nameštaj", "url": "https://euro-stil.co.rs", "city": "Valjevo", "niche": "namestaj"},
    {"company": "Wooddecor", "url": "https://wooddecor.rs", "city": "Valjevo", "niche": "namestaj"},
    {"company": "Gedeon Nameštaj", "url": "https://gedeonnamestaj.com", "city": "Valjevo", "niche": "namestaj"}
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
                    # Filter out image/media/dummy extensions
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
import json
with open('scripts/qualified_batch200.json', 'w', encoding='utf-8') as f:
    json.dump(verified_candidates, f, indent=2, ensure_ascii=False)
