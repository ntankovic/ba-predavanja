# Izvori — 10 Decentralizirana pohrana i IPFS

Provjereno 2026-12-16. Stranice IPFS Docs, specifikacije i EIP-ovi pročitani su iz izvornih datoteka u njihovim javnim repozitorijima (grana main/master), a kubo iz oznake v0.43.2.

| Izvor | Mjesto | Potkrijepljena tvrdnja |
|---|---|---|
| IPFS Docs, What is IPFS <https://docs.ipfs.tech/concepts/what-is-ipfs/> | What IPFS is / isn't | „a modular suite of protocols and standards for organizing and transferring content-addressed data”; nije „storage provider” |
| IPFS Docs, Content identifiers <https://docs.ipfs.tech/concepts/content-addressing/> | CIDs are not file hashes | CID sadrži sažetak i kodek; za datoteku od više blokova sažetak je sažetak korijena; ovisnost o veličini komada |
| IPFS Docs, Merkle DAGs <https://docs.ipfs.tech/concepts/merkle-dag/> | uvod | gradnja od listova; čvor može imati više roditelja; nema ciklusa |
| IPFS Docs, How IPFS works <https://docs.ipfs.tech/concepts/how-ipfs-works/> | Content routing; Transferring data | uloga DHT-a, Bitswapa i pristupnika |
| IPFS Docs, Persistence <https://docs.ipfs.tech/concepts/persistence/> | Garbage collection; Pinning services | `ipfs add` postavlja pin; „it doesn't guarantee that any content is persistently available”; gubitak kada se prestane plaćati pinning |
| IPFS Docs, Privacy and encryption <https://docs.ipfs.tech/concepts/privacy-and-encryption/> | What's public; Encryption | „anyone can download and view that data if they have the CID”; javni upiti DHT-u |
| kubo v0.43.2, docs/config.md <https://github.com/ipfs/kubo/blob/v0.43.2/docs/config.md> | Datastore.StorageMax; Import | automatsko čišćenje samo uz `--enable-gc`; zadana verzija CID-a 0 |
| Multiformats, CID <https://github.com/multiformats/cid>; multicodec table | CIDv1 | redoslijed dijelova; 0x01, raw 0x55, dag-pb 0x70, sha2-256 0x12 |
| Trustless Gateway Specification <https://specs.ipfs.tech/http-gateways/trustless-gateway/> | uvod; `format=raw` | provjera „without delegating any trust to the gateway itself” |
| EIP-7825 <https://eips.ethereum.org/EIPS/eip-7825> (Final) | Gas Cap | najviše 16 777 216 gasa po transakciji |
| ERC-721 <https://eips.ethereum.org/EIPS/eip-721> | tokenURI; metadata JSON schema; Rationale | polja name, description, image; `tokenURI` neobavezno proširenje; „The URI MAY be mutable” |

Izmjereno lokalno (vidi README): gas, CID-ovi, ispisi kubo naredaba, ponašanje sučelja.

Bez zasebne provjere u primarnom izvoru: trajanje zapisa u DHT-u (u bilješkama samo „nakon nekog vremena”), rokovi ugovora u Filecoinu, IPNS (samo naveden kao mogućnost), `@helia/verified-fetch` (naveden, nije isproban).
