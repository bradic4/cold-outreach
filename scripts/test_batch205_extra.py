import urllib.request
import re
import dns.resolver
from urllib.parse import urlparse
import sys
import os

# Add src to path
sys.path.insert(0, "src")
from outreach import mailer

candidates = [
    # Event centers / Restorani / Sale za svadbe
    ("Restoran Alas Fruška Gora", "https://restoranalas.rs"),
    ("Restoran Oaza Gložan", "https://restoranoaza.rs"),
    ("Restoran Vidikovac Ledinci", "https://vidikovac.rs"),
    ("Sala za proslave Princ Novi Sad", "https://salazaproslaveprinc.rs"),
    ("Restoran Sokače Novi Sad", "https://sokace.rs"),
    ("Restoran Lanterna Novi Sad", "https://lanterna.rs"),
    ("Restoran Dvor Bačka Palanka", "https://restorandvor.rs"),
    ("Vila Moskva Novi Sad", "https://vilamoskva.rs"),
    ("Restoran Šampanjac Novi Sad", "https://restoransampanjac.rs"),
    ("Etno Selo Tiganjica", "https://tiganjica.com"),
    ("Restoran Kastel Ečka", "https://kastelecka.com"),
    ("Kaštel Cindorff", "https://kastel-cindorff.rs"),
    ("Restoran Fontana Novi Sad", "https://restoranfontana.com"),
    # Nameštaj po meri
    ("Line Milanović Nameštaj", "https://linemilanovic.com"),
    ("Enterijer Janković", "https://enterijer-jankovic.co.rs"),
    ("Stil Les Nameštaj", "https://stilles.rs"),
    ("Artisan Nameštaj Novi Sad", "https://artisan.rs"),
    ("Nameštaj Popović", "https://namestajpopovic.rs"),
    ("D&D Enterijer", "https://ddenterijer.rs"),
    # Poliklinike / ordinacije
    ("Poliklinika Medic Novi Sad", "https://poliklinikamedic.rs"),
    ("Poliklinika Human Niš", "https://poliklinikahuman.rs"),
    ("Poliklinika Cardios Novi Sad", "https://cardios.rs"),
    ("Poliklinika Panacea Novi Sad", "https://panacea.rs"),
    ("Specijalistička ordinacija Dr Đorđević", "https://drdjordjevic.rs"),
    ("Poliklinika Vaša Kuća Zdravlja", "https://vasakucazdravlja.rs"),
]

with open(".mp/sent_emails_history.txt", "r", encoding="utf-8") as f:
    history = set(line.strip().lower() for line in f if line.strip())

qualified = []

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

email_regex = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}')

for name, url in candidates:
    parsed = urlparse(url)
    domain = parsed.netloc.replace("www.", "").lower()
    
    if domain in history:
        print(f"[-] Domain {domain} already in history. Skipping.")
        continue
        
    print(f"\nScanning {name} ({url})...")
    emails = set()
    
    # Try home page and /kontakt
    for path in ["", "/kontakt", "/contact", "/o-nama", "/about"]:
        target_url = url.rstrip("/") + path
        try:
            req = urllib.request.Request(target_url, headers=headers)
            with urllib.request.urlopen(req, timeout=7) as resp:
                html = resp.read().decode('utf-8', errors='ignore')
                found = email_regex.findall(html)
                for em in found:
                    em_lower = em.lower()
                    if any(bad in em_lower for bad in ['example', 'domain', 'email.com', 'wix', 'sentry', 'png', 'jpg', 'jpeg', 'webp', 'bootstrap', 'wordpress', 'schema', 'wght', 'format']):
                        continue
                    if em_lower in history:
                        continue
                    emails.add(em_lower)
        except Exception as e:
            pass
            
    print(f"  Found emails: {list(emails)}")
    
    # Verify MX and SMTP
    valid_email = None
    for em in emails:
        parts = em.split('@')
        em_domain = parts[1]
        try:
            answers = dns.resolver.resolve(em_domain, 'MX')
            if not answers:
                continue
        except Exception:
            continue
            
        print(f"  Testing SMTP for {em}...")
        try:
            res = mailer.verify_mailbox_smtp(em, "ivanbradic.biz@gmail.com")
            if res.get("deliverable"):
                print(f"  [+] SMTP OK for {em}")
                valid_email = em
                break
            else:
                print(f"  [-] SMTP failed for {em}: {res.get('reason')}")
        except Exception as e:
            print(f"  [-] SMTP error for {em}: {e}")
            
    if valid_email:
        print(f"===> QUALIFIED: {name} -> {valid_email}")
        qualified.append({
            "name": name,
            "url": url,
            "email": valid_email
        })

print("\n==========================================")
print(f"Total Extra Qualified: {len(qualified)}")
for q in qualified:
    print(f"- {q['name']}: {q['email']} ({q['url']})")
