"""Qualify round 11 Dec 03 leads and append to scripts/pool_dec03.json."""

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
    ("Stomatološka ordinacija Dr Sonja Ćuk Mušicki", "https://drsonja.rs", "ordinacija@drsonja.rs", "klinike", "Novi Sad"),
    ("City Dental Centar Novi Sad", "https://citydental.rs", "dr.gordana.sekulic@gmail.com", "klinike", "Novi Sad"),
    ("Dr Kalem Stomatolog", "https://drkalem.rs", "ordinacija@drkalem.rs", "klinike", "Novi Sad"),
    ("Ordinacija Dr Tatjana Petričević", "https://stomatologpetricevic.com", "ordinacija.drpetricevic@gmail.com", "klinike", "Novi Sad"),
    ("Moj Stolar Novi Sad", "https://mojstolar.rs", "office@mojstolar.rs", "kuhinje", "Novi Sad"),
    ("SjajLux Novi Sad", "https://sjajlux.rs", "kontakt@sjajlux.rs", "kuhinje", "Novi Sad"),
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
