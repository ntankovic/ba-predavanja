# Ilustracije — 08 Dizajn i sigurnost pametnih ugovora

Svi dijagrami su originalni, izrađeni u `assets/build_diagrams.py` (SVG za slajdove, vektorski PDF za poglavlje). Pomoćne funkcije preuzete su iz 07.

recap-07, immutable, attacker-model, project-tree, access-matrix, control-handover, reentrancy-seq, cei, rounding, oracle, frontrun, commit-reveal, proxy, assurance, counter, recap, next-question.

Brojevi u dijagramima (11 ETH, 1/3 gwei, 0 i 1500 wei) odgovaraju testovima u `code/test/`. Dijagram posrednika je shematski (nijedan ugovor u `code/` nije nadogradiv).

## Interaktivne simulacije (samo HTML slajdovi)

`assets/sec-lab.js`, ugrađeno kao `<div class="cl" data-w="…">`; osnovni stil i `codeBox` preuzeti iz `sol-lab.js` (07).

| `data-w` | Slajd | Što pokazuje |
|---|---|---|
| `reentry` | Simulacija: ponovni ulazak | FondRanjiv i FondIspravljen redak po redak s napadačevim `receive()`; dubina poziva, salda; ishodi kao u `Fond.ts` |
| `split` | Simulacija: dijeljenje | dijeli-pa-množi prema množi-pa-dijeli u baznim bodovima; ostatak jednake podjele |
| `front` | Simulacija: preduhitrivanje | predlagatelj slaže po naknadi za prioritet; zaštita shemom commit-reveal. Pojednostavljenje: gas i graditelji blokova nisu modelirani |

Provjereno u headless Chromeu 2026-12-10 (Playwright), bez JavaScript grešaka.
