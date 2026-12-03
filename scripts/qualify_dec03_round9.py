"""Qualify round 9 Dec 03 leads and append to scripts/pool_dec03.json."""

import json
import sys
from pathlib import Path
from urllib.parse import urlparse
import dns.resolver

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from outreach.mailer import verify_mailbox_smtp

CANDIDATES = [
    ("Urološki centar Beograd", "https://uroloskicentarbeograd.com", "info@ucbeograd.com", "klinike", "Novi Beograd"),
    ("Urološka ordinacija Durmitorska", "https://urologbeograd.rs", "durmitorska.urologija@gmail.com", "klinike", "Beograd"),
    ("Urološka ordinacija UROAS", "https://uroas.rs", "uroasurologija@gmail.com", "klinike", "Beograd"),
    ("Urolog Beograd", "https://urolog-beograd.rs", "info@urolog-beograd.rs", "klinike", "Beograd"),
    ("Atlas Klinika", "https://atlasklinika.com", "office@atlasklinika.rs", "klinike", "Beograd"),
    ("International Orthopedics Trifunović", "https://trifunovic-ortopedija.rs", "office@trifunovic-ortopedija.rs", "klinike", "Beograd"),
    ("Poliklinika Voždmedik", "https://vozdmedik.com", "vozdmedik@gmail.com", "klinike", "Voždovac Beograd"),
    ("Endopraxis Beograd", "https://endopraxis.rs", "endopraxis.rs@gmail.com", "klinike", "Beograd"),
    ("Ordinacija Dr Žutić", "https://drzutic.com", "kontakt@drzutic.com", "klinike", "Novi Beograd"),
    ("Stomatološka ordinacija Dr Rakić NS", "https://drrakic.com", "drjrakic@gmail.com", "klinike", "Novi Sad"),
    ("Stomatološka poliklinika Prof. Džolev", "https://dzolev.com", "poliklinika.dzolev@gmail.com", "klinike", "Novi Sad"),
    ("Ordinacija Belanović", "https://belanovicdental.rs", "belanovic.dental@gmail.com", "klinike", "Novi Sad"),
    ("Dental Centar Mirković", "https://dentalcentarmirkovic.com", "info@dentalcentarmirkovic.com", "klinike", "Novi Sad"),
    ("Maya Dental Office", "https://mayadental.rs", "maya.djordjevic@gmail.com", "klinike", "Novi Sad"),
    ("Ordinacija Dr Mladenović", "https://drmladenovic.com", "mladenovic.stom@gmail.com", "klinike", "Novi Sad"),
    ("Love House Event Hall", "https://lovehouse.rs", "info@lovehouse.rs", "eventi", "Zvezdara Beograd"),
    ("Restoran Zavičaj Zvezdara", "https://restoranzavicaj.rs", "info@zavicaj.rs", "eventi", "Zvezdara Beograd"),
    ("Poliklinika Hematologika", "https://hematologika.rs", "poliklinika.hematologika@gmail.com", "klinike", "Zemun"),
    ("Poliklinika Da Medika", "https://damedika.rs", "info@damedika.rs", "klinike", "Novi Beograd"),
]


def root_domain(url: str) -> str:
    host = urlparse(url).netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def main() -> None:
    history_path = ROOT / ".mp" / "sent_emails_history.txt"
    sent_history = set(
        line.strip().lower()
        for line in history_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        if line.strip()
    )

    pool_path = ROOT / "scripts" / "pool_dec03.json"
    pool = json.loads(pool_path.read_text(encoding="utf-8"))
    seen_emails = {item["email"].lower() for item in pool}
    seen_domains = {item.get("domain", root_domain(item["url"])).lower() for item in pool}

    added = 0
    for name, url, email, niche, city in CANDIDATES:
        em = email.strip().lower()
        dom = root_domain(url)
        if em in sent_history or dom in sent_history:
            print(f"SKIP (history): {em} / {dom}")
            continue
        if em in seen_emails or dom in seen_domains:
            print(f"SKIP (pool): {em} / {dom}")
            continue

        mail_domain = em.split("@", 1)[1]
        try:
            dns.resolver.resolve(mail_domain, "MX")
        except Exception as exc:
            print(f"FAIL (MX {mail_domain}): {em} -> {exc}")
            continue

        ok = verify_mailbox_smtp(em, "ivanbradic.biz@gmail.com")
        if not ok:
            print(f"FAIL (SMTP): {em}")
            continue

        pool.append(
            {
                "name": name,
                "url": url,
                "domain": dom,
                "email": em,
                "niche": niche,
                "city": city,
            }
        )
        seen_emails.add(em)
        seen_domains.add(dom)
        added += 1
        print(f"OK: {name} <{em}> [{niche}]")

    pool_path.write_text(json.dumps(pool, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nAdded {added} new leads. Total pool size: {len(pool)}")


if __name__ == "__main__":
    main()
