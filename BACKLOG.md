# Backlog

Ideje i zadaci koje je nastavnik odgodio. Stavka se ne radi dok je nastavnik ne pokrene.

## Praćenje dokle se stiglo s predavanjima (redovni i online studenti)

Dodano 2026-10-28; nastavnik: „za sada ništa od ovoga”.

Cilj: za svaku grupu znati zadnji obrađeni slajd i od kojeg slajda nastaviti.

- **Ručno:** `just stop <predavanje> <grupa> <slajd> "<bilješka>"` upisuje redak u `teaching-log.md`/`.json` (datum, grupa, predavanje, broj i naslov slajda, verzija decka); `just where` ispisuje gdje svaka grupa nastavlja. Bilježiti naslov, ne samo broj, jer se brojevi mijenjaju kad umetnemo slajdove.
- **Automatski u decku:** `schedule.json` s terminima grupa; deck u terminu nastave pri svakom prelasku slajda bilježi grupu, zadnji i najdalji slajd. Pri sljedećem otvaranju u terminu iste grupe pokazuje traku „prošli put do …, nastavi →”; izvan termina ne bilježi ništa.
  - Razina 1: localStorage u pregledniku (radi offline, ali samo na računalu s kojeg se predaje).
  - Razina 2 (preporuka): `just present <predavanje>` pokreće lokalni poslužitelj koji prikazuje deck i upisuje prelaske u `teaching-log.json`, pa `just where` i agent vide stanje.
- **Alternativa:** stranica za praćenje (Artifact s bazom) za upis s mobitela.

Potrebno prije izrade: termini redovnih i online studenata (dan, sat), predaje li se s istog računala i iz istog decka, odabir razine.

## Otvorene odluke i provjere za predavanja 05–07

Dodano 2026-12-09. Prikupljeno iz README datoteka predavanja 05, 06 i 07 nakon izrade hrvatskih nacrta. Stavke se rješavaju pri nastavnikovu pregledu ili prije izvedbe; nakon rješenja ažurirati README predavanja i ovdje ih prekrižiti.

### Odluke nastavnika

- [ ] **Novi pojmovi (05–07):** odobriti ili zamijeniti retke označene *provisional (05)*, *(06)* i *(07)* u `references/terminology.md`. Npr. „izvješće o izvršavanju” (*receipt*), „naknada za prioritet”, „vanjski račun”, „utor”, „glas validatora” (*attestation*), „curenje neaktivnosti”, „odgovorna sigurnost”, „preslikavanje” (*mapping*), „podaci poziva” (*calldata*), „preduhitrivanje” (*front-running*).
- [x] ~~**Alat za lokalni razvoj od 08 nadalje**~~ — odlučeno 2026-12-10: **Hardhat** (testovi u JavaScriptu/TypeScriptu s ethers, isti jezik kao frontend u 09). Remix ostaje za prvo postavljanje u 07.
- [ ] **Tekući primjer od 07:** zajednički registar radova (A muzej, B galerija, C umjetnička udruga) potvrditi kao primjer za 08–12.
- [ ] **Imena u kodu bez dijakritika** (`Budzet`, `sazetak`), jer Solidity dopušta samo ASCII: potvrditi konvenciju.
- [ ] **Skripte za provjeru ugovora** (solc 0.8.39 i 0.9.0, ganache, ethers): sada su izvan repozitorija. Odlučiti treba li ih dodati u `lectures/07-solidity/code/` kako bi se provjera mogla ponoviti (traži npm pakete).
- [ ] **Engleski prijevod 04–07:** počinje tek nakon pregleda hrvatskih verzija; datoteke `slides.qmd` i `chapter.qmd` nisu dirane.

### Provjere prije izvedbe (ovise o inačicama i nadogradnjama)

