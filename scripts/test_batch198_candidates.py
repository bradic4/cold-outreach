import os
import re
import sys
import dns.resolver
import requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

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
        "company": "Lukić Medica",
        "url": "https://lukicmedica.rs",
        "city": "Aranđelovac",
        "role": "Specijalistički medicinski centar i medicina rada Aranđelovac",
        "query": "poliklinika medicina rada arandjelovac lukic medica"
    },
    {
        "company": "Poliklinika AS Medic",
        "url": "https://asmedic.rs",
        "city": "Vrnjačka Banja",
        "role": "Specijalistička poliklinika, interna medicina i hirurgija Vrnjačka Banja",
        "query": "poliklinika interna medicina vrnjacka banja as medic"
    },
    {
        "company": "Poliklinika Medica Stepanović",
        "url": "https://medicastepanovic.rs",
        "city": "Trstenik",
        "role": "Specijalistička poliklinika i savremena dijagnostika Trstenik",
        "query": "poliklinika dijagnostika trstenik medica stepanovic"
    },
    {
        "company": "Poliklinika Maxx Medic",
        "url": "https://maxxmedic.rs",
        "city": "Aleksinac",
        "role": "Specijalistička poliklinika i interna medicina Aleksinac",
        "query": "poliklinika interna medicina aleksinac maxx medic"
    },
    {
        "company": "Poliklinika Topmedik",
        "url": "https://topmedik.rs",
        "city": "Prokuplje",
        "role": "Dom zdravlja, poliklinika i ultrazvučna dijagnostika Prokuplje",
        "query": "poliklinika dom zdravlja dijagnostika prokuplje topmedik"
    },
    {
        "company": "Vrnjačko Vrelo Resort",
        "url": "https://vrnjackovreloresort.com",
        "city": "Vrnjačka Banja",
        "role": "Resort, ekskluzivni restoran i prostor za venčanja Vrnjačka Banja",
        "query": "resort sala za svadbe vencanja vrnjacka banja vrelo"
    },
    {
        "company": "Hotel Tonanti",
        "url": "https://hoteltonanti.rs",
        "city": "Vrnjačka Banja",
        "role": "Luksuzni hotel i ekskluzivne sale za proslave i venčanja Vrnjačka Banja",
        "query": "hotel sala za proslave vencanja vrnjacka banja tonanti"
    },
    {
        "company": "Restoran Kod Koče",
        "url": "https://kodkoce.rs",
        "city": "Vrnjačka Banja",
        "role": "Restoran i sale za svečanosti, proslave i svadbe Vrnjačka Banja",
        "query": "restoran sala za svadbe proslave vrnjacka banja kod koce"
    },
    {
        "company": "IN-STAN Stolarija",
        "url": "https://in-stan.rs",
        "city": "Vrnjačka Banja",
        "role": "Izrada modernih kuhinja i nameštaja po meri Vrnjačka Banja",
        "query": "kuhinje po meri namestaj vrnjacka banja in stan"
    },
    {
        "company": "Restoran Oaza Aleksinac",
        "url": "https://oazaaleksinac.com",
        "city": "Aleksinac",
        "role": "Restoran i sala za svečanosti i proslave Aleksinac",
        "query": "restoran sala za proslave aleksinac oaza"
    },
    {
        "company": "Restoran Stella",
        "url": "https://stella.co.rs",
        "city": "Prokuplje",
        "role": "Restoran i svečana sala za svadbe i veselja Prokuplje",
        "query": "restoran sala za svadbe vencanja prokuplje stella"
    }
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

print(f"Testing {len(candidates)} candidates for Batch 198...\n")

qualified = []

for c in candidates:
    url = c["url"]
    dom = url.split("//")[-1].split("/")[0].replace("www.", "").lower().strip()

    if dom in sent_history:
        print(f"[-] {c['company']} ({dom}): Domain in history!")
        continue

    html_content = ""
    try:
        r = requests.get(url, headers=headers, timeout=10, verify=False)
        html_content += r.text
        for sub in ["/kontakt", "/kontakt/", "/contact", "/contact-us", "/o-nama", "/rezervacije", "/restoran"]:
            try:
                r_sub = requests.get(url.rstrip("/") + sub, headers=headers, timeout=8, verify=False)
                html_content += " " + r_sub.text
            except Exception:
                pass
    except Exception as e:
        print(f"[-] {c['company']}: Failed to fetch {url}: {e}")
        continue

    raw_emails = re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', html_content)
    emails_found = set()
    for e in raw_emails:
        e_clean = e.lower().strip().rstrip(".")
        if not any(e_clean.endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".webp", ".svg", ".js", ".css"]):
            if not any(x in e_clean for x in ["wixpress", "sentry", "example", "domain", "wordpress", "schema.org", "vas@email", "yourmail"]):
                emails_found.add(e_clean)

    if not emails_found:
        print(f"[-] {c['company']}: No emails found on {url}")
        continue

    found_valid = False
    for em in sorted(list(emails_found), key=lambda x: (not x.startswith("info"), not x.startswith("office"), not x.startswith("kontakt"))):
        if em in sent_history:
            print(f"[-] {c['company']} ({em}): Email already in history!")
            continue

        email_domain = em.split("@")[-1]
        try:
            mx_records = dns.resolver.resolve(email_domain, 'MX')
            if not mx_records:
                continue
        except Exception:
            continue

        smtp_ok = mailer.verify_mailbox_smtp(em, sender_addr)
        if smtp_ok:
            print(f"[+] QUALIFIED: {c['company']} | {url} | {em} | SMTP: OK")
            qualified.append({
                "company": c["company"],
                "url": url,
                "email": em,
                "role": c["role"],
                "query": c["query"],
                "city": c["city"]
            })
            found_valid = True
            break
        else:
            print(f"[-] {c['company']} ({em}): SMTP rejected")

    if not found_valid:
        print(f"[-] {c['company']}: No valid SMTP mailboxes among {emails_found}")

print(f"\nTotal Qualified Candidates for Batch 198: {len(qualified)}")
for q in qualified:
    print(f"- {q['company']} ({q['city']}): {q['email']} | {q['url']}")
