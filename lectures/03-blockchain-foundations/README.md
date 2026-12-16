# 03 — Temelji blockchaina

- Status: hrvatski nacrt za nastavnikov pregled; owner: coordinating agent (2026-11-26).
- Engleski izvori (`slides.qmd`, `chapter.qmd`) ostaju planski predlošci; prijevod nakon pregleda hrvatskog sadržaja.
- Trajanje: **110 minuta**, uključujući tri vježbe, raspravu i ponavljanje.
- Opseg: 44 slajda uključujući naslov, evidenciju, ishode i literaturu; 33 originalna dijagrama u `assets/build_diagrams.py`; šest interaktivnih simulacija u `assets/crypto-lab.js` (sažetak uživo, pogađanje ulaza i kolizija, izmjena bloka, Merkleov dokaz, potpisi i napadi, dvije grane i kvorum).
- `chapter.hr.qmd` je cjelovita skripta; `slides.hr.qmd` izvedeni su sažeci s bilješkama i vremenom za svaki slajd. `timing.json` evidentira intervale.
- Glavno pitanje: Kako povezati provjerljive zapise i otkriti naknadnu izmjenu?
- Primjer: isti budžet i iste četiri organizacije kao u 02 (F:100, tx1 = 80 iz F na X, tx2 = 60 iz F na Y, stanje S7); blokovi 6–8 s po jednom isplatom; blok 9 s tx3–tx6 za Merkleovo stablo.
- Predznanje: predavanje 02 (kvorum, bizantski član, poznato članstvo, Sybil napad).
- Ulaz iz 02: dva otvorena pitanja sa zadnjeg slajda 02 (tko je poslao poruku; je li zapis mijenjan).
- Izlaz prema 04: tko smije dodati sljedeći blok kad nema popisa članova; sažeci i potpisi ne biraju povijest.

## Ishodi

1. Objasniti tri svojstva kriptografskog sažetka i napad koji svako sprječava.
2. Pratiti kako izmjena jednog bloka mijenja sažetke svih kasnijih blokova i vrha.
3. Izračunati i provjeriti dokaz pripadnosti u Merkleovu stablu.
4. Razlikovati što digitalni potpis jamči (izvor, cjelovitost, neporecivost) i što ne jamči.
5. Obrazložiti zašto sažeci i potpisi ne biraju zajedničku povijest.

## Tijek i trajanje

| Slajdovi | Tema | Minute |
|---|---|---:|
| 1–5 | Naslov, evidencija, gdje smo stali, dva pitanja, ishodi | 6 |
| 6–13 | Kriptografski sažetak: naivna usporedba, definicija, simulacija lavine, tri svojstva, simulacija pogađanja ulaza i kolizije, SHA-1, granice, vježba | 21 |
| 14–18 | Povezani zapisi: naivni sažetak uz zapis, pokazivač sažetkom, simulacija izmjene bloka, vrh, otkrivanje izmjene | 14 |
| 19–22 | Merkleovo stablo, simulacija dokaza pripadnosti, vježba | 11 |
| 23–30 | Potpisi: zajednička tajna, javni i privatni ključ, potpisan glas, jamstva, granice, ponavljanje, simulacija napada, vježba | 23 |
| 31–38 | Transakcija, blok, *blockchain* kao replicirano stanje, izmjena starog bloka, uvjetna nepromjenjivost, račvanje, simulacija grana i kvoruma, konsenzus bira povijest | 22 |
| 39–43 | Ponavljanje, protuprimjeri, sažetak, otvoreno pitanje, literatura | 13 |

## Granice sadržaja

Bitcoin se ne uvodi; dokaz rada, rudarenje i otvorena mreža ostaju za 04. Sažetak, povezani zapisi i potpis prikazani su kao alati za provjeru, a ne za izbor povijesti (COURSE.md: „Hashes and signatures do not themselves choose a shared history”). Nepromjenjivost je prikazana kao uvjetno jamstvo. Unutarnja građa algoritama (SHA-256, ECDSA, EdDSA) se ne uči. Potpis se uvodi kao shema s tri postupka i vezuje uz popis članova iz 02.

## Pregled

Status `draft` do nastavnikova pregleda. Provjereno: izgradnja HTML slajdova i PDF poglavlja; svih 44 slajda u headless Chromeu (`just browser-check 03-blockchain-foundations hr`); dijagrami vizualno pregledani kao PNG. Sažeci u primjerima izračunati su SHA-256 (Python `hashlib`), uključujući razliku od 120 bitova.

Otvoreno za nastavnika:
- Novi pojmovi dodani u `references/terminology.md` kao *provisional* (kriptografski sažetak, pokazivač sažetkom, Merkleovo stablo, dokaz pripadnosti, jednosmjernost / otpornost na podmetanje / otpornost na kolizije, digitalni potpis, privatni i javni ključ, neporecivost, dvoličnost, ponavljanje, zapisnik koji otkriva izmjenu).
- Haber i Stornetta (1991), Merkle (1987) i Diffie i Hellman (1976) spomenuti su kao povijesni izvori bez provjerenog teksta (Springer traži prijavu); poglavlje 1 knjige Narayanana et al. nije provjereno (PDF prevelik za dohvat). Vidi `sources.md`.
- Vježbe s tablicom („Koje svojstvo sprječava napad?”, „Smije li B prihvatiti glas?”) i „Koliko sažetaka?” koriste fragmente; u PDF-u poglavlja odgovori su vidljivi.

## Promjene

