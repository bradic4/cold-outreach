import os
import sys
import json
import dns.resolver

sys.path.insert(0, "src")
from outreach.mailer import verify_mailbox_smtp

history_file = os.path.join(".mp", "sent_emails_history.txt")
sent_history = set()
if os.path.exists(history_file):
    with open(history_file, "r", encoding="utf-8") as hf:
        sent_history = {line.strip().lower() for line in hf if line.strip()}

raw_candidates = [
    # --- POLIKLINIKE I ORDINACIJE ---
    {
        "company": "Kuća Zdravlja Subotica",
        "url": "https://kucazdravlja.rs",
        "email": "info@kucazdravlja.rs",
        "role": "Poliklinika, laboratorija i specijalistička dijagnostika Subotica",
        "query": "poliklinika laboratorija dijagnostika subotica kuca zdravlja",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika NovaMed Subotica",
        "url": "https://novamed.rs",
        "email": "novamed.subotica@gmail.com",
        "role": "Specijalistički medicinski pregledi, pedijatrija i ginekologija Subotica",
        "query": "poliklinika pedijatrija ginekologija subotica novamed",
        "niche": "poliklinika"
    },
    {
        "company": "Magnet Medic System Kraljevo",
        "url": "https://magnetmedicsystem.rs",
        "email": "magnetmedicsystem@gmail.com",
        "role": "Dijagnostički centar za magnetnu rezonancu, skener i ultrazvuk Kraljevo",
        "query": "magnetna rezonanca dijagnostika kraljevo magnet medic system",
        "niche": "poliklinika"
    },
    {
        "company": "Moja Poliklinika Kruševac",
        "url": "https://mojalabks.rs",
        "email": "office@mojalabks.rs",
        "role": "Savremena poliklinika i laboratorijska dijagnostika Kruševac",
        "query": "poliklinika laboratorija pregledi krusevac moja poliklinika",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Kljajić Kruševac",
        "url": "http://poliklinikakljajic.com",
        "email": "poliklinikakljajic@gmail.com",
        "role": "Specijalistička poliklinika i ultrazvučna dijagnostika Kruševac",
        "query": "poliklinika specijalisticki pregledi krusevac kljajic",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika SISI Vranje",
        "url": "https://sisipoliklinika.rs",
        "email": "sisipoliklinika@gmail.com",
        "role": "Privatna poliklinika i savremena specijalistička dijagnostika Vranje",
        "query": "poliklinika pregledi dijagnostika vranje sisi",
        "niche": "poliklinika"
    },
    {
        "company": "Family Medica Vranje",
        "url": "https://familymedica.rs",
        "email": "office@familymedica.rs",
        "role": "Mreža poliklinika i laboratorijske dijagnostike Vranje",
        "query": "poliklinika laboratorija vranje family medica",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Deva Med Pirot",
        "url": "https://devamed.rs",
        "email": "groupdevamed@gmail.com",
        "role": "Specijalistička poliklinika i medicinska dijagnostika Pirot",
        "query": "poliklinika dijagnostika pirot deva med",
        "niche": "poliklinika"
    },
    {
        "company": "Dom zdravlja DCM Leskovac",
        "url": "https://domzdravljadcm.rs",
        "email": "dcmpult@gmail.com",
        "role": "Privatni dom zdravlja, laboratorija i specijalistički pregledi Leskovac",
        "query": "dom zdravlja poliklinika leskovac dcm",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Jović Šabac",
        "url": "https://poliklinikajovic.rs",
        "email": "info@poliklinikajovic.rs",
        "role": "Poliklinika, radiologija i estetska medicina Šabac",
        "query": "poliklinika radiologija sabac jovic",
        "niche": "poliklinika"
    },
    {
        "company": "Zdravlje Plus Šabac",
        "url": "https://zdravljeplus.rs",
        "email": "info@zdravljeplus.rs",
        "role": "Privatni dom zdravlja i laboratorija Šabac",
        "query": "dom zdravlja medicina rada laboratorija sabac zdravlje plus",
        "niche": "poliklinika"
    },
    {
        "company": "Specijalistička ordinacija InterMedicus Loznica",
        "url": "https://intermedicus.rs",
        "email": "intermedicusloznica@gmail.com",
        "role": "Internistička ordinacija, kardiologija i dijagnostika Loznica",
        "query": "internista kardiologija loznica intermedicus",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Artemida Užice",
        "url": "https://artemida.rs",
        "email": "office@artemida.rs",
        "role": "Specijalistička poliklinika i fizikalna medicina Užice",
        "query": "poliklinika dijagnostika uzice artemida",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Da Medika Beograd",
        "url": "https://damedika.rs",
        "email": "info@damedika.rs",
        "role": "Savremena poliklinika i dijagnostički pregledi Novi Beograd",
        "query": "poliklinika novi beograd da medika",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Radović Zrenjanin",
        "url": "https://poliklinikaradovic.rs",
        "email": "info@poliklinikaradovic.rs",
        "role": "Specijalistička poliklinika i interna medicina Zrenjanin",
        "query": "poliklinika zrenjanin radovic",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Grlica Novi Pazar",
        "url": "https://poliklinikagrlica.rs",
        "email": "office@poliklinikagrlica.rs",
        "role": "Poliklinika i laboratorijska dijagnostika Novi Pazar",
        "query": "poliklinika novi pazar grlica",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Ars Medica Beograd",
        "url": "https://arsmedica.rs",
        "email": "info@arsmedica.rs",
        "role": "Privatna poliklinika i savremeni specijalistički pregledi Beograd",
        "query": "poliklinika beograd ars medica",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Kragujmedic Kragujevac",
        "url": "https://kragujmedic.rs",
        "email": "kragujmedic@gmail.com",
        "role": "Privatna poliklinika i specijalistički medicinski pregledi Kragujevac",
        "query": "poliklinika kragujevac kragujmedic",
        "niche": "poliklinika"
    },
    {
        "company": "Park Poliklinika Čačak",
        "url": "https://parkpoliklinika.rs",
        "email": "info@parkpoliklinika.rs",
        "role": "Moderna poliklinika i savremeni dijagnostički centar Čačak",
        "query": "poliklinika dijagnostika cacak park poliklinika",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Žaklina Med Čačak",
        "url": "https://poliklinikazaklinamed.rs",
        "email": "poliklinikazaklinamed@gmail.com",
        "role": "Specijalistička poliklinika i laboratorijska dijagnostika Čačak",
        "query": "poliklinika cacak zaklina med",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Materna Čačak",
        "url": "https://materna.rs",
        "email": "ordinacija@materna.rs",
        "role": "Ginekološko-akušerska poliklinika i ultrazvučna dijagnostika Čačak",
        "query": "ginekologija ultrazvuk cacak materna",
        "niche": "poliklinika"
    },
    {
        "company": "Poliklinika Arhimed Čačak",
        "url": "http://poliklinika-arhimed.com",
        "email": "ordinacija@poliklinika-arhimed.com",
        "role": "Specijalistička poliklinika i kardiološka dijagnostika Čačak",
        "query": "poliklinika kardiologija cacak arhimed",
        "niche": "poliklinika"
    },
    {
        "company": "Internistički centar Hipokrat Čačak",
        "url": "https://hipokrat.rs",
        "email": "hipokrat.cacak@gmail.com",
        "role": "Dijagnostičko-internistički centar Čačak",
        "query": "internisticki centar dijagnostika cacak hipokrat",
        "niche": "poliklinika"
    },
    {
        "company": "Belanović Dental Novi Sad",
        "url": "https://belanovicdental.rs",
        "email": "belanovic.dental@gmail.com",
        "role": "Specijalistička stomatološka ordinacija i implantologija Novi Sad",
        "query": "stomatoloska ordinacija implantologija novi sad belanovic dental",
        "niche": "poliklinika"
    },
    {
        "company": "Prosmile Plus Novi Sad",
        "url": "https://prosmile.rs",
        "email": "office@prosmile.rs",
        "role": "Centar za inovativnu stomatologiju i estetiku zuba Novi Sad",
        "query": "stomatolog estetika novi sad prosmile",
        "niche": "poliklinika"
    },
    {
        "company": "Maya Dental Office Novi Sad",
        "url": "https://mayadental.rs",
        "email": "maya.djordjevic@gmail.com",
        "role": "Savremena stomatološka ordinacija Novi Sad",
        "query": "stomatolog ordinacija novi sad maya dental",
        "niche": "poliklinika"
    },
    {
        "company": "Royal Dental Novi Sad",
        "url": "https://stomatolog-novi-sad.rs",
        "email": "kontakt@stomatolog-novi-sad.rs",
        "role": "Ekspertska stomatološka ordinacija Novi Sad",
        "query": "stomatolog novi sad royal dental",
        "niche": "poliklinika"
    },
    {
        "company": "Dental Med NS Novi Sad",
        "url": "https://dentalmedns.rs",
        "email": "drsonja@dentalmedns.rs",
        "role": "Stomatološka ordinacija i estetska stomatologija Novi Sad",
        "query": "stomatolog ordinacija novi sad dental med ns",
        "niche": "poliklinika"
    },
    {
        "company": "S Dental Plus Zrenjanin",
        "url": "https://sdentalplus.rs",
        "email": "kontakt@sdentalplus.rs",
        "role": "Moderna stomatološka ordinacija Zrenjanin",
        "query": "stomatolog ordinacija zrenjanin s dental plus",
        "niche": "poliklinika"
    },
    {
        "company": "Ginekološka ordinacija Mladenović Beograd",
        "url": "https://ordinacijamladenovic.rs",
        "email": "info@ordinacijamladenovic.rs",
        "role": "Specijalistička ginekološko-akušerska ordinacija Beograd",
        "query": "ginekolog ordinacija beograd mladenovic",
        "niche": "poliklinika"
    },
    {
        "company": "Ginekološka ordinacija Gala Medica Beograd",
        "url": "https://galamedica.rs",
        "email": "galamedica@gmail.com",
        "role": "Ginekološko-akušerska ordinacija Banovo Brdo",
        "query": "ginekolog ordinacija banovo brdo gala medica",
        "niche": "poliklinika"
    },
    {
        "company": "Ginekološka ordinacija Dea Donna Novi Beograd",
        "url": "https://ordinacijadeadonna.rs",
        "email": "ordinacijadeadonna@gmail.com",
        "role": "Specijalistička ginekološka ordinacija Belville Novi Beograd",
        "query": "ginekologija belville novi beograd dea donna",
        "niche": "poliklinika"
    },
    {
        "company": "Dermatološka ordinacija Kaladerm Beograd",
        "url": "https://kaladerm.rs",
        "email": "ordinacija@kaladerm.rs",
        "role": "Specijalistička dermatološka ordinacija Filmski grad Beograd",
        "query": "dermatolog dermatoloska ordinacija beograd kaladerm",
        "niche": "poliklinika"
    },
    {
        "company": "Kožno-venerična ordinacija Derma Beograd",
        "url": "https://ordinacijaderma.rs",
        "email": "info@ordinacijaderma.rs",
        "role": "Dermatološka ordinacija Vlajkovićeva Beograd",
        "query": "dermatolog ordinacija beograd derma",
        "niche": "poliklinika"
    },
    {
        "company": "Alfa Estetika Ordinacija Beograd",
        "url": "https://alfaestetika.rs",
        "email": "info@alfaestetika.rs",
        "role": "Centar za estetsku medicinu i dermatologiju Novi Beograd",
        "query": "estetska medicina dermatolog novi beograd alfa estetika",
        "niche": "poliklinika"
    },
    {
        "company": "Internistička ordinacija Nada Med Beograd",
        "url": "https://ordinacijanada.rs",
        "email": "ordinacijanada@gmail.com",
        "role": "Specijalistička ordinacija interne medicine Banovo Brdo",
        "query": "internista kardiologija banovo brdo nada med",
        "niche": "poliklinika"
    },
    {
        "company": "Cardiointerna Ordinacija Beograd",
        "url": "https://cardiointerna.rs",
        "email": "ordcardiointerna@gmail.com",
        "role": "Specijalistička internistička ordinacija Vračar",
        "query": "internista kardiolog vracar cardiointerna",
        "niche": "poliklinika"
    },
    {
        "company": "Experta Medica Ordinacija Beograd",
        "url": "https://experta-medica.rs",
        "email": "expmedica@gmail.com",
        "role": "Specijalistička internistička i kardiološka ordinacija Beograd",
        "query": "internista kardiolog beograd experta medica",
        "niche": "poliklinika"
    },

    # --- SALE ZA SVADBE I PROSLAVE ---
    {
        "company": "Svečana sala Dionis Leskovac",
        "url": "https://dionis.rs",
        "email": "officedionis@gmail.com",
        "role": "Ekskluzivna svečana sala za svadbe i proslave Leskovac",
        "query": "sala za svadbe proslave vencanja leskovac dionis",
        "niche": "sala za svadbe"
    },
    {
        "company": "Lazarev Dvor Kruševac",
        "url": "https://lazarevdvor.rs",
        "email": "office@lazarevdvor.rs",
        "role": "Luksuzna svečana sala za venčanja i proslave Kruševac",
        "query": "sala za svadbe proslave vencanja krusevac lazarev dvor",
        "niche": "sala za svadbe"
    },
    {
        "company": "Konak i Sala Živojinović Valjevo",
        "url": "https://vencanjavaljevo.rs",
        "email": "restoranzivojinovic@gmail.com",
        "role": "Svečana sala i konak za svadbe i proslave Valjevo",
        "query": "sala za svadbe proslave vencanja valjevo zivojinovic",
        "niche": "sala za svadbe"
    },
    {
        "company": "Svečana sala Lasta Valjevo",
        "url": "https://vencanjavaljevo.rs",
        "email": "svecanasalalastava@gmail.com",
        "role": "Moderna sala za svadbe i svečanosti Valjevo",
        "query": "sala za svadbe proslave vencanja valjevo lasta",
        "niche": "sala za svadbe"
    },
    {
        "company": "Restoran Bačije Valjevo",
        "url": "https://vencanjavaljevo.rs",
        "email": "restoran.bacije.va@gmail.com",
        "role": "Restoran i sala za proslave i veselja Valjevo",
        "query": "restoran proslave svadbe valjevo bacije",
        "niche": "sala za svadbe"
    },
    {
        "company": "Sala Soul Valjevo",
        "url": "https://vencanjavaljevo.rs",
        "email": "soulvaljevo@gmail.com",
        "role": "Moderna sala za venčanja i korporativne proslave Valjevo",
        "query": "sala za svadbe vencanja valjevo soul",
        "niche": "sala za svadbe"
    },
    {
        "company": "Svečana sala Milovanović Valjevo",
        "url": "https://vencanjavaljevo.rs",
        "email": "svecanasalamilovanovic@gmail.com",
        "role": "Velika svečana sala za svadbe i svečanosti Valjevo",
        "query": "sala za svadbe proslave vencanja valjevo milovanovic",
        "niche": "sala za svadbe"
    },
    {
        "company": "Imperija M Svečana Sala Beograd",
        "url": "https://imperijam.rs",
        "email": "imperija.office@gmail.com",
        "role": "Ekskluzivna svečana sala za venčanja i proslave Beograd",
        "query": "sala za svadbe proslave vencanja beograd imperija m",
        "niche": "sala za svadbe"
    },
    {
        "company": "Svečana sala Tea Beograd",
        "url": "https://svecanasalatea.rs",
        "email": "info@svecanasalatea.rs",
        "role": "Svečana sala za svadbe i proslave Beograd",
        "query": "sala za svadbe proslave beograd tea",
        "niche": "sala za svadbe"
    },
    {
        "company": "Event Centar S Zemun",
        "url": "https://eventcentars.rs",
        "email": "kontakt@eventcentars.rs",
        "role": "Moderan event centar za venčanja i proslave Zemun",
        "query": "event centar sala za svadbe zemun event centar s",
        "niche": "sala za svadbe"
    },
    {
        "company": "Exclusive Event Center Kragujevac",
        "url": "https://exclusive-event.rs",
        "email": "info@exclusive-event.rs",
        "role": "Vrhunski kompleks svečanih sala za venčanja i proslave Kragujevac",
        "query": "event centar sala za svadbe kragujevac exclusive event",
        "niche": "sala za svadbe"
    },
    {
        "company": "Royal Residence Čačak",
        "url": "http://royalresidence.rs",
        "email": "info@royalresidence.rs",
        "role": "Luksuzni event centar i svečana sala za proslave Čačak",
        "query": "event centar sala za svadbe cacak royal residence",
        "niche": "sala za svadbe"
    },
    {
        "company": "Event4U Niš",
        "url": "https://event4u.rs",
        "email": "office@event4u.rs",
        "role": "Centar za organizaciju svečanosti i proslava Niš",
        "query": "event centar proslave vencanja nis event4u",
        "niche": "sala za svadbe"
    },
    {
        "company": "Hill Hotel Svečana sala Jagodina",
        "url": "https://hill-hotel.com",
        "email": "office@hill-hotel.com",
        "role": "Ekskluzivni hotelski restoran i svečana sala za proslave Jagodina",
        "query": "hotel restoran sala za svadbe jagodina hill hotel",
        "niche": "sala za svadbe"
    },
    {
        "company": "Barutana Novi Sad",
        "url": "https://barutananovisad.rs",
        "email": "barutanabymuseum@gmail.com",
        "role": "Ekskluzivni prostor i sala za venčanja i proslave Novi Sad",
        "query": "sala za svadbe proslave vencanja novi sad barutana",
        "niche": "sala za svadbe"
    },
    {
        "company": "Lazin Salaš Novi Sad",
        "url": "https://lazinsalas.com",
        "email": "info@lazinsalas.com",
        "role": "Tradicionalni restoran za proslave, svadbe i veselja Novi Sad",
        "query": "restoran proslave vencanja novi sad lazin salas",
        "niche": "sala za svadbe"
    },
    {
        "company": "Etno kompleks Vrdnička kula",
        "url": "https://etnoselo-vk.rs",
        "email": "vencanje@etnoselo-vk.rs",
        "role": "Ekskluzivne svečane sale i proslave venčanja Fruška gora",
        "query": "sala za svadbe proslave vencanja vrdnicka kula fruska gora",
        "niche": "sala za svadbe"
    },
    {
        "company": "Event Centar Skadarska Beograd",
        "url": "https://event-center.rs",
        "email": "office@event-center.rs",
        "role": "Vrhunski event centar za korporativne proslave i venčanja Beograd",
        "query": "event centar proslave vencanja beograd skadarska",
        "niche": "sala za svadbe"
    },
    {
        "company": "Dream Event Centar Voždovac",
        "url": "https://dreamevent.rs",
        "email": "info@dreamevent.rs",
        "role": "Moderan event centar za svadbe i svečanosti Beograd",
        "query": "event centar sala za svadbe vozdovac dream event",
        "niche": "sala za svadbe"
    },

    # --- NAMEŠTAJ I KUHINJE PO MERI ---
    {
        "company": "Simoniks DOO Subotica",
        "url": "https://simoniks.com",
        "email": "simoniks23@gmail.com",
        "role": "Projektovanje i proizvodnja kuhinja i nameštaja po meri Subotica",
        "query": "namestaj po meri kuhinje plakari subotica simoniks",
        "niche": "namestaj"
    },
    {
        "company": "Tesa Kuhinje Subotica",
        "url": "https://tesa.rs",
        "email": "godnics@tesa.rs",
        "role": "Dizajn i izrada modernih kuhinja po meri Subotica",
        "query": "kuhinje po meri enterijer subotica tesa",
        "niche": "namestaj"
    },
    {
        "company": "Studio Soul Kitchen Sombor",
        "url": "https://studiosoulkitchen.rs",
        "email": "enterijergradinac@gmail.com",
        "role": "Projektovanje i unikatna izrada kuhinja i enterijera Sombor",
        "query": "kuhinje po meri namestaj enterijer sombor studio soul kitchen",
        "niche": "namestaj"
    },
    {
        "company": "Apollo Nameštaj Kruševac",
        "url": "https://namestajapollo.com",
        "email": "apollonamestaj@gmail.com",
        "role": "Izrada kuhinja i nameštaja po meri Kruševac",
        "query": "namestaj po meri kuhinje krusevac apollo",
        "niche": "namestaj"
    },
    {
        "company": "Aleks Drvo Jagodina",
        "url": "https://aleksdrvo.com",
        "email": "aleksdrvo@gmail.com",
        "role": "Proizvodnja modernih kuhinja i pločastog nameštaja Jagodina",
        "query": "kuhinje po meri plocasti namestaj jagodina aleks drvo",
        "niche": "namestaj"
    },
    {
        "company": "IM Design 034 Kragujevac",
        "url": "https://imdesign034.com",
        "email": "info@imdesign034.com",
        "role": "Izrada unikatnih kuhinja i enterijera po meri Kragujevac",
        "query": "namestaj po meri kuhinje kragujevac im design 034",
        "niche": "namestaj"
    },
    {
        "company": "Mikron Nameštaj Kragujevac",
        "url": "https://mikronnamestaj.rs",
        "email": "mikron.namestaj@gmail.com",
        "role": "Izrada tapaciranog i pločastog nameštaja i kuhinja Kragujevac",
        "query": "namestaj po meri kuhinje kragujevac mikron",
        "niche": "namestaj"
    },
    {
        "company": "Akcent Nameštaj Pančevo",
        "url": "https://akcent.rs",
        "email": "akcentnamestaj@gmail.com",
        "role": "3D projektovanje i izrada kuhinja i nameštaja po meri Pančevo",
        "query": "kuhinje po meri namestaj pancevo akcent",
        "niche": "namestaj"
    },
    {
        "company": "SjajLux Beograd",
        "url": "https://sjajlux.rs",
        "email": "kontakt@sjajlux.rs",
        "role": "3D projektovanje i izrada kuhinja od univera i medijapana Beograd",
        "query": "kuhinje po meri univer medijapan beograd sjajlux",
        "niche": "namestaj"
    },
    {
        "company": "Kuhinje po Meri Beograd",
        "url": "https://kuhinjepomeri.rs",
        "email": "info@kuhinjepomeri.rs",
        "role": "Dizajniranje, projektovanje i izrada kuhinja po meri Beograd",
        "query": "kuhinje po meri projektovanje montaza beograd",
        "niche": "namestaj"
    },
    {
        "company": "Melmark Nameštaj Niš",
        "url": "https://melmark.rs",
        "email": "office@melmark.rs",
        "role": "Izrada modernih kuhinja, spavaćih i dnevnih soba Niš",
        "query": "kuhinje po meri namestaj nis melmark",
        "niche": "namestaj"
    },
    {
        "company": "Rustik Nameštaj Niš",
        "url": "https://rustik.rs",
        "email": "goranrustik@gmail.com",
        "role": "Izrada nameštaja i kuhinja po meri Niš",
        "query": "namestaj po meri kuhinje nis rustik",
        "niche": "namestaj"
    },
    {
        "company": "A3O Dizajn Beograd",
        "url": "https://a3odizajn.rs",
        "email": "office@a3odizajn.rs",
        "role": "Izrada luksuznog nameštaja po meri, kuhinja i enterijera Beograd",
        "query": "namestaj po meri kuhinje plakari beograd a3o dizajn",
        "niche": "namestaj"
    },
    {
        "company": "Sandej Nameštaj Beograd",
        "url": "https://sandej.rs",
        "email": "office@sandej.rs",
        "role": "Salon nameštaja i izrada modernih kuhinja po meri Beograd",
        "query": "kuhinje po meri opremanje enterijera beograd sandej",
        "niche": "namestaj"
    },
    {
        "company": "Drvoshop Plus Beograd",
        "url": "https://drvoshopplus.rs",
        "email": "office@drvoshopplus.rs",
        "role": "Izrada nameštaja i kuhinja po meri od univera i medijapana Beograd",
        "query": "kuhinje po meri univer medijapan beograd drvoshop plus",
        "niche": "namestaj"
    },
    {
        "company": "Home Solutions Emporio Beograd",
        "url": "https://homesolutions.rs",
        "email": "office@homesolutions.rs",
        "role": "Projektovanje enterijera i izrada vrhunskih kuhinja po meri Vračar",
        "query": "kuhinje po meri 3d vizuelizacija vracar beograd home solutions",
        "niche": "namestaj"
    },
    {
        "company": "Cedrus Nameštaj po meri Novi Sad",
        "url": "https://namestaj-po-meri-novi-sad.com",
        "email": "info@namestaj-po-meri-novi-sad.com",
        "role": "Izrada nameštaja po meri, modernih kuhinja i plakara Novi Sad",
        "query": "namestaj po meri kuhinje novi sad cedrus",
        "niche": "namestaj"
    },
    {
        "company": "Nameštaj po meri Nikola i Lazar Novi Sad",
        "url": "https://namestajpomeri-novisad.rs",
        "email": "kontakt@namestajpomeri-novisad.rs",
        "role": "Izrada kuhinja, plakara i unikatnog nameštaja po meri Novi Sad",
        "query": "namestaj po meri kuhinje novi sad nikola lazar",
        "niche": "namestaj"
    }
]

