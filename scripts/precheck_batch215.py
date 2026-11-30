import csv, sys, os
sys.path.insert(0, 'src')
from outreach import mailer

with open('.mp/sent_emails_history.txt', 'r', encoding='utf-8') as f:
    history = set(l.strip().lower() for l in f if l.strip())

with open('data/outreach_queue.csv', 'r', encoding='utf-8') as f:
    reader = list(csv.DictReader(f))

print(f"Checking {len(reader)} leads in queue...")
ok = True
for r in reader:
    em = r['email'].lower().strip()
    dom = r['url'].split('//')[-1].split('/')[0].replace('www.', '').lower()
    if em in history or dom in history:
        print(f"FAIL in history: {r['company']} ({em})")
        ok = False
    v = mailer.verify_mailbox_smtp(em, 'ivanbradic.biz@gmail.com')
    print(f"- {r['company']} ({em}): SMTP={v}")
    if not v:
        ok = False

print("PRECHECK RESULT:", ok)
