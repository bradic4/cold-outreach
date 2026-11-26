import sys, urllib.request, re
sys.path.insert(0, 'src')
from outreach import mailer

with open('.mp/sent_emails_history.txt') as f:
    hist = set(l.strip().lower() for l in f if l.strip())

candidates = [
    "https://stulicenterijeri.com/kontakt/",
    "https://stulicenterijeri.com",
    "https://dentib.rs",
    "https://dentib.rs/kontakt",
    "https://caninus.rs",
    "https://caninus.rs/kontakt",
    "https://dcmerkur.rs",
    "https://dcmerkur.rs/kontakt",
    "https://poliklinikadrmijatovic.rs",
    "https://poliklinikadrmijatovic.rs/kontakt",
    "https://ivanr.rs",
    "https://ivanr.rs/kontakt"
]

for u in candidates:
    try:
        req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=5) as r:
            html = r.read().decode('utf-8', errors='ignore')
            emails = re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', html)
            for e in set(emails):
                e_low = e.lower().strip('.')
                if e_low not in hist and not any(e_low.endswith(x) for x in ['.png', '.jpg', '.css', '.js']):
                    ok = mailer.verify_mailbox_smtp(e_low, 'ivanbradic.biz@gmail.com')
                    print(f"FOUND: {u} -> {e_low} (SMTP: {ok})")
    except Exception as ex:
        pass
