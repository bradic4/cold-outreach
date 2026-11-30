import html
import re


class Personalizer:
    @staticmethod
    def detect_language(row: dict) -> str:
        """Infer target language ('sr' or 'en') from row, url, or domain TLD."""
        explicit = (row.get("language") or row.get("lang") or "").lower()
        if explicit in ("sr", "bs", "hr", "srb", "balkan"):
            return "sr"
        if explicit in ("en", "eng"):
            return "en"
        query = str(row.get("query") or "").lower()
        if any(w in query for w in ("srbij", "beograd", "novi sad", "nis", "zlatibor", "stanov", "kuc", "ordinacij", "hirurgij", "apartman", "divcibare", "tara", "kopaonik", "smestaj", "smeštaj", "banja", "vrnjacka", "sokobanja", "sabac", "valjevo", "kragujevac", "subotica", "pancevo", "zrenjanin", "kraljevo", "uzice", "stara planina", "srebrno", "sombor", "cacak", "jagodina", "leskovac", "pozarevac", "krusevac", "kruševac", "poliklinik", "svadb", "proslav", "zajecar", "vranje", "pirot", "sremska", "ruma", "kikinda", "bor", "kuhinj", "namestaj")):
            return "sr"
        url = (row.get("url") or "").lower()
        domain = url.split("//")[-1].split("/")[0].replace("www.", "")
        tld = domain.split(".")[-1]
        if tld in ("rs", "ba", "me", "hr", "srb", "si", "mk"):
            return "sr"
        return "en"

    @staticmethod
    def infer_business_type(row: dict, lang: str = "en") -> str:
        """Infer business category for the copy."""
        text = " ".join([
            str(row.get("company_name") or ""),
            str(row.get("company") or ""),
            str(row.get("url") or ""),
            str(row.get("query") or ""),
            str(row.get("role") or ""),
        ]).lower()

        if any(w in text for w in ("auto servis", "autoservis", "mehanic", "vulkanizer", "auto repair", "garage")):
            return "auto servisa i radionica" if lang == "sr" else "auto repair workshops"
        if any(w in text for w in ("knjigovod", "racunovod", "bilans", "accountant", "accounting")):
            return "knjigovodstvenih i računovodstvenih agencija" if lang == "sr" else "accounting firms"
        if any(w in text for w in ("namestaj", "kuhinj", "kitchen", "joinery", "furniture", "woodcraft", "carpentry", "wardrobe", "cabinet")):
            return "firmi za izradu nameštaja po meri" if lang == "sr" else "bespoke kitchen and joinery companies"
        if any(w in text for w in ("stamparij", "print", "štamp")):
            return "štamparija i grafičkih studija" if lang == "sr" else "printing and graphics studios"
        if any(w in text for w in ("stolarij", "pvc", "alu stolarij", "window", "conservator", "glazing", "doors")):
            return "firmi za proizvodnju i ugradnju stolarije" if lang == "sr" else "window and door specialists"
        if any(w in text for w in ("architect", "arhitekt", "enterijer", "interior", "dizajn enterijera")):
            return "arhitektonskih i dizajnerskih studija" if lang == "sr" else "architecture and interior design studios"
        if any(w in text for w in ("solicitor", "lawyer", "attorney", "law", "advokat", "pravn")):
            return "advokatskih kancelarija" if lang == "sr" else "law firms"
        if any(w in text for w in ("hotel", "resort", "smestaj", "smeštaj", "prenocist", "apartman", "vila", "wellness", "spa", "apartmani", "accommodation")):
            return "hotela i smeštajnih objekata" if lang == "sr" else "hotels and accommodation"
        if any(w in text for w in ("event", "proslav", "sala", "svadb", "wedding", "venue", "proslave")):
            return "event centara i sala za proslave" if lang == "sr" else "event centers and celebration venues"
        if any(w in text for w in ("nekretnin", "estate", "property", "stanov", "real estate", "agencija za nekretnine", "novogradn")):
            return "agencija za nekretnine i investitora" if lang == "sr" else "estate agencies"
        if any(w in text for w in ("montazn", "brvnar", "kuce", "gradjev", "drvenekuce", "home builder", "construction", "renovation", "roofing")):
            return "proizvođača i graditelja kuća" if lang == "sr" else "home builders and specialist contractors"
        if any(w in text for w in ("dental", "dentist", "stomatolog", "klinik", "clinic", "ordinacij", "hirurg", "estetsk", "medic")):
            return "privatnih klinika i ordinacija" if lang == "sr" else "private clinics"
        return "uslužnih firmi" if lang == "sr" else "service businesses"

    @staticmethod
    def finding(row: dict, lang: str = "en") -> tuple[str, str, str]:
        """Return (subject_finding, cause_description, fix_sentence)."""
        lcp_ms = float(row.get("lcp_ms") or 0)
        sec = round(lcp_ms / 1000, 1) if lcp_ms > 0 else 5.2
        sec_str = f"{sec:.1f}"
        sec_str_sr = sec_str.replace(".", ",")

        primary = row.get("primary_issue") or ""
        savings_kb = float(row.get("estimated_savings_kb") or row.get("transfer_kb") or 1600)
        savings_mb = round(savings_kb / 1024, 1)
        savings_mb_str = f"{savings_mb:.1f}"
        savings_mb_sr = savings_mb_str.replace(".", ",")

        if primary == "image_delivery" or float(row.get("images") or 0) >= 15:
            if lang == "sr":
                return (
                    f"sajt se na telefonu učitava {sec_str_sr} sekundi",
                    f"neoptimizovanih slika (oko {savings_mb_sr} MB nepotrebnog tereta)",
                    "Kompresija tih slika i prelazak na modernije formate bi najverovatnije spustili učitavanje ispod 3 sekunde.",
                )
            return (
                f"homepage takes about {sec_str}s on mobile",
                f"an uncompressed {savings_mb_str} MB of image weight",
                "Compressing those images and serving modern formats would likely bring it under 3 seconds.",
            )

        if primary == "render_blocking":
            if lang == "sr":
                return (
                    f"skripte usporavaju prikaz na telefonu ({sec_str_sr}s)",
                    "skripti i stilova koji blokiraju početno renderovanje ekrana",
                    "Odlaganje tih skripti i optimizacija učitavanja bi najverovatnije spustili učitavanje ispod 3 sekunde.",
                )
            return (
                f"scripts delay mobile display ({sec_str}s)",
                "render-blocking scripts and styles that delay the initial display",
                "Deferring non-critical scripts and streamlining CSS would likely bring it under 3 seconds.",
            )

        if primary == "unused_javascript":
            if lang == "sr":
                return (
                    f"skripte usporavaju mobilni prikaz ({sec_str_sr}s)",
                    "koda i eksternih skripti koje se nepotrebno učitavaju pre nego što je stranica spremna",
                    "Odlaganje tih skripti i njihovo učitavanje po potrebi bi najverovatnije spustilo učitavanje ispod 3 sekunde.",
                )
            return (
                f"scripts delay mobile usability ({sec_str}s)",
                "unused JavaScript and third-party scripts loading before the page is usable",
                "Deferring those scripts and loading them only when needed would likely bring it under 3 seconds.",
            )

        # Fallback based on overall heavy transfer
        if lang == "sr":
            return (
                f"sajt se na telefonu učitava {sec_str_sr} sekundi",
                f"velike težine stranice (oko {savings_mb_sr} MB) koja usporava telefon",
                "Optimizacija najtežih resursa i keširanja bi najverovatnije spustila učitavanje ispod 3 sekunde.",
            )
        return (
            f"homepage takes about {sec_str}s on mobile",
            f"heavy page assets ({savings_mb_str} MB) delaying mobile rendering",
            "Compressing the heaviest assets and tuning browser caching would likely bring it under 3 seconds.",
        )

    @staticmethod
    def sender_missing(sender):
        """Return the config keys that must be set before any email is sent."""
        required = ("full_name", "portfolio_url", "proof_result")
        return [key for key in required if not (sender.get(key) or "").strip()]

    @staticmethod
    def signature(sender, lang: str = "en"):
        lines = []
        if lang == "sr":
            lines.append("Srdačan pozdrav,")
            lines.append(sender["full_name"])
            lines.append("Konsultant za web rešenja i automatizaciju")
        else:
            lines.append("Best regards,")
            lines.append(sender["full_name"])
            lines.append("Web Performance & Process Automation Consultant")
        portfolio = sender.get("portfolio_url", "").strip().replace("https://", "").replace("http://", "").rstrip("/")
        if portfolio:
            lines.append(portfolio)
        return "\n".join(lines)

    @classmethod
    def draft(cls, row, sender=None):
        if sender is None:
            try:
                from config import get_outreach_sender_config
            except ImportError:
                from src.config import get_outreach_sender_config
            sender = get_outreach_sender_config()

        company = html.unescape(
            row.get("company_name")
            or row.get("company")
            or row.get("url", "").split("//")[-1].split("/")[0].replace("www.", "")
        )
        url = row.get("url", "")
        domain = url.split("//")[-1].split("/")[0].replace("www.", "") or company
        first_name = (row.get("first_name") or "").strip()
        generic_first_names = {
            "stanovi", "stan", "nekretnine", "agencija", "prodaja", "izdavanje",
            "office", "info", "kontakt", "upit", "podrska", "admin", "mail", "posao",
            "novisad", "beograd", "nis", "kragujevac", "subotica", "mostar"
        }
        if (
            len(first_name) <= 1
            or first_name.lower() == company.lower()
            or "doo" in first_name.lower()
            or first_name.lower() in generic_first_names
            or any(
                company.lower().startswith(first_name.lower() + sfx)
                for sfx in (" nekretnine", " doo", " d.o.o.", " agency", " ltd")
            )
        ):
            first_name = ""

        lang = cls.detect_language(row)
        finding_subj, cause, fix = cls.finding(row, lang=lang)
        biz_type = cls.infer_business_type(row, lang=lang)

        lcp_ms = float(row.get("lcp_ms") or 0)
        sec = round(lcp_ms / 1000, 1) if lcp_ms > 0 else 5.2
        sec_str = f"{sec:.1f}"
        sec_str_sr = sec_str.replace(".", ",")

        if lang == "sr":
            # Formal B2B address
            greeting = "Poštovani,"

            ab_variant = (row.get("ab_variant") or "").upper().strip()
            if ab_variant not in ("A", "B"):
                key = str(row.get("email") or row.get("url") or "")
                ab_variant = "A" if (sum(ord(c) for c in key) % 2 == 0) else "B"

            # Determine business category indicators (check both Latin with and without diacritics)
            is_clinic = any(w in biz_type for w in ("klinik", "ordinacij", "dental", "stomatolog", "hirurg", "medic", "bolnic", "zdravlj"))
            is_venue = any(w in biz_type for w in ("event", "proslav", "sala", "svadb", "restoran", "ugostitelj"))
            is_furniture = any(w in biz_type for w in ("nameštaj", "namestaj", "kuhinj", "stolarij", "enterijer", "woodcraft", "joinery", "plakar", "mebl"))
            is_studio = any(w in biz_type for w in ("studij", "dizajn", "arhitekt"))

            if ab_variant == "A":
                # Grana A: Optimizacija veb-sajta i mobilnih konverzija (poslovni nivo)
                subject = f"Kratka analiza korisničkog iskustva na mobilnim uređajima – {company}"

                if is_clinic:
                    target_entity = "Vaše ustanove"
                elif is_venue:
                    target_entity = "Vašeg objekta"
                elif is_studio:
                    target_entity = "Vašeg studija"
                else:
                    target_entity = "Vaše firme"

                p1 = (
                    f"Pregledao sam veb-prezentaciju {target_entity} sa mobilnog uređaja i uočio nekoliko tehničkih faktora "
                    "koji utiču na brzinu učitavanja i lakoću stupanja u kontakt sa novim klijentima."
                )
                p2 = (
                    "Kako preko 70% poseta u Vašoj delatnosti danas dolazi sa telefona, stabilnost i brzina mobilnog prikaza "
                    "direktno utiču na odluku posetioca da li će ostati na sajtu ili potražiti drugu opciju."
                )
                p3 = (
                    "Kao inženjer usmeren na performanse i konverzije veb-sajtova, pripremio sam sažet, neobavezujući izveštaj "
                    "sa tri prioritetne tačke čijim bi se prilagođavanjem značajno unapredio odziv sajta i povećao broj dolaznih upita.\n\n"
                    "Da li biste želeli da Vam prosledim analizu na uvid?"
                )
                paragraphs = [greeting, p1, p2, p3, cls.signature(sender, lang="sr")]

            else:
                # Grana B: 24/7 Digitalni Asistent & Automatizacija Upita (prilagođeno niši)
                if is_clinic:
                    subject = f"Upit u vezi sa automatizacijom prijema pacijenata – {company}"
                    p1 = "Obraćam Vam se povodom analize digitalnog prijema pacijenata na sajtu Vaše ustanove."
                    p2 = (
                        "U privatnoj praksi značajan procenat poseta dešava se u večernjim časovima i tokom vikenda, kada recepcija ne radi. "
                        "Ukoliko pacijent u tom trenutku ne dobije brzu informaciju o traženom pregledu i mogućnosti zakazivanja, "
                        "najčešće se opredeljuje za ustanovu koja mu odmah pruži odgovor."
                    )
                    p3 = (
                        "Razvijam interaktivne digitalne asistente za medicinske ustanove (integrisane na sajtu i WhatsApp platformi) "
                        "koji 24/7 odgovaraju na upite pacijenata, pružaju preliminarne informacije o uslugama i omogućavaju direktno evidentiranje zahteva za termin.\n\n"
                        "Pripremio sam kratak video-prikaz (trajanja oko dva minuta) koji demonstrira rad ovog sistema na primeru privatne specijalističke prakse.\n\n"
                        "Ukoliko smatrate da bi ovo moglo doprineti efikasnosti Vašeg prijema i rasterećenju osoblja, rado bih Vam prosledio materijal na uvid."
                    )
                elif is_venue:
                    subject = f"Predlog za unapređenje obrade upita za proslave – {company}"
                    p1 = (
                        "Prilikom planiranja venčanja i poslovnih događaja, brzina prvog odgovora na upit često predstavlja ključni faktor "
                        "pri donošenju odluke o izboru prostora. Kada klijenti pošalju upit van radnog vremena menadžmenta, "
                        "svako čekanje na povratnu informaciju povećava rizik od prelaska kod konkurencije."
                    )
                    p2 = (
                        "Za potrebe svečanih sala i event centara implementiram automatizovane asistente za rezervacije "
                        "koji posetiocima sajta u realnom vremenu prezentuju kapacitete i okvirne opcije menija, te odmah zakazuju termin za lični obilazak objekta. "
                        "Time se menadžment rasterećuje ponavljajućih telefonskih upita, a klijent odmah dobija profesionalnu uslugu."
                    )
                    p3 = "Da li biste bili otvoreni da Vam prosledim kratak, neobavezujući video-prikaz kako ovaj sistem funkcioniše u praksi?"
                elif is_furniture:
                    subject = f"Sistem za kvalifikaciju kupaca i brže formiranje ponuda – {company}"
                    p1 = (
                        "U industriji opremanja enterijera i izrade nameštaja po meri, jedan od najvećih operativnih izazova jeste vreme "
                        "utrošeno na komunikaciju sa neadekvatno informisanim kupcima i ručnu izradu preliminarnih kalkulacija za projekte bez definisanog budžeta."
                    )
                    p2 = (
                        "Za proizvođače nameštaja po meri razvijam digitalne konfiguratore upita. "
                        "Rešenje omogućava posetiocu sajta da u nekoliko koraka precizira vrstu nameštaja, okvirne dimenzije i željene materijale, "
                        "pri čemu Vaš tim dobija strukturisan i već kvalifikovan upit sa kontakt podacima."
                    )
                    p3 = (
                        "Ukoliko želite, mogu Vam proslediti kratak primer funkcionalnog modela konfiguratora koji možete pogledati za dva minuta.\n\n"
                        "Da li bi Vam odgovaralo da Vam pošaljem link?"
                    )
                else:
                    subject = f"Predlog za automatizaciju obrade upita klijenata – {company}"
                    p1 = (
                        "Pregledao sam veb-prezentaciju Vaše firme i primetio da posetioci van radnog vremena "
                        "nemaju način da odmah dobiju odgovore na osnovna pitanja i zakažu konsultacije ili sastanak."
                    )
                    p2 = (
                        "Razvijam automatizovana rešenja i digitalne asistente koji u realnom vremenu komuniciraju sa posetiocima, "
                        "kvalifikuju njihove zahteve i automatski prosleđuju kontakt podatke i zahteve Vašem timu."
                    )
                    p3 = (
                        "Mogu Vam proslediti kratak dvominutni prikaz kako ovaj sistem funkcioniše u praksi i kako pomaže u privlačenju novih klijenata.\n\n"
                        "Da li biste želeli da pogledate materijal?"
                    )

                paragraphs = [greeting, p1, p2, p3, cls.signature(sender, lang="sr")]
        else:
            greeting = f"Hi {first_name}," if first_name else "Hi,"

            ab_variant = (row.get("ab_variant") or "").upper().strip()
            if ab_variant not in ("A", "B"):
                key = str(row.get("email") or row.get("url") or "")
                ab_variant = "A" if (sum(ord(c) for c in key) % 2 == 0) else "B"

            if ab_variant == "A":
                subject = f"Quick question about {company}'s website"
            else:
                subject = "Quick suggestion for your website"

            p1 = (
                "I had a look at your company's website and noticed a few things that could be improved, "
                "especially when potential clients open it on their mobile phone."
            )
            p2 = (
                f"For {biz_type}, the website is usually the first point of contact with a future client. "
                "That's why it's important that it quickly showcases your work and services and makes it effortless for visitors to get in touch."
            )
            p3 = (
                "I specialize in website optimization and have a few specific ideas on how you could improve the mobile experience and increase enquiries.\n\n"
                "I can send over a short free breakdown with the 3 things I'd change first.\n\n"
                "Would you like to take a look at it?"
            )
            paragraphs = [greeting, p1, p2, p3, cls.signature(sender, lang="en")]

        return subject, "\n\n".join(paragraphs)