- [ ] **05 – cijene gasa:** u `execution-specs` se razvija buduća nadogradnja (grana `bogota`) koja mijenja osnovni trošak transakcije (21 000 → 12 000) i hladni pristup računu (2600 → 3000). Provjeriti koje su nadogradnje aktivne. O tome ovise primjeri 50 141, 23 710 i 28 730 gasa i simulacija EVM-a.
- [ ] **05 – ograničenje gasa bloka:** trenutačnu vrijednost nije bilo moguće potvrditi, pa se namjerno ne navodi. Po želji dodati broj s datumom.
- [ ] **06 – blobovi:** cilj 6 i najviše 9 blobova po bloku (Pectra, EIP-7691) mijenja se nadogradnjama. Provjeriti.
- [ ] **06 – konstante iz specifikacije konsenzusa:** stranice `ethereum/consensus-specs` vratile su 404. Vrijednosti dolaze s ethereum.org i iz EIP-ova (1/4096, dan 18, dan 36, curenje nakon 4 epohe). Provjeriti izravno u specifikaciji.
- [ ] **06 – najveći efektivni ulog:** stranica ethereum.org *Block proposal* još navodi 32 ETH, a EIP-7251 (Pectra) 2048 ETH. Slajdovi koriste 2048; provjeriti je li ethereum.org ispravljen.
- [ ] **07 – Solidity 0.9.0** (izašao 2026-12-08, ruši kompatibilnost): provjeriti koje inačice nudi Remix. Kod koristi `pragma solidity >=0.8.27 <0.10.0;`.
- [ ] **07 – najmanja inačica za `require(bool, CustomError)`** sa zadanim načinom prevođenja: nije utvrđena (dokumentacija u primjerima koristi `>=0.8.27`).
- [ ] **07 – terminal u Remixu:** dokumentacija ne kaže gdje se prikazuju izvješća i događaji. Provjeriti uživo.

### Svjesna pojednostavljenja (navedena u bilješkama; zadržati ili promijeniti)

- [ ] **05:** simulacija EVM-a nema odabir funkcije, a ključ pohrane je sama adresa. Sažeci stanja su SHA-256, a Ethereum koristi Keccak-256 i Merkle Patricia stablo.
- [ ] **06:** u simulaciji finalnosti ulog izvan mreže smanjuje se 10 % po epohi, a stvarna kazna raste s vremenom. Brojevi u dijagramu curenja su ilustrativni.
- [ ] **07:** sažeci u konzoli registra su keccak256 imena datoteka, a ne sadržaja. Gas se u simulacijama ne modelira.

### Otvoreno za 08 (najavljeno u 07)

- [x] ~~Provjera adrese 0 u `prenesi`, preduhitrivanje kod `registriraj`, testovi ugovora~~: riješeno u nacrtu 08 (2026-12-10). Izazov suautorstva spominje se samo u bilješkama vježbe; nije razrađen kodom.

## Otvorene odluke i provjere za predavanje 08

Dodano 2026-12-10 nakon izrade hrvatskog nacrta 08 (detalji u `lectures/08-contract-security/README.md`).

- [x] ~~**Novi pojmovi (08)**~~ — odobreno 2026-12-10: 8 prijedloga prihvaćeno; promjene: „model napadača”, „pokrivenost testovima”, *oracle* i *commit-reveal* bez prijevoda (vidi `references/terminology.md`).
- [ ] **Računala u praktikumu:** Hardhat 3 traži Node.js 22.13 ili noviji; prvi `npm install` preuzima oko 150 paketa i prevoditelj solc. Provjeriti prije izvedbe.
- [ ] **OpenZeppelin:** inačica 5.6.1 označava `ReentrancyGuard` zastarjelim u korist `ReentrancyGuardTransient` (v6.0). Provjeriti stanje prije izvedbe.
- [ ] **The DAO kao ponovni ulazak:** tvrdnja je iz sažetka stranice ethereum.org, a ne iz doslovnog citata; po želji dodati primarni izvor.
- [ ] **Pojednostavljenja u 08:** simulacija i test preduhitrivanja slažu transakcije samo po naknadi za prioritet; nadogradnja preko posrednika prikazana je samo dijagramom, bez koda.

## Otvorene odluke i provjere za predavanje 09

Dodano 2026-12-10 nakon izrade hrvatskog nacrta 09 (detalji u `lectures/09-web3/README.md`). Pregled pojmova i sadržaja dogovoren za kraj, zajedno s ostalim predavanjima.

