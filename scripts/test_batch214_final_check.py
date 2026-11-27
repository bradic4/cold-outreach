import sys, os, csv, dns.resolver
sys.path.insert(0, 'src')
from outreach import mailer

with open('.mp/sent_emails_history.txt', 'r', encoding='utf-8') as f:
    history = set(line.strip().lower() for line in f if line.strip())

with open('data/outreach_queue.csv', 'r', encoding='utf-8') as f:
    reader = list(csv.DictReader(f))

all_ok = True
for r in reader:
    em = r['email'].lower().strip()
    dom = r['url'].split('//')[-1].split('/')[0].replace('www.', '').lower()
    if em in history or dom in history:
        print(f"FAILED history: {r['company']} ({em}, {dom})")
        all_ok = False
        continue
    try:
        ok = mailer.verify_mailbox_smtp(em, 'ivanbradic.biz@gmail.com')
        print(f"SMTP {r['company']} ({em}): {ok}")
        if not ok:
            all_ok = False
    except Exception as e:
        print(f"SMTP error {r['company']} ({em}): {e}")
        all_ok = False

print("ALL CANDIDATES OK:", all_ok)