qualified = []
seen_emails = set()
seen_domains = set()

for c in raw_candidates:
    em = c["email"].strip().lower()
    url = c["url"].strip()
    dom = url.split("//")[-1].split("/")[0].replace("www.", "").lower()

    if em in sent_history or dom in sent_history:
        print(f"Skipping (already sent): {em} / {dom}")
        continue
    if em in seen_emails or dom in seen_domains:
        print(f"Skipping (duplicate in list): {em} / {dom}")
        continue

    # Verify domain MX
    mail_domain = em.split("@")[-1]
    try:
        answers = dns.resolver.resolve(mail_domain, "MX")
        if not answers:
            print(f"MX failed for {mail_domain}")
            continue
    except Exception as e:
        print(f"DNS MX error for {mail_domain}: {e}")
        continue

    # Verify SMTP handshake
    try:
        smtp_ok = verify_mailbox_smtp(em, "ivanbradic.biz@gmail.com")
        if not smtp_ok:
            print(f"SMTP rejected: {em}")
            continue
    except Exception as e:
        print(f"SMTP check error {em}: {e}")
        continue

    seen_emails.add(em)
    seen_domains.add(dom)
    qualified.append(c)
    print(f"VALID [{len(qualified)}]: {c['company']} -> {em}")

print(f"\nTOTAL QUALIFIED: {len(qualified)}")
with open("scripts/pool_batches220_to_224.json", "w", encoding="utf-8") as f:
    json.dump(qualified, f, ensure_ascii=False, indent=2)
