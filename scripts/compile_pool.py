import json
import os

with open('.mp/sent_emails_history.txt', 'r', encoding='utf-8') as f:
    history = set(line.strip().lower() for line in f if line.strip())

candidates = []
seen = set()

def add_candidate(c):
    em = c['email'].lower().strip()
    dom = c['url'].split('//')[-1].split('/')[0].replace('www.', '').lower()
    if em in history or dom in history or em in seen or dom in seen:
        return
    seen.add(em)
    seen.add(dom)
    candidates.append(c)

# 1. Private medical clinics & practices from pool_nov30_verified.json
pool1 = json.load(open('scripts/pool_nov30_verified.json', encoding='utf-8'))
junk_keywords = ['dom zdravlja', 'bolnica', 'bolnic', 'kcs.ac', 'ukck', 'zcue', 'zcloznica', 'wiener', 'companywall', 'privredni']

for p in pool1:
    company = p['company']
    u = p['url']
    em = p['email']
    if any(jk in company.lower() or jk in u.lower() or jk in em.lower() for jk in junk_keywords):
        continue
    # Clean company title if needed
    comp_clean = company.replace('&#8211;', '-').strip()
    if comp_clean.startswith('Naslovna') or comp_clean.startswith('Home') or comp_clean.startswith('Почетна'):
        dom = u.split('//')[-1].split('/')[0].replace('www.', '').replace('.rs', '').replace('.co.rs', '')
        comp_clean = f"Ordinacija {dom.capitalize()}"
    add_candidate({
        'company': comp_clean,
        'url': u,
        'email': em,
        'role': f"Privatna specijalistička praksa i savremeni pregledi {p.get('city', 'Srbija')}",
        'query': f"poliklinika pregledi dijagnostika {p.get('city', 'srbija')}",
        'niche': 'poliklinika'
    })

# 2. From target_verified.json
if os.path.exists('scripts/target_verified.json'):
    targs = json.load(open('scripts/target_verified.json', encoding='utf-8'))
    for t in targs:
        em = t['email']
        if 'primer@domen' in em:
            continue
        niche = t.get('niche', '')
        if niche == 'sala za svadbe':
            role = f"Ekskluzivna sala za venčanja, bankete i proslave {t.get('city', 'Srbija')}"
            q = f"sala za svadbe proslave vencanja {t.get('city', 'srbija')}"
        elif niche == 'namestaj':
            role = f"Izrada nameštaja i kuhinja po meri visokog kvaliteta {t.get('city', 'Srbija')}"
            q = f"namestaj po meri kuhinje plakari {t.get('city', 'srbija')}"
        else:
            role = f"Usluge i ponuda {t.get('city', 'Srbija')}"
            q = f"{niche} {t.get('city', 'srbija')}"
        
        add_candidate({
            'company': t['company'],
            'url': t['url'],
            'email': em,
            'role': role,
            'query': q,
            'niche': niche
        })

# 3. From more_verified.json
if os.path.exists('scripts/more_verified.json'):
    mores = json.load(open('scripts/more_verified.json', encoding='utf-8'))
    for m in mores:
        em = m['email']
        niche = m.get('niche', '')
        if 'sala' in niche or 'restoran' in niche:
            role = f"Restoran i sala za proslave, venčanja i svečanosti {m.get('city', 'Beograd')}"
            q = f"restoran sala za svadbe vencanja proslave {m.get('city', 'beograd')}"
        elif niche == 'namestaj':
            role = f"Izrada unikatnog nameštaja po meri i opremanje enterijera {m.get('city', 'Srbija')}"
            q = f"namestaj po meri kuhinje enterijer {m.get('city', 'srbija')}"
        else:
            role = f"Usluge i ponuda {m.get('city', 'Srbija')}"
            q = f"{niche} {m.get('city', 'srbija')}"
        
        add_candidate({
            'company': m['company'],
            'url': m['url'],
            'email': em,
            'role': role,
            'query': q,
            'niche': niche
        })

print(f"Total curated and verified leads ready for dispatch: {len(candidates)}")
for i, c in enumerate(candidates, 1):
    print(f"{i}. {c['company']} ({c['email']}) [{c['niche']}]")

with open('scripts/ready_pool.json', 'w', encoding='utf-8') as f:
    json.dump(candidates, f, indent=2, ensure_ascii=False)
