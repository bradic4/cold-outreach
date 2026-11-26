import sys
sys.path.insert(0, 'src')
from outreach import mailer

with open('.mp/sent_emails_history.txt') as f:
    hist = set(l.strip().lower() for l in f if l.strip())

candidates = [
    ("dclunepozega@gmail.com", "https://drlune.rs"),
    ("dcaltamedika@gmail.com", "https://altamedika.com"),
    ("branelonca@gmail.com", "https://corona-clinic.com")
]

for em, u in candidates:
    if em in hist or u in hist:
        print(f"Skipping {em}")
        continue
    ok = mailer.verify_mailbox_smtp(em, 'ivanbradic.biz@gmail.com')
    print(f"SMTP {em} -> {ok}")
