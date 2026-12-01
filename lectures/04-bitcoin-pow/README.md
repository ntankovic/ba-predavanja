# 04 — Bitcoin i dokaz rada

- Status: **draft** (HR), čeka nastavnikov pregled; vlasnik: coordinating agent. Engleski: planned.
- Trajanje: **110 minuta**, uključujući četiri simulacije, tri vježbe, raspravu i ponavljanje.
- Opseg: 42 slajda uključujući naslov, evidenciju, ishode i literaturu; 22 originalna dijagrama u `assets/build_diagrams.py`; četiri interaktivne simulacije u `assets/bitcoin-lab.js` (UTXO i mempool, rudarenje, utrka grana, napad i potvrde).
- `chapter.hr.qmd` je cjelovita skripta; `slides.hr.qmd` izveden je iz nje, s bilješkama i vremenom za svaki slajd. `timing.json` evidentira intervale.
- Pitanje predavanja: Kako otvorena mreža bira povijest bez glasovanja po identitetu?
- Ulaz iz 03: dvije valjane grane i Sybil napad u otvorenoj mreži (simulacija „Dvije grane i kvorum”).
- Izlaz prema 05: što ako transakcija izvršava program?

## Ishodi

1. Pratiti promjene UTXO skupa i prepoznati dvostruko trošenje (primjena).
2. Objasniti kako dokaz rada i težina određuju tko dodaje blok (razumijevanje).
3. Primijeniti pravilo najvećeg kumulativnog rada na račvanje i reorganizaciju (primjena).
4. Procijeniti rizik dvostrukog trošenja iz broja potvrda i udjela napadača (vrednovanje).
5. Analizirati što napadač s većinom snage može, a što ne može (analiza).

## Tijek i trajanje

| Slajdovi | Tema | Minute |
|---|---|---:|
| 1–5 | Naslov, evidencija, gdje smo stali, pitanje, ishodi | 6 |
| 6–12 | Bitcoin i UTXO: mreža, saldo, UTXO, transakcija, promjena UTXO skupa, dvostruko trošenje, simulacija | 20 |
| 13–23 | Dokaz rada: glas po radu, definicija, simulacija rudarenja, asimetrija, lutrija, težina, što rad veže, vježba (težina), nagrada i naknade, vježba (naknade) | 28 |
| 24–29 | Izbor povijesti: račvanje, najveći kumulativni rad, kraća teža grana, reorganizacija, simulacija utrke, potvrde | 17 |
| 30–36 | Napadi: dvostruko trošenje, Nakamotova tablica, simulacija napada, 51 %, poticaji, konačnost, vježba | 22 |
| 37–42 | Ponavljanje, protuprimjeri, sažetak, cijena dokaza rada, otvoreno pitanje, literatura | 17 |

## Granice sadržaja

Skripte (Script), SegWit, Taproot, adrese i formati ključeva se ne uče; izlaz je pojednostavljen kao „troši ga vlasnik privatnog ključa”. Cilj dokaza rada u simulaciji pojednostavljen je kao broj vodećih nultih bitova. Ne govorimo o cijeni ni tržištu. Dokaz uloga ostaje za 06, programabilnost za 05. Pravilo izbora povijesti je najveći kumulativni rad, ne broj blokova (COURSE.md).

## Pregled i provjere

Status `draft` do nastavnikova pregleda. Provjereno: izvori u izvornim tekstovima (`sources.md`); Nakamotova formula u simulaciji daje vrijednosti iz tablica u §11; izgradnja HTML slajdova i PDF poglavlja; svi slajdovi u headless Chromeu; simulacije pokrenute u headless Chromeu.

## Otvoreno

- Novi pojmovi dodani u `references/terminology.md` kao *provisional* (UTXO, naknada, rudar, rudarski bazen, mempool, cilj/težina, potvrde, reorganizacija, najveći kumulativni rad).
- Datum bloka 840 000 nije provjeren i ne navodi se.
- Knjiga Narayanana et al. navedena je kao dodatna literatura, nije provjerena.

## Promjene

- 2026-12-01 (v1.2): mini QR za evidenciju prisutnosti u kutu slajdova (zajednička postavka decka); deck ponovno izgrađen.
- 2026-11-30 (v1.1): jezična redaktura svih slajdova, tekstova u dijagramima i simulacijama (cjelovite rečenice, rod i padeži; u simulaciji UTXO ispravljen poredak „tx₁ već troši u₁”); usklađeno poglavlje. Vježba „Koliko je naknada?” premještena iza slajda „Nagrada i naknade”, jer tek ondje studenti saznaju tko naknadu dobiva; dodano pravilo „naknada = ulazi − izlazi” i napomena da transakcija smije trošiti više izlaza (Nakamoto, §9). Dijagram „Napad dvostrukim trošenjem” umjesto pet crvenih traka prikazuje javnu i tajnu granu iz bloka 7 s numeriranim koracima 1–5.
- 2026-11-27 (v1.0): prvi cjeloviti hrvatski nacrt (poglavlje, 42 slajda, timing.json, 22 dijagrama, četiri simulacije).
