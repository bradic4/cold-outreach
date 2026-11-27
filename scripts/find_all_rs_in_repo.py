import glob
import re
import os
import urllib.parse
import sys
import dns.resolver

sys.path.insert(0, 'src')
from outreach import mailer

with open('.mp/sent_emails_history.txt', 'r', encoding='utf-8') as f:
    hist = {l.strip().lower() for l in f if l.strip()}

def get_root_domain(text):
    text = text.lower().strip()
    if '@' in text:
        text = text.split('@')[-1]
    elif '://' in text:
        text = urllib.parse.urlparse(text).netloc
    text = text.split(':')[0]
    parts = text.split('.')
    if len(parts) > 2 and parts[-2] in ['co', 'org', 'edu', 'ac', 'gov', 'in']:
        return '.'.join(parts[-3:])
    return '.'.join(parts[-2:]) if len(parts) >= 2 else text

hist_doms = {get_root_domain(x) for x in hist}

rs_candidates = []
seen = set()

# Pattern for dictionary entries
dict_pat = re.compile(r'["\'](?:name|company)["\']\s*:\s*["\']([^"\']+)["\']\s*,\s*["\']url["\']\s*:\s*["\']([^"\']+)["\']\s*,\s*["\']email["\']\s*:\s*["\']([^"\']+)["\']')

for p in glob.glob('scripts/*.py') + glob.glob('scripts/*.json') + glob.glob('data/*.csv'):
    try:
        with open(p, 'r', encoding='utf-8', errors='ignore') as f:
            c = f.read()
    except Exception:
        continue
    
    matches = dict_pat.findall(c)
    for name, u, em in matches:
        if '.rs' in u.lower() or '.rs' in em.lower():
            em_clean = em.strip().lower()
            u_clean = u.strip()
            d = get_root_domain(u_clean)
            ed = get_root_domain(em_clean)
            if em_clean in hist or d in hist_doms or ed in hist_doms:
                continue
            if em_clean in seen:
                continue
            seen.add(em_clean)
            rs_candidates.append({"company": name, "url": u_clean, "email": em_clean})

print(f"Total uncontacted RS candidates found: {len(rs_candidates)}")

verified = []
for item in rs_candidates:
    em = item["email"]
    try:
        domain = em.split('@')[1]
        if not dns.resolver.resolve(domain, 'MX'):
            continue
        if mailer.verify_mailbox_smtp(em, 'ivanbradic.biz@gmail.com'):
            print(f"[+] VERIFIED: {item['company']} | {item['url']} | {em}")
            verified.append(item)
    except Exception:
        pass

print(f"\nTotal newly verified: {len(verified)}")
for v in verified:
    print(v)

import json
with open('scripts/repo_verified_rs.json', 'w', encoding='utf-8') as f:
    json.dump(verified, f, indent=2, ensure_ascii=False)
