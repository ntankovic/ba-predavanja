# Ilustracije — 06 Dokaz uloga i moderni Ethereum

Svi dijagrami su originalni, izrađeni u `assets/build_diagrams.py` (SVG za slajdove, vektorski PDF za poglavlje). Pomoćne funkcije preuzete su iz 04/05.

recap-execution, pow-cost, stake-vote, validator-life, merge, slots, proposer-committee, attestation, ghost, finality, overlap, offences, slashing-timeline, leak, two-clients, tx-journey, l1-limit, rollup, rollup-kinds, counter, recap, next-question.

Brojevi u `ghost` odgovaraju početnom stanju simulacije `ghost`; brojevi u `leak` su ilustrativni.

## Interaktivne simulacije (samo HTML slajdovi)

`assets/pos-lab.js`, ugrađeno kao `<div class="cl" data-w="…">`; osnovni stil preuzet iz `ethereum-lab.js` (05).

| `data-w` | Slajd | Što pokazuje |
|---|---|---|
| `ghost` | Simulacija: LMD-GHOST | deset validatora; premještanje najnovijeg glasa; vrh po LMD-GHOST i po najduljoj grani |
| `final` | Simulacija: finalnost i curenje neaktivnosti | udio uloga na mreži; opravdanje uz 2/3, finalizacija; curenje nakon više od 4 epohe (pojednostavljeno) |
| `slash` | Simulacija: dvije finalizacije | nepošteni udio i podjela poštenih; obje grane finaliziraju samo uz nepoštenih ≥ 1/3, koji se kažnjavaju |
