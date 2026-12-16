# Ilustracije — 10 Decentralizirana pohrana i IPFS

Svi dijagrami su originalni, izrađeni u `assets/build_diagrams.py` (SVG za slajdove, vektorski PDF za poglavlje). Plakat i ikona izrađeni su za predavanje.

recap-09, chain-cost, location-vs-content, cid-anatomy, merkle-dag, change-dag, ipfs-node, retrieval, pin-gc, availability, gateway-trust, architecture, nft, counter, recap, next-question.

Vrijednosti su stvarne: gas je izmjeren na Hardhatu, a CID-ovi i veličine blokova dobiveni su programom kubo 0.43.2. `nft` je zamišljeni primjer: registar nije ERC-721 ugovor. `muzej.example` je rezervirana domena.

`assets/sucelje.png` je snimka tablice stvarnog sučelja u headless Chromeu; za čitljivost je povećan font i izostavljen stupac s vlasnikom.

## Interaktivne simulacije (samo HTML slajdovi)

`assets/ipfs-lab.js`, ugrađeno kao `<div class="cl" data-w="…">`.

| `data-w` | Slajd | Što pokazuje |
|---|---|---|
| `cid` | Simulacija: od sadržaja do CID-a | SHA-256 i CIDv1 upisanog teksta; jednako kao `ipfs add --cid-version=1` |
| `dag` | Simulacija: komadi i korijen | komadi od 16 bajtova, stvarni CID-ovi komada i korijena, novi i zajednički blokovi; jednako kao `--chunker=size-16` |
| `pin` | Simulacija: tko još ima plakat | pin, čišćenje i isključivanje triju čvorova. Pojednostavljenje: bez DHT-a i kašnjenja |
