"""Qualify round 10 Dec 03 leads and append to scripts/pool_dec03.json."""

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
    ("Median Ordinacija", "https://median.org.rs", "ordinacijamedian@gmail.com", "klinike", "Beograd"),
    ("Dr Milan Popović Psihijatrija", "https://epsihijatar.net", "info@epsihijatar.net", "klinike", "Zvezdara Beograd"),
    ("Ordinacija Prof. Dr Pejović", "https://ordinacijapejovic.rs", "kontakt@ordinacijapejovic.rs", "klinike", "Beograd"),
    ("Stomatološka ordinacija Vuković", "https://ordinacijavukovic.rs", "ordinacijavukovic@gmail.com", "klinike", "Voždovac Beograd"),
    ("Stomatološka ordinacija Cvejanović", "https://cvejanovic.rs", "scvejanovic@gmail.com", "klinike", "Voždovac Beograd"),
    ("Donna Dent Voždovac", "https://stomatologvozdovac.rs", "drnevenagolub@gmail.com", "klinike", "Voždovac Beograd"),
    ("Dream Dent Voždovac", "https://dreamdent.rs", "dreamdentstom@gmail.com", "klinike", "Voždovac Beograd"),
    ("Stomatološka ordinacija Zimonjić", "https://zimonjic.rs", "zimonjic.dr@gmail.com", "klinike", "Vračar Beograd"),
    ("Stomatološka ordinacija Pavlović", "https://pavlovicdental.rs", "drirena.pavlovic@gmail.com", "klinike", "Vračar Beograd"),
    ("Dental House Vračar", "https://dentalhousevracar.com", "dentalhouse.bg@gmail.com", "klinike", "Vračar Beograd"),
    ("Ordinacija Dr Strahinja Ilić", "https://strahinjailicdental.rs", "dr.strahinja.ilic@gmail.com", "klinike", "Vračar Beograd"),
    ("Incisivus Vračar", "https://incisivus.rs", "incisivus.stom@gmail.com", "klinike", "Vračar Beograd"),
    ("Dijamant Dent", "https://dijamantdent.com", "dijamantdent@gmail.com", "klinike", "Vračar Beograd"),
    ("Ordinacija Dr Neda Nikolić", "https://nedanikolic.rs", "drneda.nikolic@gmail.com", "klinike", "Zvezdara Beograd"),
    ("Dr Jelena Vukobratović", "https://vukobratovic.rs", "drjelenavukobratovic@gmail.com", "klinike", "Zvezdara Beograd"),
    ("Restoran Savski Kutak", "https://savskikutak.rs", "office@savskikutak.rs", "eventi", "Obrenovac"),
    ("Restoran NN Mitrović", "https://nnmitrovic.rs", "nnmitrovic2016@gmail.com", "eventi", "Mladenovac"),
    ("Svečana sala Tron", "https://tron-mladenovac.rs", "marijanatrifunovic86@gmail.com", "eventi", "Mladenovac"),
    ("Poliklinika Parović", "https://ordinacijaparovic.rs", "kontakt@ordinacijaparovic.rs", "klinike", "Pančevo"),
    ("Poliklinika Putnik", "https://poliklinikadrputnik.com", "office@poliklinikadrputnik.com", "klinike", "Pančevo"),
    ("Poliklinika MD dr Milutinović", "https://mdclinic.rs", "mdclinic@eunet.rs", "klinike", "Pančevo"),
    ("Poliklinika Radović", "https://poliklinikaradovic.rs", "info@poliklinikaradovic.rs", "klinike", "Zrenjanin"),
    ("Opšta bolnica Sveti Jovan", "https://sveti-jovan.com", "obsvetijovan@gmail.com", "klinike", "Zrenjanin"),
    ("Poliklinika Baltis", "https://baltispoliklinika.rs", "baltissombor@gmail.com", "klinike", "Sombor"),
    ("Poliklinika Consilium MP", "https://consilium.co.rs", "consiliummp@gmail.com", "klinike", "Sombor"),
    ("Opšta bolnica Vuković", "https://bolnicavukovic.rs", "info@bolnicavukovic.rs", "klinike", "Sombor"),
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
