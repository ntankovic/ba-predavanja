# 05 — Ethereum i programabilni blockchain

- Status: **draft** (HR), čeka nastavnikov pregled; vlasnik: coordinating agent. Engleski: planned.
- Trajanje: **110 minuta**, uključujući četiri simulacije, dvije vježbe, raspravu i ponavljanje.
- Opseg: 41 slajd uključujući naslov, evidenciju, ishode i literaturu; 25 originalnih dijagrama u `assets/build_diagrams.py`; četiri interaktivne simulacije u `assets/ethereum-lab.js` (svjetsko stanje i nonce, EVM korak po korak, osnovna naknada, blok s dvije isplate).
- `chapter.hr.qmd` je cjelovita skripta; `slides.hr.qmd` izveden je iz nje, s bilješkama i vremenom za svaki slajd. `timing.json` evidentira intervale.
- Pitanje predavanja: Što se mijenja kada transakcija izvršava program?
- Ulaz iz 04: UTXO, dokaz rada, skripta kao uvjet trošenja izlaza; otvoreno pitanje „što ako transakcija izvršava program?”.
- Izlaz prema 06: tko predlaže blok i kada je odluka konačna (dokaz uloga).

## Ishodi

1. Usporediti model računa i UTXO model na istoj isplati (analiza).
2. Pratiti promjenu svjetskog stanja kroz izvršavanje transakcije (primjena).
3. Izračunati utrošeni gas i naknadu transakcije (primjena).
4. Objasniti razliku između uspješnog i prekinutog izvršavanja (razumijevanje).
5. Razlikovati izvršavanje od konsenzusa i objasniti ulogu događaja (razumijevanje).

## Tijek i trajanje

| Slajdovi | Tema | Minute |
|---|---|---:|
| 1–5 | Naslov, evidencija, gdje smo stali, pitanje, ishodi | 6 |
| 6–8 | Od Bitcoina do Ethereuma: ograničenja skripte, pravilo budžeta kao program, stroj stanja | 9 |
| 9–13 | Računi: vrste računa, svjetsko stanje, računi i UTXO, nonce, simulacija | 16 |
| 14–19 | Transakcija i EVM: polja, vrste, EVM, determinizam, `isplati` u instrukcijama, simulacija | 19 |
| 20–25 | Gas: beskonačna petlja, definicija, cijene, naknade (EIP-1559), simulacija, vježba | 18 |
| 26–31 | Uspjeh i prekid: dvije isplate, uspjeh, REVERT, nestanak gasa, simulacija bloka, usporedba s Bitcoinom | 17 |
| 32–35 | Događaji, izvješće o izvršavanju, blok, izvršavanje i konsenzus | 10 |
| 36–41 | Vježba, ponavljanje, protuprimjeri, sažetak, otvoreno pitanje, literatura | 15 |

## Primjer

Ugovor *Budžet* (pohrana: saldo 100, `primljeno[adresa]`) s funkcijom `isplati(primatelj, iznos)`: provjera `iznos ≤ saldo`, zapis salda, zapis primljenog iznosa, događaj `Isplata`. A poziva `isplati(X, 80)` (tx1), B poziva `isplati(Y, 60)` (tx2). Izračunate vrijednosti (simulacija i dijagrami koriste isti EVM program): uspjeh 50 141 gas; REVERT 23 710; uz ograničenje 40 000 nestanak gasa na drugom `SSTORE` (utrošeno 28 730, nedostaje 20 000 − 11 270).

## Granice sadržaja

Solidity sintaksa se ne uči (pseudokod i instrukcije EVM-a). EVM program je pojednostavljen: nema odabira funkcije, ključ zapisa `primljeno[primatelj]` je adresa umjesto sažetka. Kontrola pristupa (08), vanjski izvori podataka (08, 11), privremena pohrana (TSTORE/TLOAD), EIP-7702, povrat gasa (*refund*) i poruke između ugovora (CALL) se ne obrađuju. Dokaz uloga ostaje za 06.

## Pregled i provjere

Status `draft` do nastavnikova pregleda. Provjereno: izvori u izvornim tekstovima (`sources.md`); izračun gasa u simulaciji ručno provjeren po instrukcijama (50 141 = 21 000 + 572 + 4200 + 2900 + 20 000 + 1381 + 88); izgradnja HTML slajdova i PDF poglavlja; svi slajdovi u headless Chromeu (`just browser-check 05-ethereum-execution hr`: PASS); sve četiri simulacije pokrenute u headless Chromeu (uspjeh, REVERT, nestanak gasa, promjena redoslijeda, 10 blokova uz 100 % → 32,47 gwei), bez JavaScript grešaka.

## Otvoreno

- Novi pojmovi dodani u `references/terminology.md` kao *provisional*; posebno „izvješće o izvršavanju” (*receipt*), izabrano da se izbjegne zabuna s „potvrdama” iz 04, i „naknada za prioritet”.
- Cijene gasa vrijede od Berlina/Londona (2021) i nisu se mijenjale do Osake; grana `forks/bogota` u `ethereum/execution-specs` (u razvoju) mijenja osnovni trošak (21 000 → 12 000 + vrijednost) i hladni pristup računu (2600 → 3000). Provjeriti prije izvedbe koje su nadogradnje aktivne na mainnetu.
- Trenutačno ograničenje gasa bloka nije provjereno i ne navodi se.

## Promjene

- 2026-12-09 (v1.0): prvi cjeloviti hrvatski nacrt (poglavlje, 41 slajd, timing.json, 25 dijagrama, četiri simulacije).