- 2026-12-16 (v1.19): jezični i sadržajni pregled (nastavnik). Jedno stanje S₇ od 1 TB na slajdovima 6–8; svojstva sažetka napisana kao svojstva, a ne kao zadaće napadača, uz objašnjen paradoks rođendana; objašnjeni znak ‖ i dokaz pripadnosti (*Merkle proof*); na slici zajedničke tajne dodan C kojem B podmeće poruku; C (ne B) potpisuje tx₂ bez pokrića; najavljen prijelaz sa sažetka bloka na sažetak zaglavlja; novi naslovi slajdova 14, 18, 40 i 42. Merkleovi čvorovi računaju se nad spojenim bajtovima (slike i simulacija), simulacija stabla koristi tx₃–tx₁₀, a simulacija grana isti h₇ kao povezani blokovi.
- 2026-12-16 (v1.18): blok 8 na slici „Blok: zaglavlje i tijelo” više ne sadrži sukobljene tx₁ i tx₂; simulacija dviju grana uz podjelu 3 : 1 u otvorenoj mreži javlja da jedan član vidi kvorum za obje grane (prije: „Svi glasaju za isti blok”); bilješke: prije koraka 3 vratiti D na 8b.
- 2026-12-02 (v1.17): simulacija potpisa: uklonjena nejasna kvačica „B provjerava krug u poruci” (nastavnik); „Napadač ponovi staru poruku u krugu 5” sada prikazuje oba ishoda jedan ispod drugog (bez provjere kruga: ista poruka broji se dvaput; s provjerom: odbačeno).
- 2026-12-02 (v1.16): definicija digitalnog potpisa: uz sk i pk navedeni engleski nazivi (*secret key*, *public key*), kao u poglavlju (nastavnik).
- 2026-12-02 (v1.15): novi slajd „Glas se odnosi na prethodno stanje” ispred „Naivne provjere” (nastavnik: prijelaz je bio nagao): glas je par (prethodno stanje, prijedlog); slanje cijelog stanja uz glas prikazano brojevima (ilustrativno stanje 1 TB, tx₁ 17 B, 1 TB ≈ 2 h 13 min uz 1 Gbit/s, 12 glasova = 12 TB po odluci). „Naivna provjera” prešla s 1000 zapisa na stanje S₇ od 1 TB. Obje po 1 min (6–7, 7–8); ukupno i dalje 110 min, 44 slajda. Poglavlje usklađeno.
- 2026-12-01 (v1.14): mini QR za evidenciju prisutnosti u kutu slajdova (zajednička postavka decka); deck ponovno izgrađen.
- 2026-11-27 (v1.13): simulacija dviju grana ispravljena (nastavnik): svaki član odlučuje iz glasova koje je sam vidio; bez kvoruma nitko ne mijenja vrh; u otvorenoj mreži napadač šalje lažne glasove različitim članovima za različite blokove, pa pošteni članovi odluče različito.
- 2026-11-27 (v1.12): točkice boja pune i manje; crteži „zajednička tajna” i „naivna usporedba” bez preklapanja natpisa i kartica (uže kartice, kraći natpis).
- 2026-11-27 (v1.11): Merkleov dokaz: „žuto” ispravljeno u „narančasto”; uz riječi boja točkica u boji (`.swatch`).
- 2026-11-27 (v1.10): iz simulacije izmjene bloka uklonjena kvačica „nitko ne pamti stari vrh” (nastavnik).
- 2026-11-27 (v1.9): drugi redak vježbe bez potpisa (potpisi se uvode tek kasnije): C pohrani sažetak prve verzije ugovora kao dokaz dogovora.
- 2026-11-27 (v1.8): vježba „Koje svojstvo štiti napadnutoga?”; svaki redak imenuje napadnutoga (D, C, korisnik, fond).
- 2026-11-27 (v1.7): vježba preimenovana u „Koje svojstvo štiti napadnutoga?”; opisi napada preformulirani tako da ne sadrže riječi iz naziva svojstava (npr. „podmetnuti”).
- 2026-11-27 (v1.6): članovi A–D u tekstu slajdova kao četvrtasti čipovi (`.node`; lažljivac crveno), različiti od okruglih čipova transakcija i stanja.
- 2026-11-27 (v1.5): nazivi svojstava sažetka (nastavnik): jednosmjernost (otpornost na praslike), otpornost na podmetanje (na druge praslike), otpornost na kolizije; „preslik” uklonjen iz slajdova, skripte, simulacije i crteža. Vježba „Koje svojstvo štiti napadnutoga?” nudi tri svojstva kao izbor, manji font.
- 2026-11-27 (v1.3): simulacija pogađanja ulaza i kolizije prikazuje algoritam: pogađanje ulaza uspoređuje svaki sažetak samo s ciljem, kolizija sa svim spremljenima; trake mjere usporedbe (pokušaji prema k(k − 1)/2 parova) na istoj ljestvici 2ⁿ.
- 2026-11-27 (v1.2): vizualna dorada na zahtjev nastavnika. Šest simulacija sa stvarnim SHA-256 (vlastita sinkrona implementacija, provjerena prema Node `crypto`) i stvarnim potpisima (WebCrypto Ed25519, rezervno ECDSA P-256); tri zamjenjuju statične crteže (sažetak, izmjena bloka, Merkleov dokaz), tri su novi slajdovi (pogađanje ulaza i kolizija, potpisi, dvije grane). Crteži: veći tekst, bez potpisa unutar slike, stvarni skraćeni sažeci s bojom (ista boja = isti sažetak, isto u simulacijama), novi izgled blokova, panela i redaka; definicije kompaktne. Vremena preraspodijeljena, ukupno i dalje 110 min.
- 2026-11-27 (v1.1): slajd „Tri svojstva”: obrazloženje zašto je kolizija 2^128 (paradoks rođendana).
- 2026-11-26 (v1.0): prvi cjeloviti hrvatski nacrt (poglavlje, 40 slajdova, timing.json, 32 dijagrama u `assets/build_diagrams.py`).
