"""Qualify round 3 Dec 03 leads and append to scripts/pool_dec03.json."""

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
    ("Poliklinika Beograd", "https://poliklinika-beograd.com", "poliklinikabeograd@gmail.com", "klinike", "Novi Beograd"),
    ("Poliklinika Safe Beograd", "https://poliklinika-beograd.rs", "info@poliklinika-beograd.rs", "klinike", "Zvezdara Beograd"),
    ("MC Poliklinika Novi Sad", "https://mcpoliklinika.com", "mcpoliklinikazoricic@gmail.com", "klinike", "Novi Sad"),
    ("Poliklinika GOG", "https://poliklinikagog.rs", "poliklinika.gogss@gmail.com", "klinike", "Novi Sad"),
    ("Dental SPA centar Niš", "https://dentalspa.co.rs", "office@dentalspa.co.rs", "klinike", "Niš"),
    ("Dental Studio Aleksandar Niš", "https://dentalstudioaleksandar.rs", "dentalstudioaleksandar@gmail.com", "klinike", "Niš"),
    ("Stomatološka ordinacija Vilindent", "https://vilindent.rs", "jelena.vilindent@gmail.com", "klinike", "Niš"),
    ("Perla Event Hall", "https://perlahall.com", "info@perlahall.com", "eventi", "Novi Beograd"),
    ("Diamond Garden", "https://diamondgarden.rs", "office@diamondgarden.rs", "eventi", "Beograd"),
    ("Epic Event Center", "https://epicevents.rs", "proeventteambg@gmail.com", "eventi", "Beograd"),
    ("Event Centar S", "https://eventcentars.rs", "kontakt@eventcentars.rs", "eventi", "Zemun Beograd"),
    ("Wedding Gilles", "https://restoran-za-svadbe.rs", "wedding.gilles@gmail.com", "eventi", "Beograd"),
    ("Svečana sala Nera", "https://salazasvadbu.rs", "nerabeograd@gmail.com", "eventi", "Beograd"),
    ("Svadbeni salon Javor", "https://salezasvadbebeograd.com", "svadbenisalonjavor@gmail.com", "eventi", "Borča Beograd"),
    ("Nameštaj po meri Novi Sad", "https://namestajpomeri-novisad.rs", "kontakt@namestajpomeri-novisad.rs", "kuhinje", "Novi Sad"),
    ("Kuhinje po Meri", "https://kuhinjepomeri.rs", "info@kuhinjepomeri.rs", "kuhinje", "Srbija"),
    ("Family Medica", "https://familymedica.rs", "office@familymedica.rs", "klinike", "Beograd"),
    ("Poliklinika Selecta", "https://poliklinikaselecta.rs", "selecta.ns@gmail.com", "klinike", "Novi Sad"),
    ("Centar savremene medicine", "https://centarsm.rs", "info@centarsm.rs", "klinike", "Beograd"),
    ("Poliklinika dr Nikolić", "https://ordinacijanikolic.rs", "ordinacijanikolic@yahoo.com", "klinike", "Novi Sad"),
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
