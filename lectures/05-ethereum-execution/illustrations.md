# Ilustracije — 05 Ethereum i programabilni blockchain

Svi dijagrami su originalni, izrađeni u `assets/build_diagrams.py` (SVG za slajdove, vektorski PDF za poglavlje). Pomoćne funkcije preuzete su iz 04; računi su ljubičaste kartice, transakcije jantarne, stanje plavo (`state_box`), UTXO tirkizni kao u 04.

recap-bitcoin, script-limits, state-machine, accounts, world-state, utxo-vs-accounts, nonce-replay, tx-anatomy, tx-kinds, evm, determinism, gas-loop, gas-costs, gas-breakdown, fee-split, two-payouts, trace-success, trace-revert, trace-oog, receipt, block-header, exec-vs-consensus, counter, recap, next-question.

Brojevi gasa u dijagramima izračunati su istim EVM programom kao u simulaciji. Korijeni i sažeci su stvarni SHA-256 sažeci nastavnih podataka (ne Keccak-256 Ethereuma).

## Interaktivne simulacije (samo HTML slajdovi)

`assets/ethereum-lab.js`, ugrađeno kao `<div class="cl" data-w="…">`. SHA-256 i osnovni stil preuzeti su iz `bitcoin-lab.js` (04).

| `data-w` | Slajd | Što pokazuje |
|---|---|---|
| `state` | Simulacija: svjetsko stanje i nonce | APPLY(S, tx): prijenos ETH, provjera nonce i salda, ponavljanje iste transakcije, sažetak stanja |
| `evm` | Simulacija: EVM korak po korak | 36 instrukcija funkcije `isplati`; stog, pohrana, memorija, događaj, gas; uspjeh, REVERT, nestanak gasa |
| `fee` | Simulacija: osnovna naknada | EIP-1559: promjena najviše 12,5 % po bloku prema iskorištenosti; spaljeni iznos |
| `block` | Simulacija: blok s dvije isplate | redoslijed tx1/tx2, ograničenje gasa; izvješća, naknade, stanje nakon bloka |
