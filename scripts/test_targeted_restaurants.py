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
    ("Restoran Kovač", "https://kovacrestoran.com"),
    ("Restoran Dva Jelena", "https://dvajelena.rs"),
    ("Restoran Rubin Košutnjak", "https://restoranrubin.rs"),
    ("Restoran Tabor", "https://restorantabor.rs"),
    ("Restoran Manjež", "https://hotelmanjez.rs"),
    ("Restoran Vidikovac", "https://vidikovac.rs"),
    ("Restoran Milošev Konak", "https://milosevkonak.rs"),
    ("Restoran Stari Fijaker", "https://starifijaker.rs"),
    ("Restoran Sokak", "https://restoransokak.rs"),
    ("Restoran Madera", "https://maderarestoran.com"),
    ("Restoran Tri Šešira", "https://trisesira.rs"),
    ("Restoran Gardoš", "https://gardos.rs"),
    ("Restoran Ambar", "https://ambarrestaurant.com"),
    ("Restoran Bella Vista", "https://bellavista.rs"),
    ("Restoran Košuta", "https://restorankosuta.rs"),
]

EMAIL_REGEX = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'

verified = []

for name, url in candidates:
    dom = url.split('//')[-1].split('/')[0].replace('www.', '').lower()
    if dom in history:
        continue
    found_emails = set()
    for path in ['', '/kontakt', '/kontakt/', '/contact', '/contact-us', '/o-nama', '/rezervacije']:
        try:
            req = urllib.request.Request(url.rstrip('/') + path, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=4, context=ctx) as r:
                html = r.read().decode('utf-8', errors='ignore')
                matches = re.findall(EMAIL_REGEX, html)
                for m in matches:
                    m_lower = m.lower().strip('.')
                    if any(m_lower.endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg', '.css', '.js']):
                        continue
                    if any(dummy in m_lower for dummy in ['sentry', 'wix', 'example', 'domain', 'format', 'wght', 'polyfill', 'lodash', 'schema', 'email.com', 'user@', 'booking.com']):
                        continue
                    found_emails.add(m_lower)
        except Exception:
            pass
    print(f"{name} ({url}) -> found {found_emails}")
    for em in found_emails:
        if em in history:
            continue
        try:
            domain = em.split('@')[1]
            if not dns.resolver.resolve(domain, 'MX'):
                continue
            if mailer.verify_mailbox_smtp(em, 'ivanbradic.biz@gmail.com'):
                print(f"[+] SMTP OK: {name} -> {em}")
                verified.append({'company': name, 'url': url, 'email': em})
                break
        except Exception as e:
            pass

print(f"\nTotal verified restaurants: {len(verified)}")
for v in verified:
    print(v)
