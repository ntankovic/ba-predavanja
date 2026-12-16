# Ilustracije — 11 Arhitekture blockchain aplikacija

Svi dijagrami su originalni, izrađeni u `assets/build_diagrams.py` (SVG za slajdove, vektorski PDF za poglavlje). Pomoćne funkcije preuzete su iz 09.

recap-10, requests, method, placements, search-gas, indexer, reorg, check, oracle, backend, identity, tokens, supply, dao, defi, architecture, counter, recap, next-question.

- `search-gas`: prve tri vrijednosti izmjerene su testom „Pretraga u ugovoru”; stupac „oko 5800 radova” je procjena (isprekidan).
- `reorg`: sažeci blokova skraćeni su iz jednog pokretanja `scripts/pokaz.ts`.
- `defi`: omjeri su izračunati (150 × 1,00 / 100 i 150 × 0,70 / 100); pravilo 120 % i cijene su nastavni primjer.
- `architecture`: zeleno je zaštićeno potpisom ili provjerom klijenta, oker traži povjerenje; brojevi odgovaraju tablici ovisnosti.

## Interaktivne simulacije (samo HTML slajdovi)

`assets/arch-lab.js`, ugrađeno kao `<div class="cl" data-w="…">`; osnovni stil preuzet iz `web3-lab.js` (09).

| `data-w` | Slajd | Što pokazuje |
|---|---|---|
| `place` | Simulacija: raspored dijelova aplikacije | pet dijelova, četiri mjesta; trošak, posljedica laži i nestanka operatera |
| `index` | Simulacija: indekser kasni, laže ili čita zamijenjeni blok | isti redoslijed provjera kao `code/app/provjera.js`; oznake blokova su ilustrativne, a zamjena zahvaća samo zadnji blok |
| `dao` | Simulacija: glasovanje tokenima | kvorum i većina kao u `GovernorCountingSimple`, tri raspodjele glasova |

Provjereno u headless Chromeu 2026-12-16 (Playwright), bez JavaScript grešaka.
