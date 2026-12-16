# Ilustracije predavanja 03

33 od 41 slajda ima originalnu objašnjavajuću ilustraciju; bez slike su naslov, evidencija, ishodi, tri vježbe, ponavljanje i literatura.

Izmjenjivi izvor: `assets/build_diagrams.py` (jedna funkcija po slici), uz zajednički stil `scripts/diagram_style.py` i pomoćne funkcije preuzete iz predavanja 02. Ponovno generiranje: `python3 lectures/03-blockchain-foundations/assets/build_diagrams.py` (zahtijeva `rsvg-convert` i Pillow). Stanja (v7, v8) i transakcije (tx1 …) crtaju se kao čipovi preko `assets/version_chips.py`; ključevi, potpisi i sažeci (skD, pkD, σD, h7, r8) dobivaju indeks preko funkcije `subscripts`.

Vizualna gramatika kao u 01 i 02: kućice su samo čvorovi (organizacije, klijent); zapisi i blokovi su kartice bez bočne trake; koraci i poruke su ovalni oblici; obojeni redovi nabrajaju pojmove; funkcija H je ljubičasti isprekidani okvir (protokol, ne čvor). Crveno označava prekinutu vezu ili neispravnu provjeru, a ne poštenog člana.

| Datoteka (SVG i PDF) | Slajd |
|---|---|
| recap-votes.hr | Gdje smo stali |
| two-questions.hr | Dva pitanja predavanja |
| vote-state.hr | Glas se odnosi na prethodno stanje |
| naive-compare.hr | Naivna provjera |
| hash-function.hr | Kriptografski sažetak |
| avalanche.hr | Mala promjena, potpuno drugi sažetak |
| hash-properties.hr | Tri svojstva sigurnog sažetka |
| sha1-collision.hr | Sigurnost je pretpostavka o algoritmu |
| hash-limits.hr | Što sažetak ne radi |
| naive-list.hr | Naivno: sažetak uz svaki zapis |
| hash-chain.hr | Pokazivač sažetkom |
| tamper-steps.hr | Izmjena bloka korak po korak |
| head-hash.hr | Sažetak vrha otkriva izmjenu bilo kojeg ranijeg bloka |
| tamper-evident.hr | Otkriva izmjenu, ne sprječava je |
| many-tx.hr | Mnogo transakcija u jednom bloku |
| merkle-tree.hr | Merkleovo stablo |
| merkle-proof.hr | Dokaz pripadnosti |
| shared-secret.hr | Zajednička tajna ne pomaže |
| keys.hr | Javni i privatni ključ |
| signed-vote.hr | D potpisuje glas |
| sig-guarantees.hr | Što potpis jamči |
| sig-limits.hr | Što potpis ne jamči |
| replay.hr | Ponovljena poruka |
| tx-record.hr | Transakcija kao potpisan zapis |
| block-structure.hr | Blok: zaglavlje i tijelo |
| replicated-state.hr | Blockchain kao replicirano stanje |
| old-block-change.hr | Izmjena starog bloka |
| immutability.hr | Nepromjenjivost je uvjetna |
| fork.hr | Dvije valjane grane |
| choose-history.hr | Sažeci i potpisi ne biraju povijest |
| counter.hr | Tri tvrdnje, tri protuprimjera |
| recap.hr | Sažetak |
| next-question.hr | Otvoreno pitanje za predavanje 04 |

Svi izvori su originalni; nema preuzetih slika ni atribucije trećih strana.

## Interaktivne simulacije (samo HTML slajdovi, 2026-11-27)

`assets/crypto-lab.js`, ugrađeno kao `<div class="cl" data-w="…">`. Sažeci su stvarni SHA-256 (sinkrona implementacija u datoteci, provjerena prema Node `crypto` za prazan niz, „abc”, UTF-8 i granice bloka od 55, 56 i 64 bajta); potpisi su stvarni (WebCrypto Ed25519, rezervno ECDSA P-256; traži https, localhost ili file://).

| `data-w` | Slajd | Zamjenjuje |
|---|---|---|
| `hash` | Simulacija: mala promjena, potpuno drugi sažetak | `avalanche` (ostaje u poglavlju) |
| `birthday` | Simulacija: pogađanje ulaza i kolizija | novi slajd |
| `chain` | Simulacija: izmjena bloka korak po korak | `tamper-steps` (ostaje u poglavlju) |
| `merkle` | Simulacija: dokaz pripadnosti | `merkle-proof` (ostaje u poglavlju) |
| `sig` | Simulacija: potpisi i napadi | novi slajd |
| `fork` | Simulacija: dvije grane i kvorum | novi slajd |

Boja točke uz sažetak izvodi se iz prva dva bajta (`hsl(x mod 360, 58 %, 46 %)`) u simulacijama i u `build_diagrams.py` (`hue_colour`), pa isti sažetak ima istu boju na crtežu i u simulaciji.
