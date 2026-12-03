"""Qualify round 8 Dec 03 leads and append to scripts/pool_dec03.json."""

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
    ("Park Poliklinika Čačak", "https://parkpoliklinika.rs", "info@parkpoliklinika.rs", "klinike", "Čačak"),
    ("Poliklinika Žaklina Med", "https://poliklinikazaklinamed.rs", "poliklinikazaklinamed@gmail.com", "klinike", "Čačak"),
    ("L Medic Poliklinika", "https://lmedic.rs", "lmedicc2024@gmail.com", "klinike", "Čačak"),
    ("Poliklinika Materna", "https://materna.rs", "ordinacija@materna.rs", "klinike", "Čačak"),
    ("Poliklinika Arhimed", "https://poliklinika-arhimed.com", "ordinacija@poliklinika-arhimed.com", "klinike", "Čačak"),
    ("Poliklinika Artemida Medika", "https://artemida.rs", "office@artemida.rs", "klinike", "Užice"),
    ("Poliklinika Corona Užice", "https://corona-clinic.com", "office@corona-clinic.com", "klinike", "Užice"),
    ("Poliklinika Semper Medic", "https://sempermedic.com", "office@sempermedic.com", "klinike", "Užice"),
    ("Poliklinika MC Park Šabac", "https://mcpark.rs", "poliklinikamcpark@gmail.com", "klinike", "Šabac"),
    ("Poliklinika Jović Šabac", "https://poliklinikajovic.rs", "info@poliklinikajovic.rs", "klinike", "Šabac"),
    ("Ordinacija Medik B Šabac", "https://medikb.rs", "ordinacijamedicb@gmail.com", "klinike", "Šabac"),
    ("Poliklinika Dr Mirković Dialab", "https://dialab-drmirkovic.co.rs", "dialab-drmirkovic@gmail.com", "klinike", "Valjevo"),
    ("Restoran Bagdala Kruševac", "https://restoranbagdala.com", "office@restoranbagdala.com", "eventi", "Kruševac"),
    ("Lazarev dvor Kruševac", "https://lazarevdvor.rs", "office@lazarevdvor.rs", "eventi", "Kruševac"),
    ("Restoran Verige Kruševac", "https://verige.rs", "info@verige.rs", "eventi", "Kruševac"),
    ("Hill Hotel & Restoran", "https://hill-hotel.com", "office@hill-hotel.com", "eventi", "Jagodina"),
    ("Restoran R Club Jagodina", "https://restoranrclub.com", "restoranrclub@gmail.com", "eventi", "Jagodina"),
    ("Stomatološka ordinacija Dr Nenad Babić", "https://drnenadbabic.com", "dental@drnenadbabic.com", "klinike", "Pančevo"),
    ("Stomatološka klinika Osmeh", "https://osmeh.rs", "osmeh@sfp.rs", "klinike", "Pančevo"),
    ("Biodent Pančevo", "https://biodent.rs", "biodentpa013@gmail.com", "klinike", "Pančevo"),
    ("Nameštaj po meri Niš", "https://namestaj-po-meri.com", "aleksa@namestaj-po-meri.com", "kuhinje", "Niš"),
    ("Sodamo Kragujevac", "https://sodamo.com", "sodamo.kg@gmail.com", "kuhinje", "Kragujevac"),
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
