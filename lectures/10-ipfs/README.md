# 10 — Decentralized Storage and IPFS

- Status: Croatian **draft** awaiting lecturer review; owner: coordinating agent
- Croatian title: Decentralizirana pohrana i IPFS
- Duration: 110 minutes (42 slides incl. title, attendance, references; three simulations, two exercises, design challenge)
- Main question: Gdje čuvamo datoteke i velike podatke aplikacije?
- Running example: the **zajednički registar radova** from 09. The poster `plakat.png` and its description `metapodaci.json` live on IPFS; the contract keeps the keccak256 digest of the file and the CID of the metadata.
- Tooling: kubo 0.43.2 (three local nodes, private swarm), Hardhat 3.25, ethers 6.17, multiformats 14, Vite 8; no public IPFS network, no real funds.
- Handoff to 11: one page view of 1000 works needs 4001 requests; search needs an index outside the contract. Who runs it, may we trust it, and which part of the application needs shared consensus?

## Files

- `chapter.hr.qmd`, `slides.hr.qmd`, `timing.json` (matches the „Vrijeme:” lines)
- `code/` — Hardhat project (no `node_modules`): `contracts/Registar.sol` (09 plus `metapodaci`, `postaviMetapodatke`, `MetapodaciPostavljeni`), `test/Registar.ts` (8 tests), `ignition/modules/Registar.ts`, `app/{index.html,main.js,registar.js,ipfs.js}`, `ipfs/{plakat.png,ikona.png,metapodaci.json}`
- `assets/build_diagrams.py` (16 diagrams), `assets/ipfs-lab.js` (simulations `cid`, `dag`, `pin`), `assets/sucelje.png` (frontend screenshot)
- `sources.md`, `illustrations.md`

## Running the demo

Run `npm install`, then in separate terminals `npx hardhat node`, `npx hardhat ignition deploy ignition/modules/Registar.ts --network localhost`, `ipfs daemon` (gateway on 127.0.0.1:8080) and `npm run app`. Add the files with `ipfs add --cid-version=1 ipfs/plakat.png ipfs/metapodaci.json`. A default `ipfs daemon` joins the public network and announces its CIDs; for class use an isolated repository (own `IPFS_PATH`, empty `Bootstrap`, `AutoConf.Enabled=false`, mDNS off, swarm key).

## Verification

2026-12-16, Node 22.23.4, kubo 0.43.2 (archive checksum compared with the published SHA-512):

- `npx hardhat test` — 8 passing. Gas measured on Hardhat: 770 891 / 2 950 571 / 11 669 255 / 16 755 183 for 1 / 4 / 16 / 23 KiB of the poster in contract storage, out of gas for 24 KiB; `registriraj` 161 538, `postaviMetapodatke` 95 098. The 645 million for the whole poster is extrapolated.
- All CIDs, chunk sizes, the one-byte change and the 1 MiB chunking case recomputed with kubo. Retrieval, pinning, garbage collection, loss and recovery run on three nodes in a private swarm.
- Frontend driven in headless Chrome with a test EIP-1193 wallet: registration, linking metadata, non-owner refused, empty/malformed/mistyped/`dag-pb` CID refused before signing, tampered JSON, tampered image, gateway down.
- Simulations driven in headless Chrome; `cid` (7 inputs) and `dag` (10 inputs) compared with kubo.
- `just browser-check 10-ipfs hr` PASS (42 slides); every slide viewed with fragments shown; chapter PDF pages viewed.

## Unresolved (for lecturer)

- New terms are provisional, especially „čišćenje pohrane” (*garbage collection*), „pristupnik” (*gateway*), „komad” (*chunk*) and the untranslated *pin*.
- The frontend status text still says „lokalnim lancem 31337”, as in 09, pending the terminology decision.
- The frontend was not tried with a real wallet.
- Gas limits and costs depend on network upgrades; recheck EIP-7825 and the measurements before teaching.
- Simplifications: the `pin` simulation has no DHT or network delay; the frontend verifies only single-block metadata by CID and the image by the registry digest.
- English files untouched until Croatian review.

## Promjene

- 2026-12-16 (v1.0): prvi cjeloviti hrvatski nacrt: poglavlje, 42 slajda, 16 dijagrama, tri simulacije i sučelje koje provjerava sadržaj s IPFS-a.
