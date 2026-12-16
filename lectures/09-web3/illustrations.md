# Ilustracije — 09 Razvoj Web3 aplikacija

Svi dijagrami su originalni, izrađeni u `assets/build_diagrams.py` (SVG za slajdove, vektorski PDF za poglavlje). Pomoćne funkcije preuzete su iz 08.

recap-08, architecture, wallet, signed-tx, abi-encoding, ethers-roles, rpc-sequence, lifecycle, topics, rpc-trust, counter, recap, next-question.

Vrijednosti u dijagramima su stvarne: polja potpisane transakcije i hash (`signed-tx`), kodiranje poziva `registriraj` (`abi-encoding`), procjena gasa 0x27355 i blok 2 (`rpc-sequence`), topic0 događaja `Registriran` (`topics`) dobiveni su na lokalnom Hardhat čvoru ili izračunati bibliotekom ethers.

## Interaktivne simulacije (samo HTML slajdovi)

`assets/web3-lab.js`, ugrađeno kao `<div class="cl" data-w="…">`; osnovni stil preuzet iz `sec-lab.js` (08).

| `data-w` | Slajd | Što pokazuje |
|---|---|---|
| `abi` | Simulacija: kodiranje poziva | selektor i riječi od 32 bajta za `vlasnikRada`, `prenesi`, `registriraj`; zadane vrijednosti jednake su rezultatu `Interface.encodeFunctionData` |
| `tx` | Simulacija: stanja transakcije | JSON-RPC promet i stanje u sučelju korak po korak; smetnje: duplikat, odbijen potpis, preduhitrivanje (status 0) |
| `events` | Simulacija: događaji i reorganizacija | tablica radova iz zapisa; reorganizacija zadnjeg bloka i obrada `removed: true`. Pojednostavljenje: blok je konačan kad su iza njega dva bloka |

Provjereno u headless Chromeu 2026-12-10 (Playwright), bez JavaScript grešaka.
