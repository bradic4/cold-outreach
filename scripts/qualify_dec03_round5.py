"""Qualify round 5 Dec 03 leads and append to scripts/pool_dec03.json."""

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
    ("Specijalistička oftalmološka ordinacija P&L", "https://ordinacijapl.rs", "info@ordinacijapl.rs", "klinike", "Novi Beograd"),
    ("Oftalmološka ordinacija dr Aleksandar Gaković", "https://aleksandargakovic.rs", "gakovic.info@gmail.com", "klinike", "Beograd"),
    ("Centar Dr Dina Klevernić", "https://drdina.rs", "drdinaklevernic@gmail.com", "klinike", "Beograd"),
    ("Balkan Eye Hospital", "https://balkaneyehospital.rs", "balkaneyecenter@gmail.com", "klinike", "Beograd"),
    ("BT očna klinika", "https://btocnicentar.rs", "office@btocnicentar.rs", "klinike", "Novi Sad"),
    ("Očna kuća Axis Visualis", "https://axisvisualis.rs", "axisvisualis@gmail.com", "klinike", "Novi Sad"),
    ("Očni centar Bjelica", "https://ocnicentarbjelica.rs", "info@ocnicentarbjelica.rs", "klinike", "Novi Sad"),
    ("Pro Fizio", "https://profizio.rs", "office@profizio.rs", "klinike", "Beograd"),
    ("Focus Fizikal", "https://fizikalnaterapija-beograd.com", "info@ffb.rs", "klinike", "Vračar Beograd"),
    ("SMA Clinic", "https://smaclinic.com", "smaklinikabeograd@gmail.com", "klinike", "Beograd"),
    ("Ambulanta Nika", "https://nika.rs", "ambulanta@nika.rs", "klinike", "Palilula Beograd"),
    ("Ambulanta Petričević", "https://ambulantapetricevic.rs", "ambulantapetricevic@gmail.com", "klinike", "Novi Sad"),
    ("ST Medicina", "https://stmedicina.co.rs", "office@stmedicina.co.rs", "klinike", "Novi Sad"),
    ("Imprese DOO", "https://imprese.rs", "imprese.rs@gmail.com", "kuhinje", "Zemun Beograd"),
    ("Stolarija Jerosimić", "https://stolarijajerosimic.rs", "office@stolarijajerosimic.rs", "kuhinje", "Pančevo"),
    ("AndreaVD", "https://namestaj-po-meri-beograd.com", "namestajandreavd@gmail.com", "kuhinje", "Zemun Beograd"),
    ("Protić-Co DOO", "https://proticco.com", "kuhinjeprotic@gmail.com", "kuhinje", "Zemun Beograd"),
    ("PELE Prostor za proslave", "https://pele.rs", "info@pele.rs", "eventi", "Novi Beograd"),
    ("Exclusive Holl & Stage", "https://exclusiveholl.com", "info@exclusiveholl.com", "eventi", "Krnjača Beograd"),
    ("Event Group Beograd", "https://event-centar.rs", "office@event-center.rs", "eventi", "Beograd"),
    ("DIVA Event Hall", "https://divaevent.rs", "info@divaevent.rs", "eventi", "Batajnica Beograd"),
    ("Staro Burence Zemun", "https://staroburence.co.rs", "kovija85@gmail.com", "eventi", "Zemun Beograd"),
    ("Stomatološka ordinacija Dr Rakić", "https://drrakic.co.rs", "ordinacijadrrakic@gmail.com", "klinike", "Kragujevac"),
    ("Dental & Aesthetic Centar Stoma", "https://stomaordinacija.rs", "info@stomaordinacija.rs", "klinike", "Kragujevac"),
    ("Stomatološka ordinacija Dr Dejan Stanišić", "https://drdejanstanisic.co.rs", "ordinacijadrstanisic@gmail.com", "klinike", "Kragujevac"),
    ("Stomatološka ordinacija dr Marija Simić", "https://drmarijasimic.in.rs", "orddrmarijasimic@gmail.com", "klinike", "Kragujevac"),
    ("Central Dental & Aesthetics", "https://centraldental.rs", "centraldental.su@gmail.com", "klinike", "Subotica"),
    ("Ortodent Čačak", "https://ortodentcacak.rs", "info@ortodentcacak.rs", "klinike", "Čačak"),
    ("AS Dental Clinic Čačak", "https://asdental.rs", "as.dental.cacak@gmail.com", "klinike", "Čačak"),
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