- [ ] **Novi pojmovi (09):** 10 redaka u `references/terminology.md` (*provisional*), npr. „sučelje” za *frontend* (razlikovati od `interface` iz 07), „fraza za oporavak”, „RPC čvor”, „potpisnik”, „zapis; tema”, „spremište ključeva”.
- [ ] **Stvarni novčanik:** sučelje je provjereno testnim EIP-1193 novčanikom, ne MetaMaskom ili drugim stvarnim novčanikom. Prije izvedbe probati odabrani novčanik: povezivanje, odbijanje (4001), oblik podataka greške (`e.data`) za `VecRegistriran`.
- [ ] **Identifikator lokalnog lanca:** dokumentacija MetaMaska navodi 1337, Hardhat 3.25 vraća 31337. Provjeriti s novčanikom koji se koristi na nastavi.
- [ ] **Testna mreža:** slajd „Testna mreža i ključevi” samo opisuje Sepoliju i `hardhat keystore`; `code/hardhat.config.ts` nema mrežu `sepolia`. Odlučiti smije li se testna mreža koristiti na nastavi (COURSE.md, odobreni alati i mreže).
- [ ] **EIP-3326:** status *Stagnant*; tvrdnja da ga novčanici široko podržavaju nema izvor.
- [ ] **Pojednostavljenja u 09:** u simulaciji događaja blok je konačan kad su iza njega dva bloka; simulacija transakcije koristi brojeve iz jednog pokretanja (blok 9), a dijagram „Od klika do bloka” blok 2.
- [ ] **Engleski prijevod 09:** nakon pregleda hrvatske verzije.

## Otvorene odluke i provjere za predavanje 10

Dodano 2026-12-16 nakon izrade hrvatskog nacrta 10 (detalji u `lectures/10-ipfs/README.md`).

- [ ] **Pregled hrvatskog nacrta 10** i novih pojmova u `references/terminology.md` (*provisional*), posebno „čišćenje pohrane”, „pristupnik”, „komad” i neprevedeni *pin*.
- [ ] **Aplikacija koristi izraz „lokalni lanac”**, kao u 09: zadržati ili promijeniti u oba predavanja.
- [ ] **IPFS na nastavi:** obični `ipfs daemon` spaja se na javnu mrežu i objavljuje CID-ove. Pripremiti izolirani čvor prije izvedbe.
- [ ] **Stvarni novčanik:** sučelje je provjereno samo testnim novčanikom.
- [ ] **Prije izvedbe:** ponovno provjeriti EIP-7825 i iznose gasa; trajanje zapisa u DHT-u, Filecoin, IPNS i `@helia/verified-fetch` nisu provjereni u primarnim izvorima.
- [ ] **Engleski prijevod 10:** nakon pregleda hrvatske verzije.

## Otvorene odluke i provjere za predavanje 11

Dodano 2026-12-16 nakon izrade hrvatskog nacrta 11 (detalji u `lectures/11-application-architectures/README.md`).

- [ ] **Pregled hrvatskog nacrta 11** i novih pojmova u `references/terminology.md` (*provisional*), posebno „preostalo povjerenje”, „pozadinska usluga” i „zalog”.
- [ ] **DAO i mjerenja iz prijevoza:** prikazani su samo kao arhitektura; ugovor `Registar` ima jednog stalnog administratora. Odlučiti je li to dovoljno.
- [ ] **Indekser:** odlučiti ostaje li na slajdovima uklanjanje zamijenjenih blokova ili se indeksiraju samo finalizirani blokovi.
- [ ] **Ovisnost o 10:** ako se promijene `Registar.sol` ili veličina primjera slike (909 250 B), uskladiti kopiju i brojeve u 11.
- [ ] **Prije izvedbe:** provjeriti doslovne citate u izvorima (većina je pročitana kroz izvatke); `node:sqlite` je još eksperimentalan; granica od oko 5800 radova izvedena je iz mjerenja na 10, 100 i 1000 radova.
- [ ] **Engleski prijevod 11:** nakon pregleda hrvatske verzije.
