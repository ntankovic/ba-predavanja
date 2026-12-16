# Izvori — 07 Pametni ugovori u Solidityju

Provjereno 2026-12-09 (stranice preuzete i pročitane; dijelovi stranica Types i Contracts pročitani su sažeto, vidi napomenu).

| Izvor | Mjesto | Potkrijepljena tvrdnja |
|---|---|---|
| Solidity docs, Introduction to Smart Contracts <https://docs.soliditylang.org/en/latest/introduction-to-smart-contracts.html> | „A Simple Smart Contract”, „Calldata…” | ugovor = kod i podaci na adresi; svaki ključ preslikavanja postoji i daje nule; nema popisa ključeva; msg.sender; argumenti vanjskih funkcija u calldata |
| Solidity docs, Structure of a Contract | State Variables, Errors | varijable stanja u pohrani (ili privremenoj pohrani); greške „much cheaper” od tekstualnih poruka |
| Solidity docs, Layout of a Source File | SPDX, Version Pragma | SPDX komentar; pragma ne mijenja prevoditelj, samo provjerava inačicu; ABI coder v1 uklonjen u 0.9.0 |
| Solidity docs, Types | Reference Types, Data location, assignment behaviour, Mapping Types | storage/memory/calldata; kopija između pohrane i memorije, referenca za lokalnu storage varijablu; preslikavanje samo u pohrani, bez duljine i iteracije |
| Solidity docs, Contracts | Visibility and Getters, State Mutability, Function Modifiers, Events, Creating Contracts, Interfaces, Inheritance | četiri vidljivosti; private ne skriva podatke; view/pure; `_` u modifikatoru; do tri indexed parametra; zapisi nedostupni ugovorima; konstruktor jednom, nije u postavljenom kodu; ograničenja sučelja; virtual/override |
| Solidity docs, Control Structures | Error handling, assert and require, Checked arithmetic | poništavanje svih promjena u pozivu i podpozivima; `require(bool, error)`; od 0.8.0 prekoračenje poništava |
| Solidity docs, Units and Global Variables | Block and Transaction Properties | msg.sender; block.timestamp u sekundama od 1970. |
| Solidity releases <https://github.com/ethereum/solidity/releases> | v0.9.0 | izdanje 2026-12-08, ruši kompatibilnost; prethodno 0.8.39 (2026-11-19) |
| Remix docs, Run <https://remix-ide.readthedocs.io/en/latest/run.html> | Remix VM | „sandbox blockchain in the browser”; 10 računa po 100 ETH |
| Remix docs, Deploy & Run <https://remix-ide.readthedocs.io/en/latest/udapp.html> | Functions | view/pure bez transakcije, ostale funkcije stvaraju transakciju i troše gas; boje gumba u dokumentaciji su zastarjele (Remix 2.6.20, provjereno 2026-12-16: gumbi Transact i Call, oba plava) |
| Remix docs, Compile <https://remix-ide.readthedocs.io/en/latest/compile.html> | — | odabir inačice prevoditelja; gumbi za ABI i bajtni kod |

Napomena: dijelovi stranica Types (Mapping Types, Structs) i Contracts (Inheritance, Interfaces) pročitani su kao sažetak alata za preuzimanje, ne doslovno; tvrdnje su usto provjerene prevođenjem i izvršavanjem koda.

Izvedeno, nije preuzeto iz izvora: sve vrijednosti iz primjera (statusi, greške, zadane vrijednosti, rješenje vježbe) dobivene su izvršavanjem `code/*.sol` na lokalnom lancu (solc 0.8.39 i 0.9.0, ganache 7.9.2, ethers 6). Sažeci u simulaciji su keccak256 imena datoteka.

Nije potvrđeno: koje inačice prevoditelja Remix trenutačno nudi; gdje Remix dokumentacija opisuje terminal s izvješćima.
