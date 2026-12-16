# Izvori — 11 Arhitekture blockchain aplikacija

Provjereno 2026-12-16. NISTIR 8202, smjernice EDPB-a i izvorni kod OpenZeppelina pročitani su izravno. Ostale stranice pročitane su alatom koji vraća izvatke stranice, pa doslovne citate prije objave treba još jednom usporediti s izvornikom.

| Izvor | Mjesto | Potkrijepljena tvrdnja |
|---|---|---|
| ethereum.org, Oracles <https://ethereum.org/developers/docs/oracles/> | uvod; oracle problem | „Oracles are applications that source, verify, and transmit external information”; ispravnost, dostupnost, poticaji |
| ethereum.org, DAO <https://ethereum.org/dao/> | uvod | „A DAO is a collectively-owned organization working towards a shared mission” |
| ethereum.org, DeFi <https://ethereum.org/defi/> | uvod; zajmovi | „In DeFi, a smart contract replaces the financial institution in the transaction”; zalog |
| The Graph, About <https://thegraph.com/docs/en/about/> | uvod | „Blockchains are optimized for writing and verifying transactions, not for reading or analyzing them” |
| EIP-234 (Final) <https://eips.ethereum.org/EIPS/eip-234> | Abstract; Rationale | filtar zapisa prema sažetku bloka |
| EIP-7825 (Final) <https://eips.ethereum.org/EIPS/eip-7825> | Abstract | najviše 16 777 216 gasa po transakciji |
| Geth, Archive mode <https://geth.ethereum.org/docs/fundamentals/archive> | path-based | trajno stanje 128 blokova iza vrha |
| Node.js 22, SQLite <https://nodejs.org/docs/latest-v22.x/api/sqlite.html> | History | `node:sqlite` bez zastavice od 22.13.0, i dalje eksperimentalan |
| EIP-20, EIP-721 (Final) <https://eips.ethereum.org/EIPS/eip-20>, <https://eips.ethereum.org/EIPS/eip-721> | specifikacija | `balanceOf`; `ownerOf`, događaj `Transfer` |
| OpenZeppelin Contracts 5.6.1, `GovernorCountingSimple.sol`; Governance <https://docs.openzeppelin.com/contracts/5.x/governance> | `_quorumReached`, `_voteSucceeded`; snimke | kvorum = za + suzdržan; za > protiv; glasovi iz prošle snimke |
| W3C, Verifiable Credentials Data Model v2.0 (Recommendation, 2025-05-15) <https://www.w3.org/TR/vc-data-model-2.0/> | terminologija | „Verifiability of a credential does not imply the truth of claims encoded therein” |
| ENS, Primary Names <https://docs.ens.domains/web/reverse> | reverse resolution | ime prema adresi treba provjeriti i u suprotnom smjeru |
| EDPB, Guidelines 02/2025, v2.0 (2026-07-07) <https://www.edpb.europa.eu/system/files/2026-07/edpb_guidelines_202502_blockchain_v2_en.pdf> | t. 103, 104, 109 | osobne podatke u čitljivom, šifriranom ili sažetom obliku nije preporučljivo upisivati na blockchain |
| NISTIR 8202 (2018) <https://doi.org/10.6028/NIST.IR.8202> | 7.3 Beyond the Digital | „there may be no method to determine if the input data reflects real world events” |

Izmjereno na lokalnom Hardhat čvoru: vrijednosti gasa u README.md. Cijena pohrane 22 100 gasa po novoj riječi (20 000 + 2100) preuzeta je iz modela predavanja 05 i ovisi o nadogradnjama mreže. Kašnjenje do finalnosti od oko 13 minuta preuzeto je iz predavanja 06.

Neprovjereno: tvrdnja da čvorovi ograničavaju gas i trajanje `eth_call` navedena je kao mogućnost, bez izvora za pojedini čvor. Primjeri s muzejom, prijevozom i zajmom izmišljeni su za nastavu.
