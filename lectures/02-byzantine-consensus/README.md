# 02 — Konsenzus i problem bizantskih generala

- Status: hrvatska verzija pregledana i **spremna** (nastavnik, 2026-11-26); owner: coordinating agent (2026-10-27).
- Engleski izvori (`slides.qmd`, `chapter.qmd`) ostaju planski predlošci; prijevod nakon pregleda hrvatskog sadržaja.
- Trajanje: **120 minuta**, uključujući dvije vježbe, raspravu i ponavljanje.
- Opseg: 59 slajdova uključujući naslov, ishode, animaciju kvoruma u šest koraka, dvije simulacije i literaturu.
- `chapter.hr.qmd` je cjelovita skripta; `slides.hr.qmd` izvedeni su sažeci s bilješkama i vremenom za svaki slajd. `timing.json` evidentira intervale.
- Glavno pitanje: Kako postići dogovor ako neki sudionici lažu, a identiteti se mogu stvarati?
- Primjer: isti budžet kao u 01 (F:100, T1 = 80 iz F na X, T2 = 60 iz F na Y, stanje v7); A se ponaša bizantski; dodaje se organizacija D; u drugom dijelu strana M s tri identiteta.
- Predznanje: predavanje 01 (model, replike, spor i zaustavljen čvor, bizantsko ponašanje, „dva od tri”).

## Ishodi

1. Razlikovati dogovor, valjanost i okončanje te ih povezati sa sigurnošću i živošću.
2. Objasniti kako model vremena određuje što protokol može jamčiti (FLP intuicija).
3. Izračunati i obrazložiti n ≥ 2f + 1 uz padove i n ≥ 3f + 1 uz bizantske članove.
4. Objasniti Sybil napad: broj identiteta nije broj neovisnih članova.
5. Obrazložiti zašto klasični BFT sam ne rješava otvorenu mrežu.

## Tijek i trajanje

| Slajdovi | Tema | Minute |
|---|---|---:|
| 1–4 | Naslov, gdje smo stali, dva pitanja, ishodi | 8 |
| 5–11 | Zadatak konsenzusa: dogovor, valjanost, okončanje, sigurnost/živost, vježba, model | 22 |
| 12–14 | Modeli vremena i FLP | 11 |
| 15–18 | Kvorum, n ≥ 2f + 1, vježba, presjek uz lažljivca | 14 |
| 19–26 | Bizantski generali, n ≥ 3f + 1, četiri organizacije, prag po modelu, BFT i cijena | 26 |
| 27–32 | Članstvo, otvorena mreža, Sybil napad, ograničavanje identiteta, usporedba | 16 |
| 33–37 | Ponavljanje, protuprimjeri, sažetak, otvoreno pitanje, literatura | 13 |

## Granice sadržaja

Model vremena, kvarova, broja neispravnih, članstva i potpisa naveden je prije pragova. FLP je prikazan kao rezultat za potpuno asinkroni deterministički model, ne kao nemogućnost konsenzusa općenito. Pragovi su vezani uz model (DLS 1988, Tablica I). BFT pretpostavke odvojene su od otpornosti na Sybil napad u otvorenoj mreži. Potpise samo imenujemo (predavanje 03); Bitcoin se ne spominje, a cijena po identitetu najavljuje se kao tema predavanja 04. PBFT se prikazuje samo kao shema faza, bez detalja promjene pogleda.

## Pregled

Status ostaje `draft` do nastavnikova pregleda hrvatskog sadržaja. Provjereno: izgradnja HTML slajdova i PDF poglavlja; svih 37 slajdova vizualno u headless Chromeu (bez prelijevanja); svih 22 stranice PDF-a; nema nedostajućih znakova u PDF-u (≥ je u poglavlju zapisan kao matematika). `just browser-check` nije pokrenut jer `.tools/qa-venv` ne postoji.

Otvoreno za nastavnika:
- Pojmovi u `references/terminology.md` dodani su kao *provisional* (dogovor, valjanost, okončanje, sigurnost, živost, kvorum, djelomično sinkroni model, Sybil napad, BFT, ispravan član, otvorena mreža).
- Randomizirani protokoli (okončanje s vjerojatnošću 1) spomenuti su bez izvora; ako ostaje, dodati Ben-Or (1983).
- Valjanost je definirana aplikacijski („valjan prijedlog nekog člana”); DLS koristi jaku jednoglasnost — razlika je navedena u skripti.

