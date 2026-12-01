# Ilustracije — 04 Bitcoin i dokaz rada

Svi dijagrami su originalni, izrađeni u `assets/build_diagrams.py` (SVG za slajdove, vektorski PDF za poglavlje). Pomoćne funkcije preuzete su iz 03; UTXO je tirkizni čip `u1 · 100 · F` (potrošen: sivo, precrtano).

recap-sybil, network, accounts-vs-utxo, tx-anatomy, utxo-trace, double-spend, vote-cost, pow, asymmetry, lottery, difficulty, work-binds, reward, fork, heaviest, reorg, confirmations, attack-steps, majority, counter, recap, next-question.

## Interaktivne simulacije (samo HTML slajdovi)

`assets/bitcoin-lab.js`, ugrađeno kao `<div class="cl" data-w="…">`. SHA-256 i osnovni stil preuzeti su iz `crypto-lab.js` (03); zaglavlje se sažima dvostrukim SHA-256.

| `data-w` | Slajd | Što pokazuje |
|---|---|---|
| `utxo` | Simulacija: UTXO skup i mempool | dva čvora prime tx1 i tx2; mempoolovi odbijaju sukob; blok odlučuje |
| `mine` | Simulacija: rudarenje | traženje noncea uz cilj od 8 do 24 nultih bitova; provjera jednim sažetkom |
| `race` | Simulacija: utrka grana | dvije skupine rudara, kašnjenje mreže, napušteni blokovi i reorganizacije |
| `attack` | Simulacija: napadač i potvrde | Nakamotova formula (§11) i Monte Carlo usporedba; graf po broju potvrda |
