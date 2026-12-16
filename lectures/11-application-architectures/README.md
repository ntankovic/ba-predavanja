# 11 — Blockchain Application Architectures

- Status: Croatian **draft** awaiting lecturer review; owner: lecture 11 authoring agent
- Croatian title: Arhitekture blockchain aplikacija
- Duration: 110 minutes (40 slides incl. title, attendance, references; three simulations, two exercises)
- Main question: Koji dio aplikacije treba zajednički konsenzus, a koji ne?
- Method used throughout: who must agree, who may change it, what if its operator lies or disappears, what it costs. Four placements: contract state, off-chain with a digest, derived from the blockchain, operator's own database.
- Running example: the **zajednički registar radova** with the contract from lecture 10 (unchanged copy), plus an event indexer with HTTP search and a client check against the contract.
- Tooling: Hardhat 3.25, ethers 6.17, Vite 8, Node.js ≥ 22.13 with built-in `node:sqlite` (still experimental, prints a warning); local node only, no real funds.
- Handoff to 12: does this application need a blockchain at all, and at what cost (L1, L2, ordinary database).

## Files

- `chapter.hr.qmd`, `slides.hr.qmd`, `timing.json` (matches the „Vrijeme:” lines)
- `code/`: Hardhat project (no `node_modules`)
  - `contracts/Registar.sol` (from 10), `contracts/PretragaUUgovoru.sol` (gas measurement only)
  - `indekser/indekser.js` (blocks and events into SQLite, reorganization rollback), `indekser/posluzitelj.js` (`GET /radovi?trazi=`)
  - `app/provjera.js` (client check), `app/index.html`, `app/pretraga.js` (search page); registration and IPFS forms stay in lecture 10's `code/app`
  - `scripts/pokaz.ts` (seven-step demo in one command), `test/Indekser.ts` (6 tests)
- `assets/build_diagrams.py` (19 diagrams), `assets/arch-lab.js` (simulations `place`, `index`, `dao`)
- `sources.md`, `illustrations.md`

## Running the code

`npm install`, `npm test`, `npm run pokaz`. Live version in four terminals: `npx hardhat node`; `npx hardhat ignition deploy ignition/modules/Registar.ts --network localhost`; `npm run indekser`; `npm run app`. The indexer keeps its database in memory and starts empty on every run. Register works through the lecture 10 frontend or a script.

## Verification (2026-12-16)

- `npx hardhat test`: 6 passing (search, two transfers in one block, lag versus wrong data, omission, reorganization, search gas).
- `npm run pokaz`: output quoted on the slide „Provjera odgovora u ugovoru” and in the reorganization figure (digests change between runs).
- Indexer server and search page driven in headless Chrome against a local Hardhat node, including an HTML-like title shown as text and an unavailable indexer.
- Simulations driven through normal paths, extremes, reset and repeated clicks; no JavaScript errors.
- Displayed gas: `registriraj` 161 538, `prenesi` 29 651; search 53 651 / 314 393 / 2 921 705 for 10 / 100 / 1000 works; about 5800 works at the transaction gas cap is an extrapolation.

## Unresolved (for lecturer)

- New terms are provisional and proposed for `references/terminology.md` (indekser, preostalo povjerenje, pozadinska usluga, provjerljiva potvrda, zalog, snimka, opskrbni lanac and others).
- The contract is a copy of lecture 10's; compare again if lecture 10 changes.
- A DAO that replaces the administrator and an on-chain digest of transport measurements are architecture scenarios only; neither is implemented.
- The client check needs the node to keep the state of the block named by the index (Geth: about 128 recent blocks).
- English files untouched until Croatian review.

## Promjene

- 2026-12-16 (v1.0): prvi cjeloviti hrvatski nacrt: poglavlje, 40 slajdova, 19 dijagrama, tri simulacije, indekser s provjerom odgovora i šest testova.
