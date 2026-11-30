import sys
sys.path.insert(0, "src")
from outreach.personalizer import Personalizer

test_cases = [
    {
        "company": "Poliklinika Medico",
        "url": "https://poliklinika-medico.rs",
        "role": "Privatna poliklinika i laboratorijska dijagnostika",
        "query": "poliklinika beograd",
        "ab_variant": "A"
    },
    {
        "company": "Poliklinika Medico",
        "url": "https://poliklinika-medico.rs",
        "role": "Privatna poliklinika i laboratorijska dijagnostika",
        "query": "poliklinika beograd",
        "ab_variant": "B"
    },
    {
        "company": "Event Centar Glamur",
        "url": "https://glamur.rs",
        "role": "Svečana sala i organizacija venčanja i proslava",
        "query": "sala za svadbe beograd",
        "ab_variant": "A"
    },
    {
        "company": "Event Centar Glamur",
        "url": "https://glamur.rs",
        "role": "Svečana sala i organizacija venčanja i proslava",
        "query": "sala za svadbe beograd",
        "ab_variant": "B"
    },
    {
        "company": "DrvoEnterijer",
        "url": "https://drvoenterijer.rs",
        "role": "Izrada kuhinja i plakara po meri Novi Sad",
        "query": "kuhinje po meri novi sad namestaj",
        "ab_variant": "A"
    },
    {
        "company": "DrvoEnterijer",
        "url": "https://drvoenterijer.rs",
        "role": "Izrada kuhinja i plakara po meri Novi Sad",
        "query": "kuhinje po meri novi sad namestaj",
        "ab_variant": "B"
    },
]

sender = {
    "full_name": "Ivan Bradić",
    "portfolio_url": "ivanbradic.vercel.app"
}

for i, tc in enumerate(test_cases, 1):
    subj, body = Personalizer.draft(tc, sender=sender)
    print(f"=== TEST CASE {i}: {tc['company']} [Variant {tc['ab_variant']}] ===")
    print("SUBJECT:", subj)
    print("BODY:")
    print(body)
    print("-" * 50)
