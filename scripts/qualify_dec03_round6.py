"""Qualify round 6 Dec 03 leads and append to scripts/pool_dec03.json."""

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
    ("Klinika Dermatologika", "https://dermato-logika.com", "info@dermato-logika.com", "klinike", "Beograd"),
    ("Dermatološki centar Dr Borozan", "https://drborozan.com", "svetlana.borozan@gmail.com", "klinike", "Beograd"),
    ("Ordinacija LaDerma", "https://laderma.rs", "laderma@yahoo.com", "klinike", "Vračar Beograd"),
    ("Smart Clinic Dorćol", "https://smartclinic.rs", "office@smartclinic.rs", "klinike", "Beograd"),
    ("Ordinacija Dr Bojić", "https://drbojic.com", "drbojic1@gmail.com", "klinike", "Beograd"),
    ("Visage Estetika i Dermatologija", "https://visagedermatology.rs", "ordinacija@visagedermatology.rs", "klinike", "Novi Sad"),
    ("CosmoDerm Novi Sad", "https://cosmoderm.rs", "cosmoderm.rs@gmail.com", "klinike", "Novi Sad"),
    ("Poliklinika Nada Diva", "https://nadadiva.rs", "klinika@nadadiva.rs", "klinike", "Novi Sad"),
    ("Regena Poliklinika", "https://regena.rs", "office@regena.rs", "klinike", "Novi Sad"),
    ("Poliklinika Pekić", "https://poliklinika.rs", "novisad@poliklinika.rs", "klinike", "Novi Sad"),
    ("Puls Kardiološki Centar", "https://pulskardioloskicentar.rs", "info@pulskardioloskicentar.rs", "klinike", "Novi Beograd"),
    ("Ordinacija Inter-Kardio", "https://ordinacijainterkardio.rs", "office@ordinacijainterkardio.rs", "klinike", "Beograd"),
    ("Ordinacija dr Maja Nešović", "https://kardiologbeograd.rs", "zakazivanje@ordinacijanesovic.rs", "klinike", "Vračar Beograd"),
    ("Cardiointerna Beograd", "https://cardiointerna.rs", "ordcardiointerna@gmail.com", "klinike", "Beograd"),
    ("Poliklinika Cardios", "https://cardiosnovisad.rs", "cardiosnovisad@gmail.com", "klinike", "Novi Sad"),
    ("Ordinacija Dr Šljapić", "https://drsljapic.com", "ordinacijadrsljapic@gmail.com", "klinike", "Novi Sad"),
    ("Svečana sala Bečkerek", "https://svecanasalabeckerek.rs", "slobodan.lojpur@gmail.com", "eventi", "Zrenjanin"),
    ("Svečana sala Park Zrenjanin", "https://svecanasalapark.rs", "parksvecanasala@gmail.com", "eventi", "Zrenjanin"),
    ("Citadela 023 Zrenjanin", "https://citadela023.rs", "office@citadela023.rs", "eventi", "Zrenjanin"),
    ("Brod Bela Lađa Šabac", "https://belaladja.rs", "belaladja015@gmail.com", "eventi", "Šabac"),
    ("Sophora Salaši Subotica", "https://sophora.rs", "info@sophora.rs", "eventi", "Subotica"),
    ("Adriadent Zemun", "https://adriadent.rs", "ordinacija@adriadent.rs", "klinike", "Zemun"),
    ("Implant Centar Stojanović", "https://drstojanovic.co.rs", "ordinacija.stojanovic@gmail.com", "klinike", "Zemun"),
    ("Magic Dent Zemun", "https://magicdent.co.rs", "ordinacija@magicdent.co.rs", "klinike", "Zemun"),
    ("B Dental Zemun", "https://bdental.rs", "dentalbzemun@gmail.com", "klinike", "Zemun"),
    ("Neosmile Zemun", "https://neosmile.rs", "ordinacija.neosmile@gmail.com", "klinike", "Zemun"),
    ("Zdravi & Beli Zemun", "https://zdravibeli.com", "zdravibeli@gmail.com", "klinike", "Zemun"),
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
