# Ilustracije — 07 Pametni ugovori u Solidityju

Svi dijagrami su originalni, izrađeni u `assets/build_diagrams.py` (SVG za slajdove, vektorski PDF za poglavlje). Pomoćne funkcije preuzete su iz 06.

recap-0506, toolchain, anatomy, types, call-vs-tx, revert-flow, event-log, registry-problem, proves, struct-rad, mapping, data-locations, copy-vs-ref, modifier-flow (samo poglavlje), visibility, inheritance, remix-flow, deploy-chain, counter, recap, next-question.

Adrese (0x5F…, 0xA1…) su ilustrativne; sažetak 0xde4d…bf40 je keccak256("plakat.png").

## Interaktivne simulacije (samo HTML slajdovi)

`assets/sol-lab.js`, ugrađeno kao `<div class="cl" data-w="…">`; osnovni stil preuzet iz `pos-lab.js` (06).

| `data-w` | Slajd | Što pokazuje |
|---|---|---|
| `trace` | Simulacija: `isplati` redak po redak | privremene promjene pohrane, događaj, poništavanje kad require ne prođe |
| `location` | Simulacija: kopija ili referenca | `Rad memory` mijenja kopiju, `Rad storage` mijenja pohranu |
| `console` | Simulacija: konzola registra | Remix-slična ploča: računi A/B/C, transakcije i čitanja, terminal sa statusom, događajima i greškama |
