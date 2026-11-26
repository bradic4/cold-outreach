import sys, urllib.request, re
sys.path.insert(0, 'src')
from outreach import mailer

with open('.mp/sent_emails_history.txt') as f:
    hist = set(l.strip().lower() for l in f if l.strip())

candidates = [
    ("office@teslamedic.rs", "https://teslamedic.rs"),
    ("info@vinarijaaleksandrovic.co.rs", "https://vinarijaaleksandrovic.co.rs"),
    ("restoran@vinarijaaleksandrovic.co.rs", "https://vinarijaaleksandrovic.co.rs"),
    ("office@hoteloplenac.com", "https://hoteloplenac.com"),
    ("rezervacije@hoteloplenac.com", "https://hoteloplenac.com"),
    ("info@restoransimeun.rs", "https://restoransimeun.rs")
]

for em, u in candidates:
    if em in hist or u in hist:
        print(f"Skipping {em}")
        continue
    ok = mailer.verify_mailbox_smtp(em, 'ivanbradic.biz@gmail.com')
    print(f"SMTP {em} -> {ok}")
