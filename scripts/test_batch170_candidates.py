import os
import re
import sys
import dns.resolver
import requests

sys.path.insert(0, "src")
from outreach import mailer

history_file = os.path.join(".mp", "sent_emails_history.txt")
sent_history = set()
if os.path.exists(history_file):
    with open(history_file, "r", encoding="utf-8") as f:
        sent_history = {line.strip().lower() for line in f if line.strip()}

sender_addr = "ivanbradic.biz@gmail.com"

candidates = [
    {
        "company": "Stomatološka ordinacija Radosavljević",
        "url": "https://www.zubarkraljevo.com",
        "expected_email": "stom.ordinacijaradosavljevic@gmail.com",
        "city": "Kraljevo",
        "role": "Specijalistička stomatološka ordinacija Kraljevo"
    },
    {
        "company": "Stomatologija Milosavljević",
        "url": "https://stomatologijamilosavljevic.com",
        "expected_email": "info@stomatologijamilosavljevic.com",
        "city": "Kraljevo",
        "role": "Stomatološka ordinacija i 3D ortopan centar Kraljevo"
    },
    {
        "company": "Dent In Plus",
        "url": "https://dentinplus.com",
        "expected_email": "dent.in.plus@gmail.com",
        "city": "Kraljevo",
        "role": "Implant centar i estetska stomatologija Kraljevo"
    },
    {
        "company": "Stomatološka ordinacija Novi Osmeh",
        "url": "https://noviosmeh.com",
        "expected_email": "uziceosmeh@gmail.com",
        "city": "Užice",
        "role": "Specijalistička stomatološka ordinacija Užice"
    },
    {
        "company": "Ordinacija Amelia",
        "url": "https://amelia.rs",
        "expected_email": "ordinacija.amelia@gmail.com",
        "city": "Užice",
        "role": "Specijalistička stomatološka ordinacija parodontologije Užice"
    },
    {
        "company": "Hotel Stara Planina",
        "url": "https://hotelstaraplanina.com",
        "expected_email": "reservation@hotelstaraplanina.com",
        "city": "Stara Planina",
        "role": "Hotelski i wellness kompleks Jabučko ravnište Stara Planina"
    },
    {
        "company": "Stara Planina Apartmani",
        "url": "https://staraplaninaapartmani.com",
        "expected_email": "info@staraplaninaapartmani.com",
        "city": "Stara Planina",
        "role": "Portal i apartmanski smeštaj Stara Planina"
    },
    {
        "company": "Hotel Srebrno Jezero",
        "url": "https://hotelsrebrnojezero.rs",
        "expected_email": "hotelsrebrnojezero@gmail.com",
        "city": "Srebrno Jezero",
        "role": "Hotelski smeštaj i restoran Srebrno Jezero"
    },
    {
        "company": "Silver Lake Resort",
        "url": "https://srebrnojezero.com",
        "expected_email": "office@danubiapark.com",
        "city": "Srebrno Jezero",
        "role": "Hotelsko-turistički kompleks Danubia Park Srebrno Jezero"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates...\n")

for c in candidates:
    url = c["url"]
    expected_email = c["expected_email"].lower().strip()
    dom = url.split("//")[-1].split("/")[0].replace("www.", "").lower().strip()

    # 1. History check
    if expected_email in sent_history:
        print(f"[-] {c['company']}: Email {expected_email} already in history!")
        continue
    if dom in sent_history:
        print(f"[-] {c['company']}: Domain {dom} already in history!")
        continue

    # 2. Live HTML check
    html_content = ""
    emails_found = set()
    try:
        r = requests.get(url, headers=headers, timeout=10, verify=False)
        html_content += r.text
        # also try /kontakt or /contact if expected not in home
        if expected_email not in r.text.lower():
            for sub in ["/kontakt", "/kontakt/", "/contact", "/contact-us", "/o-nama"]:
                try:
                    r_sub = requests.get(url.rstrip("/") + sub, headers=headers, timeout=8, verify=False)
                    html_content += " " + r_sub.text
                except Exception:
                    pass
    except Exception as e:
        print(f"[-] {c['company']}: Failed to fetch {url}: {e}")
        continue

    # regex email search
    raw_emails = re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', html_content)
    for e in raw_emails:
        e_clean = e.lower().strip().rstrip(".")
        if not any(e_clean.endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".webp", ".svg", ".js", ".css"]):
            emails_found.add(e_clean)

    if expected_email not in emails_found:
        print(f"[?] {c['company']}: Expected {expected_email} not found on page. Found: {emails_found}")
        # check if there is an alternative good email found
        valid_found = [em for em in emails_found if not em.endswith("@wixpress.com") and not em.endswith("@sentry.io") and not em.endswith("example.com")]
        if not valid_found:
            continue
        email_to_use = valid_found[0]
    else:
        email_to_use = expected_email

    # 3. MX check
    email_domain = email_to_use.split("@")[-1]
    try:
        mx_records = dns.resolver.resolve(email_domain, 'MX')
        if not mx_records:
            print(f"[-] {c['company']}: No MX records for {email_domain}")
            continue
    except Exception as e:
        print(f"[-] {c['company']}: MX lookup failed for {email_domain}: {e}")
        continue

    # 4. SMTP mailbox check
    smtp_ok = mailer.verify_mailbox_smtp(email_to_use, sender_addr)
    if not smtp_ok:
        print(f"[-] {c['company']} ({email_to_use}): SMTP rejected")
        continue

    print(f"[+] QUALIFIED: {c['company']} | {url} | {email_to_use} | SMTP: OK")
