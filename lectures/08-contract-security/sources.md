# Izvori — 08 Dizajn i sigurnost pametnih ugovora

Provjereno 2026-12-10. Stranice je preuzeo i pročitao pomoćni agent; doslovni citati u poglavlju i slajdovima preuzeti su iz njegova izvještaja. Izvorni kod OpenZeppelina pročitan je izravno iz paketa `@openzeppelin/contracts@5.6.1` (npm).

| Izvor | Mjesto | Potkrijepljena tvrdnja |
|---|---|---|
| Solidity docs, Security Considerations <https://docs.soliditylang.org/en/latest/security-considerations.html> | Reentrancy; Use the Checks-Effects-Interactions Pattern; tx.origin | „Any interaction … and any transfer of Ether hands over control to that contract (B)”; interakcija „should be the very last step in any function”; „Never use tx.origin for authorization” |
| Solidity docs, Control Structures <https://docs.soliditylang.org/en/latest/control-structures.html#checked-or-unchecked-arithmetic> | Checked or Unchecked Arithmetic; Panic | provjerena aritmetika od 0.8.0, `unchecked`, Panic 0x11 i 0x12 (0x12 i potvrđen testom) |
| ethereum.org, Smart contract security <https://ethereum.org/developers/docs/smart-contracts/security/> | uvod; smjernice 3–5, 9 | The DAO: „3.6M ETH stolen”; Slither, Mythril, Aderyn; revizija „not a silver bullet”; nagrade; formalna verifikacija |
| ethereum.org, Oracles <https://ethereum.org/developers/docs/oracles/> | uvod; What is the oracle problem?; Centralized vs. decentralized | ugovori ne vide podatke izvan lanca; povjerenje u operatora proročišta; jedna točka kvara |
| ethereum.org, MEV <https://ethereum.org/developers/docs/mev/> | definicija; MEV extraction; Generalized frontrunners; Sandwich trading; Proposer-Builder Separation | definicija MEV-a; searchers; graditelji blokova; preduhitrivanje i sendvič |
| ethereum.org, Upgrading smart contracts <https://ethereum.org/developers/docs/smart-contracts/upgrading/> | mehanizmi 1–5; Proxy patterns | nepromjenjivost; migracija, odvajanje podataka, posrednik, strategija, diamond; delegatecall; „Users must trust developers…”; sukob selektora |
| OpenZeppelin, Access Control <https://docs.openzeppelin.com/contracts/5.x/access-control> | Ownership and Ownable; Role-Based Access Control | `Ownable`/`onlyOwner`; `AccessControl`/`onlyRole` |
| OpenZeppelin Contracts 5.6.1, `utils/ReentrancyGuard.sol` (npm paket) | komentar ugovora | `nonReentrant`; funkcije s `nonReentrant` ne pozivaju jedna drugu; preporuka `ReentrancyGuardTransient` (EIP-1153); oznaka „Deprecated … replaced … in v6.0” |
| Hardhat docs <https://hardhat.org/docs>; Code coverage; Using Ignition; What's new in Hardhat 3 | Prerequisites; testing; coverage; Ignition | Node.js 22.13+; `hardhat test`; `--coverage`; Ignition kao deklarativno postavljanje |
| Hardhat 3.25.0 (npm), predložak `02-mocha-ethers` i `npx hardhat --help` | lokalno | `npx hardhat --init`; `network.create()`; struktura projekta; dodatak `hardhat-toolbox-mocha-ethers` 4.0.0 |

Izvedeno, nije preuzeto iz izvora: svi ishodi u primjerima, simulacijama i vježbama (11 ulazaka i 11 ETH, poništavanje ispravljenog fonda, redoslijed preduhitrivanja, NemaObveze, ispisi testa i pokrivenosti 92,31 %/88,89 %, adresa iz Ignitiona, 6 umjesto 7 wei, Panic 0x12) dobiveni su pokretanjem projekta u `code/` (Hardhat 3.25.0, solc 0.8.39, Node 22.23.4) 2026-12-10. Ugovori su prevedeni i s solc 0.9.0 bez upozorenja.

Nije potvrđeno izravno: da je napad na The DAO bio ponovni ulazak, preuzeto je iz sažetka stranice ethereum.org (ne iz doslovnog teksta). To je općepoznato, ali poveznica nije provjerena doslovno.
