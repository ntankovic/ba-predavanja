# 09 — Web3 Application Development

- Status: Croatian **draft** awaiting lecturer review; owner: coordinating agent
- Croatian title: Razvoj Web3 aplikacija
- Duration: 110 minutes (38 slides incl. title, attendance, references; three simulations, two exercises, design challenge)
- Main question: Kako korisnikov klik postaje potpisana transakcija?
- Running example: the **zajednički registar radova** from 08, now with a browser frontend (`code/app/`, Vite + ethers 6) that connects a wallet (EIP-1193), checks the chain (31337), lists works from `Registriran` events, registers a file hash and shows every transaction state and error.
- Tooling: Hardhat 3.25 (`hardhat node`, Ignition `--network localhost`), Vite 8, ethers 6.17; local chain only, no real funds, no seed phrases.
- Handoff to 10: the registry stores only the file hash; where do the poster image and description live (IPFS).

## Files

- `chapter.hr.qmd`, `slides.hr.qmd`, `timing.json` (generated from the „Vrijeme:” lines)
- `code/` — Hardhat project (no `node_modules`): `contracts/Registar.sol` (from 08), `test/Registar.ts` (6 tests), `ignition/modules/Registar.ts`, `app/{index.html,main.js,registar.js}`; `npm run app` starts the frontend
- `assets/build_diagrams.py` (13 diagrams), `assets/web3-lab.js` (simulations `abi`, `tx`, `events`), `assets/solidity.xml`
- `sources.md`, `illustrations.md`

## Verification

2026-12-10, Node 22.23.4: `npx hardhat test` — 6 passing. Frontend driven in headless Chrome against a local `hardhat node` through a test EIP-1193 wallet that logs JSON-RPC traffic: connect, registration (block 2, status 1), duplicate (`VecRegistriran` decoded, nothing sent), rejected signature (4001 → `ACTION_REJECTED`), second registration, HTML in a name shown as text, wrong network (11155111) refused; no JavaScript errors. RPC values on the slides (`eth_chainId`, `eth_call` of `vlasnikRada(1)`, the `NepostojeciRad(9)` error data, the unknown-selector message), the signed raw transaction (fields, hash equal to the node's) and the front-running outcome (status 0, `CALL_EXCEPTION`) are real runs. Selectors and topic0 computed with ethers. Simulations driven in headless Chrome; `just browser-check 09-web3 hr` PASS (38 slides).

## Unresolved (for lecturer)

- The test wallet forwards `eth_sendTransaction` to the node's unlocked accounts; a real wallet signs locally and sends `eth_sendRawTransaction` (said on slide and in chapter). The front-end was not tried with MetaMask or another real wallet; the shape of error data (`e.data`) may differ between wallets.
- MetaMask docs give chain ID 1337 for a local Hardhat network; Hardhat 3.25 returns 31337 (measured). Recheck with the wallet used in class.
- EIP-3326 (`wallet_switchEthereumChain`) is Stagnant; described as widely supported without a citation for that.
- Testnet deployment (Sepolia, `hardhat keystore`) is only described; `hardhat.config.ts` has no `sepolia` network. Use only if the lecturer approves a testnet (COURSE.md).
- Simplifications: the events simulation treats a block as final after 2 newer blocks (said in the simulation and notes); the transaction simulation uses fixed numbers from one run.
- English files untouched until Croatian review.

## Changelog

- 2026-12-10 (v1.0): prvi cjeloviti hrvatski nacrt: poglavlje, 38 slajdova, 13 dijagrama, tri simulacije, sučelje u `code/app/` provjereno u pregledniku.
- 2026-12-16 (v1.1): simulacija kodiranja: promjena naziva mijenja i duljinu i podatke te može dodati riječ; ponovno izgrađeni slajdovi i PDF sada sadrže i izmjene izvora od 2026-12-10 (prikaz radova iz događaja bez dvostrukih redaka).
