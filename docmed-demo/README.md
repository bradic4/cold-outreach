# DocMed Niš — Interaktivna demonstracija administrativnog asistenta

Predprodajna, klijentski orijentisana demonstracija administrativnog asistenta za komunikaciju sa pacijentima (veb asistent, WhatsApp simulacija i pogled lekara), pripremljena za **Dr Tatjanu Vintonjak** (Lekarska ordinacija DocMed Niš).

## Sadržaj demonstracije

1. **Veb asistent (`1. Veb asistent`)** — Lagan prikaz inspirisan postojećim sajtom `docmed.rs` sa ugrađenim administrativnim asistentom (radno vreme, javni cenovnik, opšta pitanja, direktan link ka `sredime.rs/nis/salon-docmed` i preusmeravanje na lekara).
2. **WhatsApp simulator (`2. WhatsApp simulator`)** — Interaktivna simulacija WhatsApp razgovora sa sintetičkim pacijentom (*Milica K.*), jasno označena kao simulacija bez veze sa pravim WhatsApp nalogom.
3. **Pogled lekara (`3. Pogled lekara`)** — Jednostavan prikaz za osoblje koji pokazuje kako lekar preuzima razgovor od asistenta, uz jasnu vizuelnu razliku između automatskih i ljudskih odgovora.

## Tehnički zahtevi i pokretanje lokalno

- Node.js 20+ i npm

```bash
cd docmed-demo
npm install
npm run dev
```

Za produkcioni build:

```bash
npm run build
npm run preview
```

## Priprema za Vercel

Aplikacija je čisto frontend rešenje (Vite + React + TypeScript) bez baze podataka, autentifikacije ili eksternih API ključeva, pa je spremna za direktan deploy na Vercel (`Build Command: npm run build`, `Output Directory: dist`).
