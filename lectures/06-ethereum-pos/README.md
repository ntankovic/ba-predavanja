# 06 — Proof of Stake and Modern Ethereum

- Status: Croatian **draft** awaiting lecturer review; owner: coordinating agent
- Croatian title: Dokaz uloga i moderni Ethereum
- Duration: 110 minutes (39 slides incl. title, attendance, references; three simulations, two exercises)
- Main question: Tko predlaže blokove i kada odluku smatramo konačnom?
- Running example: isplate tx1/tx2 iz ugovora *Budžet* (05); redoslijed ih bira predlagatelj utora 8, a konačne postaju finalizacijom.
- Handoff: predavanje 07 piše *Budžet* u Solidityju; MEV u 08; rollupi detaljno u 12.

## Files

- `chapter.hr.qmd` — complete Croatian script with per-section timing („Nastavni rad”)
- `slides.hr.qmd` — derived deck; `timing.json` generated from the „Vrijeme:” lines
- `assets/build_diagrams.py` — 22 original diagrams (SVG for slides, PDF for chapter)
- `assets/pos-lab.js` — simulations `ghost`, `final`, `slash`
- `sources.md`, `illustrations.md`

## Unresolved (for lecturer)

- Consensus-specs constants were not read from the spec repository (pages returned 404); values come from ethereum.org and EIPs.
- ethereum.org's *Block proposal* page still states a 32 ETH maximum effective balance; EIP-7251 (Pectra, 2025-05-07) raised it to 2048 ETH. Slides use EIP-7251.
- Blob target/maximum (6/9 since Pectra, EIP-7691) changes with upgrades; re-check before teaching.
- Slashing timeline (1/4096, ~day 18, day 36) taken from ethereum.org; inactivity-leak rate in the simulation is a simplification labelled on the slide (real duration ≈ 13 days at 60 % online, ≈ 21 days at 50 %).
- Terms marked provisional in `references/terminology.md` need approval.
- English files untouched until Croatian review.

## Changelog

- 2026-12-09 (v1.0): prvi cjeloviti hrvatski nacrt (poglavlje, 39 slajdova, timing.json, 22 dijagrama, tri simulacije).
- 2026-12-16 (v1.1): odgovorna sigurnost ograničena na isti skup validatora i iste uloge, uz vidljivu iznimku za dugu particiju; dijagram curenja prikazuje stvarno trajanje (oko dva tjedna uz 60 % aktivnih), a simulacija je označena kao ubrzana; finalizacija na slajdu s pitanjem traži dva uzastopna kruga glasanja.
