# 07 — Smart Contracts with Solidity

- Status: Croatian **draft** awaiting lecturer review; owner: coordinating agent
- Croatian title: Pametni ugovori u Solidityju
- Duration: 110 minutes (37 slides incl. title, attendance, references; three simulations, two exercises, one design challenge)
- Main question: Kako poslovna radnja postaje provjerljiva promjena stanja ugovora?
- Running example: *Budžet* (05) translated to Solidity as a bridge; then the **zajednički registar radova** (COURSE.md week 7) with organizations A (muzej), B (galerija), C (umjetnička udruga).
- Handoff: 08 tests, access control (address 0 in `prenesi`, co-ownership challenge) and front-running of `registriraj`.

## Files

- `chapter.hr.qmd`, `slides.hr.qmd`, `timing.json` (generated from the „Vrijeme:” lines)
- `code/Budzet.sol`, `code/Registar.sol`, `code/LokacijePodataka.sol` — lecture contracts
- `assets/build_diagrams.py` (21 diagrams), `assets/sol-lab.js` (simulations `trace`, `location`, `console`), `assets/solidity.xml` (KDE syntax definition; pandoc has no Solidity highlighting)
- `sources.md`, `illustrations.md`

## Verification

The three contracts compile with solc-js 0.8.39 and 0.9.0 and were executed on a local ganache chain (ethers v6), 2026-12-09: Budžet tx1/tx2, every revert in the slides, default values of `radovi(0)`, memory copy versus storage reference, the „prati stanje” exercise and nonce unchanged after a view call. The buggy exercise contract compiles with 0.9.0 (warning: unused local variable). Scripts were kept outside the repository.

## Unresolved (for lecturer)

- Tooling: Remix (Remix VM) chosen for the first deployment because nothing needs installing; the local project tool for 08 is still open (COURSE.md: approved tools/networks undecided).
- Solidity 0.9.0 was released 2026-12-08 (breaking). Code uses `pragma solidity >=0.8.27 <0.10.0;`. Check which compiler versions Remix offers before teaching; not confirmed from Remix docs.
- Exact minimum version for `require(bool, CustomError)` with the default pipeline not established; the docs' examples use `>=0.8.27`.
- Remix docs do not state where receipts are shown; „terminal” is from experience — check live.
- Identifiers have no diacritics (`Budzet`, `sazetak`): Solidity allows only ASCII identifiers.
- New provisional terms in `references/terminology.md`.
- English files untouched until Croatian review.

## Changelog

- 2026-12-09 (v1.0): prvi cjeloviti hrvatski nacrt (poglavlje, 37 slajdova, timing.json, 21 dijagram, tri simulacije, kod ugovora u code/).
- 2026-12-16 (v1.1): bilješka i poglavlje: require nakon oduzimanja odbija i ispravne isplate; „Građa ugovora”: funkcije nisu jedini način čitanja stanja; „Postavljanje u Remixu” usklađeno s Remixom 2.6.20 (Transact/Call, odabir ugovora Registar, broj računa izostavljen).