## Promjene

- 2026-10-27 (v1.0): prvi cjeloviti hrvatski nacrt (poglavlje, 37 slajdova, timing.json, 26 dijagrama u `assets/build_diagrams.py`).
- 2026-10-27 (v1.1): ishodi s *safety*/*liveness*, objašnjenjem FLP-a i BFT-a kao protokola za konsenzus.
- 2026-10-27 (v1.2): „FLP” pod navodnicima (inicijali autora) u naslovima, tekstu, tablici i slici.
- 2026-10-27 (v1.3): Definicija 2.1 prema Dwork, Lynch i Stockmeyer (1988), §2.4; „završavanje” → „okončanje”; valjanost: formalna inačica u definiciji, aplikacijska na slajdu 7.
- 2026-10-27 (v1.4): slika maknuta sa slajda s definicijom (ostaje u poglavlju); redak valjanosti na slici „Sigurnost i živost” usklađen s definicijom.
- 2026-10-27 (v1.5): varijable i izrazi (n, f, n ≥ 3f + 1 …) u stilu `.expr`.
- 2026-10-27 (v1.6): „Tri modela vremena” kao prostorno-vremenski dijagram; GST objašnjen na slajdu i u poglavlju.
- 2026-10-28 (v1.7): novi slajd „GST: pretpostavka za dokaz, ne postavka mreže” sa slikom rastućeg isteka roka.
- 2026-10-28 (v1.8): natpisi kosih strelica na slikama bizantskih generala uz strelicu, s bijelim rubom.
- 2026-10-28 (v1.9): slajd ishoda u stilu WA („Ishodi i predznanje”, Bloomove razine, predznanje).
- 2026-10-28 (v1.10): upućivanja na predavanja 03 i 04 punim riječima na slici i potpisu otvorenog pitanja.
- 2026-10-28 (v1.11): oznake stanja S₇/S₈ umjesto verzija v7/v8 (čipovi, slike, poglavlje).
- 2026-10-28 (v1.12): novi slajd „GST: pretpostavka za dokaz, ne postavka mreže” (growing-timeouts) i „Što model vremena mijenja u algoritmu” (timing-algorithms): sinkroni algoritam istek roka koristi kao dokaz pada, djelomično sinkroni samo za novi krug, a odlučuje kvorumom 2f + 1. Ukupno 39 slajdova, 110 min.
- 2026-10-28 (v1.13): slajd 2 „Evidencija prisutnosti” s QR kodom iz predavanja 00 (bit.ly/bc-tu-sam); naslov i QR dijele prvu minutu (0,5 + 0,5 min).
- 2026-10-29 (v1.14): transakcije tx₁/tx₂ umjesto T1/T2 na slajdovima, u poglavlju i na slikama (čip `.tx`; `version_chips.py` preuzet iz 01).
- 2026-11-03 (v1.15): „sinkronija” nije hrvatska riječ (nastavnik). Zamijenjena je s „djelomično sinkroni model” (*partial synchrony*), a gdje je riječ o vremenu, s „vremenske pretpostavke” (slajdovi, poglavlje).
- 2026-11-03 (v1.16): „Kvorum: dovoljno glasova za odluku”: umjesto apstraktnog „Dva kvoruma moraju dijeliti poštenog člana” slajd navodi „Uvjet sigurnosti: svaka dva moguća kvoruma dijele poštenog člana”, upućuje na kvorume {A, B} i {B, C} sa slike (zajednički je B) te ih suprotstavlja predavanju 01 (ondje je zajednički član A glasao dvaput). Slika je smanjena na 680 px, a poglavlje je usklađeno.
- 2026-11-03 (v1.17): slika quorum-majority više ne sugerira da je B glasao za oba prijedloga. Sada prikazuje ishod: B glasa samo za tx₁, pa je kvorum za tx₁ (A + B) skupljen, a za tx₂ ostaje samo C i kvorum je nepotpun. Potpis glasi „Dvije većine od tri dijele člana; pošten član omogućuje samo jednu odluku”.
- 2026-11-03 (v1.18): kako znamo da kvorumi dijele poštenog člana. „Uz padove” sada kaže da ne znamo koji članovi padaju, nego samo koliko ih najviše može pasti (f), te bira n i kvorum u dva koraka (živost: čekamo n − f; sigurnost: presjek n − 2f). „Zašto većina ne pomaže uz lažljivca” se nadovezuje na to („uz padove je bio dovoljan jedan zajednički član”), a „Uz bizantske članove” ponavlja ista dva koraka uz stroži uvjet presjeka. Slajd „Kvorum” nije mijenjan, a crash-threshold je smanjen na 740 px. Poglavlje je usklađeno.
- 2026-11-03 (v1.19): „Kad bizantski član šuti”: dodana je rečenica da f broji sve neispravne članove (pad poštenog člana troši isti f kao laž) i da sustav, kad su neispravna dva, staje, ali ne donosi proturječne odluke. Primjer (A laže, B padne) i napomena o trajnom zapisu glasa nalaze se u bilješkama i poglavlju.
- 2026-11-04 (v1.20): novi slajd „Ponavljanje: kvorumi u šest scena” nakon „Kad bizantski član šuti”: interaktivna animacija (`assets/quorum-anim.js`, ugrađena u deck) sa šest vođenih scena (fragmenti, strelice i daljinski upravljač) i slobodnim načinom rada (n, f, klik mijenja stanje člana). +4 min, ukupno 114 min; timing.json, bilješke i poglavlje su pomaknuti.
- 2026-11-04 (v1.21): animacija kvoruma ne kreće sama. Svaka scena najprije miruje s pitanjem („Koliko će glasova dobiti tx₁, a koliko tx₂?”); prva strelica pokreće glasanje, druga prelazi na sljedeću scenu (12 fragmenata). Sigurnost, živost i ishod prikazuju se tek kad animacija završi.
- 2026-11-04 (v1.22): animacija kvoruma bez središnje kutije s glasovima. Svaki član svima šalje glas i sam broji primljene glasove (brojač ispod čvora), odlučuje kad vidi kvorum („odlučuje tx₁”, obrub u boji prijedloga), a ishod je globalni konsenzus ispravnih članova. Lažljivac je dvoličan (B-u šalje tx₁, C-u tx₂). Glasovi putuju sporije (2 s). Bilješke i poglavlje su usklađeni.
- 2026-11-04 (v1.23): u animaciji se vrste poruka razlikuju oblikom: prijedlog putuje kao pilula s natpisom tx₁/tx₂, a glas kao točka (glas lažljivca ima crveni obrub). Iznad grafa je natpis faze („1 · prijedlozi”, „2 · glasovi”), a ispod legenda.
- 2026-11-04 (v1.24): animacija je podijeljena na šest slajdova „Kvorumi korak po korak (1/6–6/6)” i slajd „Kvorumi: slobodno istraživanje”. Svaka scena ide korak po korak (pitanje, prijedlozi, glas po glas, ishod); strelica izvodi jedan korak, animacija stane, a tekst kaže što se dogodilo i što slijedi. Točkice pokazuju korake scene. „Uz padove” sada kaže: „Toleriramo padove, ali svi su članovi pošteni.” Ukupno 117 min (+3).
- 2026-11-04 (v1.24): „Literatura za produbljivanje” preimenovana je u „Dodatna literatura”, kao u predavanju 01.
- 2026-11-04 (v1.25): poruke prema palom članu i dalje se šalju, ali ne stižu: prijedlog ili glas stane pred čvorom uz crveni ×, a tekst kaže „C je pao: poruke prema njemu ne stižu.”
- 2026-11-04 (v1.26): animacija: uz svaki čvor nalazi se okvir „memorija”, u koji primljeni prijedlozi ulete i ostanu (predlagatelj svoj prijedlog ima od početka). „Problem bizantskih generala”: umjesto neobjašnjenih IC1/IC2 piše „Uvjet 1/2”, uz napomenu da ih rad naziva IC1 i IC2 (*interactive consistency*).
- 2026-11-04 (v1.27): potpisi ispod slika su diskretni sivi opisi u kurzivu (19 px), kao u predavanju 01.
- 2026-11-11 (v1.28): valjanost u Definiciji 2.1 usklađena s DLS 1988, §2.4, str. 295 (provjereno na skenu): „ispravan član koji odluči, odluči v”. Slajd „Valjanost: dogovor nije dovoljan”: umjesto „stroža inačica” piše aplikacijska valjanost, koja vrijedi i kad se prijedlozi razlikuju i čuva nenegativan saldo. Bilješke i poglavlje objašnjavaju zašto nije stroža od jednoglasnosti i kako s dogovorom čuva invarijante. Vanjska valjanost (Cachin i sur. 2001) potvrđena je samo kao izraz iz sažetka; definicija ostaje otvorena u sources.md.
- 2026-11-11 (v1.29): Definicija 2.1 govori o prijedlogu („ima svoj prijedlog … npr. tx₁”), a valjanost glasi „ako svi članovi predlože istu vrijednost v”; izraz „počnu s istom vrijednošću” zvučao je kao zajedničko stanje. Bilješke i poglavlje razlikuju prijedlog od stanja S₇.
- 2026-11-11 (v1.30): slika „properties” (Sigurnost i živost): naziv i opis poravnati ulijevo u stupce, kategorija (sigurnost/živost) kao obojena pilula desno.
- 2026-11-11 (v1.31): ispred Definicije 2.1 dodana su tri slajda: „Što sve može poći krivo?” (4 loša ishoda), „…i nekoliko zamki” (4 granična ishoda) i „Od pogrešnih ishoda do pravila igre”, iz kojih studenti izvode dogovor, valjanost, okončanje, nepromjenjivost odluke i ograničenje na ispravne članove. Valjanost u Def. 2.1 sada je aplikacijska (valjan prijedlog nekog člana), a DLS jaka jednoglasnost navodi se kao klasičan, slabiji oblik. Vježba „koje svojstvo krši?” ima četvrti redak (determinističko pravilo nad različitim skupovima prijedloga krši dogovor). Skraćeni slajdovi koje scenariji sada pokrivaju; ukupno 119 min.
- 2026-11-11 (v1.32): okvir Definicije 2.1 na slajdu skraćen da stane (atribucija DLS-a i objašnjenje „ulazne vrijednosti” premješteni u bilješke; poglavlje zadržava punu inačicu).
- 2026-11-11 (v1.33): „…i nekoliko zamki”: stupac „Krši li pravila?”, redak 7 „još ne” (C mora na kraju odlučiti) i dodatak da dopušten ishod nije zajamčen: jamstvo ovisi o broju poštenih članova (uz n = 3 i bizantski A ne može). Isto u poglavlju.
- 2026-11-11 (v1.34): slajd „…i nekoliko zamki” uklonjen (nastavnik); „Od pogrešnih ishoda do pravila igre” umjesto redaka 5–8 ima točku „Uz to: odluka se donosi najviše jednom i ne mijenja se, a pravila vrijede samo za ispravne članove”. Poglavlje usklađeno; ukupno 117 min.
- 2026-11-11 (v1.35): slajd „Kvorum”: nova slika quorum-overlap (n = 3 kvorumi dijele B; n = 4 uz kvorum 2 nemaju zajedničkog člana, 140 iz 100) umjesto Vennova dijagrama; „Uz padove” u točki 2 navodi n = 4, f = 2 kao slučaj bez preklapanja, a bilješke i poglavlje izračun 2(n − f) − n = n − 2f na brojevima. quorum-majority se više ne koristi.
- 2026-11-11 (v1.36): nova interaktivna simulacija kvoruma (assets/quorum-sim.js, slajd „Simulacija: zašto se kvorumi moraju preklapati” nakon „Uz padove”): model padova, dva predlagatelja jedan za drugim, načini A (n = 5, q = 2, bez preklapanja) i B (n = 5, q = 3, presjek C), klizači n, f, q, pravilo čuvanja prihvaćene vrijednosti (isključivanjem se vidi da sam presjek nije dovoljan), ručni odabir kvoruma i padova, formule i vremenski slijed. „Uz padove” 4 → 3 min; ukupno 119 min. Uvjet sigurnosti na slajdu „Kvorum”: „barem jednog člana koji glasa samo jednom” umjesto „poštenog”.
- 2026-11-11 (v1.37): dogovor u Definiciji 2.1: „ispravni članovi (oni koji slijede protokol) smiju različito predlagati i glasati, ali ne smiju odlučiti različito”.
- 2026-11-11 (v1.38): valjanost u Definiciji 2.1: „odluka je jedan od ponuđenih prijedloga i u skladu je s pravilima aplikacije (npr. pokriće)”.
- 2026-11-11 (v1.39): novi slajd „Kako izgleda dogovor bez koordinatora?” ispred „Što sve može poći krivo?”: tri koraka (prijedlog svima, glas svima, lokalna odluka istim algoritmom) i slika local-views s različitim memorijama A, B i C; pitanje koliko glasova čekati. Skraćeni „Dva pitanja” (1 min), „Što sve može poći krivo?” (2 min) i vježba (3 min); ukupno 119 min.
- 2026-11-24/25 (v1.40–v1.49), primjedbe nastavnika: „Gdje smo stali” kaže zašto je koordinator uklonjen i da B i C sami broje glasove (slika recap s oznakama „sam broji”); „Što sve može poći krivo?” redak 1 imenuje račvanje stanja S₈/S₈′ (*fork* najavljen za predavanje 04); „Od pogrešnih ishoda…” razlikuje glas i odluku i kaže zašto treba valjanost; „Što FLP ne kaže” uvodi vođu koji se rotira (PBFT §4, provjereno). Slajd „Kvorum” podijeljen na četiri: definicija sa slikom quorum-sets (tri moguća kvoruma uz n = 3), primjer s lokalnim brojanjem glasova (quorum-overlap), „Svaka dva kvoruma” uz n = 4 i kvorum 2 (quorum-pairs: 6 kvoruma, 15 parova, 3 bez presjeka) i „Koji se kvorumi moraju preklapati i što to jamči” (n = 4, f = 1). Uvjet preklapanja napisan kao zahtjev pri izboru veličine kvoruma. „Uz padove” 3 → 2 min, simulacija 3 → 2 min, vježba „koliko padova” 3 → 2 min; ukupno 120 min.
- 2026-11-25 (v1.50): slajdovi 21–23 presloženi oko tvrdnje „svaka dva kvoruma dijele barem jednog poštenog člana”: „Nitko ne laže: n = 3 radi” (quorum-overlap), „Jedan lažljivac: n = 3 ne može raditi” (nova slika quorum-liar; kvorum 2 krši dogovor, kvorum 3 okončanje) i „Koji se kvorumi moraju preklapati i što to jamči” (n = 4, jedan lažljivac, kvorum 3). Slajd i slika quorum-pairs (n = 4, kvorum 2) uklonjeni. 
- 2026-11-25 (v1.51): kvorumi preslagani u tvrdnju i četiri primjera s istim A, B, C (nastavnik): „Koji se kvorumi moraju preklapati i što to jamči” (n = 3, kvorum 2) ispred „Uz padove”; iza njega „Primjer 1: padovi, n = 3, f = 0” (quorum-overlap) i „Primjer 2: padovi, n = 3, f = 1” (nova slika quorum-crash, C sivo); iza „Uz bizantske članove” „Primjer 3: lažljivci, n = 3, f = 0” (quorum-honest) i „Primjer 4: lažljivci, n = 3, f = 1” (quorum-liar, A crveno). Uklonjen slajd „Zašto većina ne pomaže uz lažljivca” i slika byz-overlap; poveznica premještena na „Problem bizantskih generala”. Pravilo boja: crveno samo lažljivac, sivo samo nedostupan član (popravljene slike quorum-sets, agreement-broken i silent-member). Ukupno 120 min.
- 2026-11-25 (v1.55–v1.57): simulacija kvoruma: uklonjen klizač q (kvorum je q = n − f − b); dodan klizač b (koliko smije lagati) i alat „laže” (crveno); član izvan kvoruma više nije siv (sivo samo pao); zapisnik navodi članove koji odgovaraju kasnije; novi scenariji C (lažljivac, n = 3) i D (lažljivac, n = 4); provjera sigurnosti n ≥ 2f + 3b + 1 (autorski izvod, ne citat). Lažljivac samo niječe i glasa za oba; izmišljanje vrijednosti nije modelirano.
