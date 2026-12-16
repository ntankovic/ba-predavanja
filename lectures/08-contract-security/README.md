# 08 — Smart Contract Design and Security

- Status: Croatian **draft** awaiting lecturer review; owner: coordinating agent
- Croatian title: Dizajn i sigurnost pametnih ugovora
- Duration: 110 minutes (39 slides incl. title, attendance, references; three simulations, two exercises)
- Main question: Što se događa kada nepouzdan poziv utječe na zajedničko stanje?
- Running example: the **zajednički registar radova** from 07, now a Hardhat project with tests, the address-0 fix and an administrator role (`oznaciSporan`); a separate, deliberately vulnerable fund (`FondRanjiv` + `Napadac`) next to the fixed one (`FondIspravljen`); `RegistarSObvezom` for commit-reveal.
- Tooling: Hardhat 3.25 (lecturer decision 2026-12-10), Mocha + ethers tests, Hardhat Ignition for deployment; local chain only.
- Handoff to 09: tested registry with a reproducible Ignition deployment; how a browser user signs a transaction (wallet, RPC, ABI, events).

## Files

- `chapter.hr.qmd`, `slides.hr.qmd`, `timing.json` (generated from the „Vrijeme:” lines)
- `code/` — Hardhat project (no `node_modules`): `contracts/Registar.sol`, `contracts/RegistarSObvezom.sol`, `contracts/fond/{FondRanjiv,FondIspravljen,Napadac}.sol`, `contracts/vjezba/NagradniFond.sol` (exercise with deliberate bugs), `test/*.ts` (15 tests), `ignition/modules/Registar.ts`
- `assets/build_diagrams.py` (17 diagrams), `assets/sec-lab.js` (simulations `reentry`, `split`, `front`), `assets/solidity.xml`
- `sources.md`, `illustrations.md`

## Verification

2026-12-10, Node 22.23.4: `npm install`, `npx hardhat test` — 14 passing (15 since 2026-12-16); `--coverage` 100 % lines; `ignition deploy` on the in-process chain. The red test output (address 0) and the 92.31 % coverage report on the slides are real runs (fix temporarily removed / transfer test not yet written). All contracts also compile with solc 0.9.0 without warnings. Simulations driven in headless Chrome; outcomes match the tests.

## Unresolved (for lecturer)

- The DAO = reentrancy: from a summary of ethereum.org, not a verbatim quote (see `sources.md`).
- OpenZeppelin 5.6.1 marks `ReentrancyGuard` deprecated in favour of `ReentrancyGuardTransient` (from the package source); recheck the version before teaching.
- Front-running simulation and test order transactions by priority fee only; real builders may order differently (said on slide and in notes).
- Proxy upgrade is shown only as a diagram; no upgradeable contract in `code/`.
- `npm install` downloads ~150 packages and the solc compiler on first run; check lab machines (Node ≥ 22.13) before the session.
- English files untouched until Croatian review.

## Changelog

- 2026-12-10 (v1.0): prvi cjeloviti hrvatski nacrt (poglavlje, 39 slajdova, timing.json, 17 dijagrama, tri simulacije, Hardhat projekt s 14 testova u code/).
- 2026-12-10 (v1.1): nastavnik odobrio pojmove 08; „model napadača”, „pokrivenost testovima”, *oracle* i *commit-reveal* bez prijevoda (poglavlje, slajdovi, dijagrami, simulacija).
- 2026-12-16 (v1.2): RegistarSObvezom: postojeća obveza više se ne može prepisati (ObvezaPostoji); prije je C ponovnim slanjem tuđe obveze mogao odgoditi otkrivanje i postati vlasnik. Dodan 15. test; slajd, dijagram, simulacija i poglavlje usklađeni, a tvrdnja „bez obzira na naknadu” ograničena.
