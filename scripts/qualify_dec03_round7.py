"""Qualify round 7 Dec 03 leads and append to scripts/pool_dec03.json."""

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
    ("Gala Medica Beograd", "https://galamedica.rs", "galamedica@gmail.com", "klinike", "Banovo brdo Beograd"),
    ("Ordinacija dr Biljana Živaljević", "https://drzivaljevic.com", "biljanazivaljevic@gmail.com", "klinike", "Vračar Beograd"),
    ("Ginekološka ordinacija Raović", "https://raovic.rs", "ordinacijaraovic@gmail.com", "klinike", "Vračar Beograd"),
    ("Palmotićeva NBGD", "https://palmoticevanbgd.com", "ordinacija@palmoticevanbgd.com", "klinike", "Novi Beograd"),
    ("Ginekološka ordinacija Ejlejtija", "https://ordinacijaejlejtija.com", "beofemina@gmail.com", "klinike", "Novi Sad"),
    ("Dr Ilić Femma Health", "https://drilic.rs", "ordinacijadrilic@gmail.com", "klinike", "Novi Sad"),
    ("Poliklinika Poligin", "https://poliklinikapoligin.rs", "info@poliklinikapoligin.rs", "klinike", "Niš"),
    ("Ginekološka ordinacija etRA", "https://ginekologijaetra.rs", "info@ginekologijaetra.rs", "klinike", "Niš"),
    ("Medica Centar Niš", "https://medicacentar.info", "ivanbubanovic@yahoo.com", "klinike", "Niš"),
    ("Pedijatrijska ordinacija Cvetić", "https://cveticordinacija.rs", "cvetic.ordinacija@gmail.com", "klinike", "Vračar Beograd"),
    ("Pedijatrijska ordinacija Dr&Dr", "https://pedijatrijska-ordinacija.rs", "pedijatrijskaordinacija@outlook.com", "klinike", "Palilula Beograd"),
    ("Ordinacija Mali svet", "https://poms.rs", "ordinacija@poms.rs", "klinike", "Zvezdara Beograd"),
    ("Dar Medica", "https://darmedica.rs", "darmedica.ped@gmail.com", "klinike", "Novi Beograd"),
    ("Vaša Mala Klinika", "https://vasamalaklinika.rs", "vmkkontakt@gmail.com", "klinike", "Novi Beograd"),
    ("Pedijatrijska ordinacija Bambi", "https://ordinacijabambi.rs", "ordinacija.bambi@gmail.com", "klinike", "Novi Sad"),
    ("Academia Pediatrica", "https://academiapediatrica.rs", "ordinacija@academiapediatrica.rs", "klinike", "Novi Sad"),
    ("Pedijatrijska ordinacija Dr Vukoje", "https://pedijatrijavukoje.rs", "ordinacija.vukoje@gmail.com", "klinike", "Novi Sad"),
    ("Ordinacija Prof. dr Privrodski", "https://privrodski.rs", "ordinacija.privrodski@gmail.com", "klinike", "Novi Sad"),
    ("Pedijatrijska ordinacija Dr Šarac", "https://sarac.rs", "pedijatar.drsarac@gmail.com", "klinike", "Novi Sad"),
    ("Cedrus Furniture", "https://namestaj-po-meri-novi-sad.com", "info@namestaj-po-meri-novi-sad.com", "kuhinje", "Novi Sad"),
    ("NSWood", "https://nswood.rs", "nswoodco@gmail.com", "kuhinje", "Novi Sad"),
    ("Simoniks DOO", "https://simoniks.com", "simoniks23@gmail.com", "kuhinje", "Subotica"),
    ("Pametan Prostor", "https://pametanprostor.rs", "kontakt@pametanprostor.rs", "kuhinje", "Pančevo"),
    ("BN dizajn", "https://bndizajn.rs", "office@bndizajn.rs", "kuhinje", "Pančevo"),
    ("Akcent Nameštaj", "https://akcent.rs", "akcentnamestaj@gmail.com", "kuhinje", "Pančevo"),
    ("Zoki Nameštaj", "https://zokinamestaj.rs", "zoki@zokinamestaj.rs", "kuhinje", "Pančevo"),
    ("Enterijer Massiv", "https://massiv.rs", "massiventerijer@gmail.com", "kuhinje", "Pančevo"),
    ("Events centar Anđela", "https://andjela-events.rs", "eventscentarandjela@gmail.com", "eventi", "Šabac"),
    ("Hotel & Spa Euforia", "https://euforia.rs", "info@euforia.rs", "eventi", "Šabac"),
    ("Eventland Novi Sad", "https://eventland.org", "office@eventland.org", "eventi", "Novi Sad"),
    ("Bit Events Novi Sad", "https://bitevents.rs", "office@bitevents.rs", "eventi", "Novi Sad"),
    ("Salaš Isailovi", "https://salas-isailovi.rs", "salas.isailovi@gmail.com", "eventi", "Sremska Mitrovica"),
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
