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
    # Poliklinike i dijagnostički centri
    {"company": "Poliklinika Sanitas", "url": "https://sanitas.rs", "city": "Jagodina", "niche": "poliklinika"},
    {"company": "Poliklinika Humanitas", "url": "https://humanitas.rs", "city": "Kragujevac", "niche": "poliklinika"},
    {"company": "Poliklinika Vaš Lekar", "url": "https://vaslekar.rs", "city": "Kragujevac", "niche": "poliklinika"},
    {"company": "Poliklinika Intermedic", "url": "https://intermedickg.rs", "city": "Kragujevac", "niche": "poliklinika"},
    {"company": "Poliklinika Panajotović", "url": "https://panajotovic.rs", "city": "Pirot", "niche": "poliklinika"},
    {"company": "Dijagnostički Centar Hram", "url": "https://dchram.rs", "city": "Beograd", "niche": "dijagnostika"},
    {"company": "Poliklinika Medicus", "url": "https://medicus.rs", "city": "Ćuprija", "niche": "poliklinika"},
    {"company": "Specijalistička ordinacija Dr Ristić", "url": "https://drristic.rs", "city": "Beograd", "niche": "poliklinika"},
    {"company": "Poliklinika Kardio", "url": "https://poliklinikakardio.rs", "city": "Niš", "niche": "poliklinika"},
    {"company": "Poliklinika Medar", "url": "https://medar.rs", "city": "Beograd", "niche": "poliklinika"},

    # Restorani i sale za svadbe i proslave
    {"company": "Restoran Trem", "url": "https://restorantrem.rs", "city": "Kragujevac", "niche": "restoran za proslave"},
    {"company": "Restoran Dvorana Park", "url": "https://dvoranapark.rs", "city": "Kragujevac", "niche": "sala za svadbe"},
    {"company": "Svečana Sala Glamour", "url": "https://glamour.rs", "city": "Jagodina", "niche": "sala za proslave"},
    {"company": "Restoran Kralj", "url": "https://restorankralj.rs", "city": "Kruševac", "niche": "restoran za proslave"},
    {"company": "Restoran Bagdala", "url": "https://restoranbagdala.com", "city": "Kruševac", "niche": "restoran za proslave"},
    {"company": "Restoran Fontana Kruševac", "url": "https://fontana-ks.com", "city": "Kruševac", "niche": "restoran za proslave"},
    {"company": "Restoran Stari Hrast", "url": "https://starihrast.rs", "city": "Markovac", "niche": "restoran za proslave"},
    {"company": "Etno Selo Moravski Konaci", "url": "https://moravskikonaci.com", "city": "Velika Plana", "niche": "restoran za proslave"},

    # Nameštaj i kuhinje po meri
    {"company": "Nameštaj Vitorog", "url": "https://vitorogpromet.rs", "city": "Novi Sad", "niche": "namestaj"},
    {"company": "Matis Nameštaj", "url": "https://matis.rs", "city": "Ivanjica", "niche": "namestaj"},
    {"company": "Nameštaj Numanović", "url": "https://numanovic.com", "city": "Novi Pazar", "niche": "namestaj"},
    {"company": "Atlas Nameštaj", "url": "https://atlasuzice.com", "city": "Užice", "niche": "namestaj"},
    {"company": "Catra Nameštaj", "url": "https://catra.rs", "city": "Vranje", "niche": "namestaj"},
    {"company": "Dallas Nameštaj", "url": "https://dallasnamestaj.com", "city": "Tutun", "niche": "namestaj"},
    {"company": "Extraform Nameštaj", "url": "https://extraform.rs", "city": "Senta", "niche": "namestaj"},
    {"company": "Jela Jagodina", "url": "https://jela.rs", "city": "Jagodina", "niche": "namestaj"},
    {"company": "Lineadecor Kuhinje", "url": "https://lineadecor.rs", "city": "Beograd", "niche": "kuhinje"}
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
                    if any(dummy in m_lower for dummy in ['vas@email', 'yourmail', 'email@mail', 'sve@domen', 'domen.com', 'example.com', 'name@email.com', 'wght@', 'user@']):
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
with open('scripts/qualified_batch206.json', 'w', encoding='utf-8') as f:
    json.dump(verified_candidates, f, indent=2, ensure_ascii=False)
