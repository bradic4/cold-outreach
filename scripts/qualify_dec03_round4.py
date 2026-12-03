"""Qualify round 4 Dec 03 leads and append to scripts/pool_dec03.json."""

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
    ("Melmark Nameštaj", "https://melmark.rs", "office@melmark.rs", "kuhinje", "Niš"),
    ("Sofix Nameštaj po meri", "https://namestaj-po-meri-nis.rs", "sofixnis@gmail.com", "kuhinje", "Niš"),
    ("Tesa Kuhinje", "https://tesa.rs", "godnics@tesa.rs", "kuhinje", "Subotica"),
    ("Nameštaj Po Meri Peđa", "https://izradanamestajapomeri.com", "pedjanamestajpomeri@gmail.com", "kuhinje", "Beograd"),
    ("Linea Milanović", "https://lineamilanovic.com", "sales@lineamilanovic.com", "kuhinje", "Zvezdara Beograd"),
    ("Poliklinika Kragujmedic", "https://kragujmedic.rs", "kragujmedic@gmail.com", "klinike", "Kragujevac"),
    ("Poliklinika Human", "https://poliklinikahuman.rs", "info@poliklinikahuman.rs", "klinike", "Niš"),
    ("Poliklinika Hipokrat Group", "https://hipokratgroup.rs", "office@hipokratgroup.rs", "klinike", "Niš"),
    ("Poliklinika Zenit", "https://poliklinikazenit.com", "zenitpoliklinika@gmail.com", "klinike", "Niš"),
    ("Kuća Zdravlja Subotica", "https://kucazdravlja.rs", "info@kucazdravlja.rs", "klinike", "Subotica"),
    ("Svečana sala Exclusive NS", "https://exclusivens.com", "najlepsevencanjens@gmail.com", "eventi", "Novi Sad"),
    ("Villa Palace Novi Sad", "https://villapalace.org", "villapalacenovisad@gmail.com", "eventi", "Novi Sad"),
    ("Svečana sala Kristal Veternik", "https://kristal-veternik.rs", "petrolgas2005@gmail.com", "eventi", "Veternik Novi Sad"),
    ("Restoran Kurjak Futog", "https://restorankurjak.rs", "kurjak0@gmail.com", "eventi", "Futog"),
    ("Hotel Vidikovac Niš", "https://hotelvidikovac.rs", "vidikovac.nis@gmail.com", "eventi", "Niš"),
    ("Svečana sala Simonida", "https://salasimonida.rs", "salasimonida@gmail.com", "eventi", "Kragujevac"),
    ("Svečana sala Fontana", "https://salafontana.rs", "salafontana18@gmail.com", "eventi", "Kragujevac"),
    ("Carski Dvori Kragujevac", "https://carskidvori.rs", "carskidvori@gmail.com", "eventi", "Kragujevac"),
    ("Taverna Faro Kragujevac", "https://tavernafarokragujevac.rs", "tavernafaro@gmail.com", "eventi", "Kragujevac"),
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
