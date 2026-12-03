# Poznata ograničenja demonstracije (Known Limitations)

Ovaj dokument jasno definiše obim i ograničenja predprodajnog prototipa za ordinaciju DocMed Niš:

1. **Nema prave WhatsApp integracije:** Prikaz `2. WhatsApp simulator` je lokalna, deterministička simulacija. Nije povezana sa Meta WhatsApp Cloud API-jem niti sa WhatsApp Business aplikacijom.
2. **Nema direktnog SrediMe API-ja:** SrediMe (`sredime.rs/nis/salon-docmed`) nema javno verifikovan API za čitanje slobodnih termina ili kreiranje rezervacija. Asistent isključivo usmerava pacijente na postojeći SrediMe link i nikada ne generiše lažne potvrde termina.
3. **Nema veštačke inteligencije (LLM):** Odgovori su deterministički i zasnovani na unapred definisanim pravilima i javno proverenim podacima ordinacije.
4. **Nema čuvanja podataka niti baze podataka:** Sav unos korisnika ostaje isključivo u memoriji pregledača tokom sesije i nestaje osvežavanjem stranice.
5. **Nema medicinskih saveta ni trijaže:** Asistent ne postavlja dijagnoze, ne daje kliničke savete i svako medicinsko pitanje preusmerava na kvalifikovano osoblje (Dr Tatjana Vintonjak).
6. **Nepodudarnost broja telefona u javnim izvorima:** Na `docmed.rs` u `tel:` linku stoji `+381 64 944 450`, dok se u pojedinim imenicima pojavljuje `+381 60 494 4450`. Pre produkcione WhatsApp integracije potrebno je potvrditi tačan aktivni broj.
