# Izvori — 06 Dokaz uloga i moderni Ethereum

Provjereno 2026-12-09 u izvornim tekstovima (stranice preuzete i pročitane).

| Izvor | Mjesto | Potkrijepljena tvrdnja |
|---|---|---|
| ethereum.org, Proof-of-stake (PoS) <https://ethereum.org/developers/docs/consensus-mechanisms/pos/> | „Validators”, „Transactions”, „Finality” | polog 32 ETH; utor 12 s, epoha 32 utora; jedan predlagatelj po utoru, odbori; napadač bi „commit to losing at least one-third of the total supply of staked ETH”; izbacivanje 36. dan |
| ethereum.org, Gasper <https://ethereum.org/developers/docs/consensus-mechanisms/pos/gasper/> | „What is finality?”, „Incentives and Slashing”, „Inactivity Leak”, „Fork choice” | kontrolna točka = prvi blok epohe; opravdanje uz 2/3 uloga, finalizacija sljedećim opravdanjem, oko dvije epohe; „if two-thirds … voted in favor of both forks, then one-third must have voted on both”; 1/4096 i korelacijska kazna oko 18. dana; curenje nakon više od 4 epohe bez finalnosti; LMD-GHOST: najveća težina, samo najnoviji glas |
| ethereum.org, Rewards and penalties <https://ethereum.org/developers/docs/consensus-mechanisms/pos/rewards-and-penalties/> | — | nagrade za izvor/cilj/vrh, prijedlog, odbor za sinkronizaciju; „There is no penalty for missing the head vote”; tri kažnjiva prekršaja |
| ethereum.org, Block proposal <https://ethereum.org/developers/docs/consensus-mechanisms/pos/block-proposal/> | — | RANDAO; execution_payload „nested inside a beacon block" (stranica još navodi najveći efektivni ulog 32 ETH, zastarjelo) |
| ethereum.org, Attack and defense <https://ethereum.org/developers/docs/consensus-mechanisms/pos/attack-and-defense/> | „Long range attacks” | slaba subjektivnost: „finding a trusted recent state hash” |
| ethereum.org, The Merge <https://ethereum.org/roadmap/merge/> | — | 15. 9. 2022.; ~99,95 % manje energije; Engine API između dvaju klijenata |
| EIP-7251 <https://eips.ethereum.org/EIPS/eip-7251> | Specification | MAX_EFFECTIVE_BALANCE 2048 ETH; početna kazna smanjena s 1/32 na 1/4096 |
| EIP-4844 <https://eips.ethereum.org/EIPS/eip-4844> | Parameters | blob 4096 × 32 B = 128 KiB; čuvanje 4096 epoha (~18 dana); Dencun 13. 3. 2024. |
| EIP-7691 <https://eips.ethereum.org/EIPS/eip-7691> | Parameters | cilj 6, najviše 9 blobova (Pectra) |
| ethereum.org, Scaling; Optimistic rollups; ZK-rollups <https://ethereum.org/developers/docs/scaling/> | — | rollup izvršava izvan L1 i objavljuje podatke na L1; razdoblje osporavanja oko 7 dana; ZK bez razdoblja osporavanja |
| V. Buterin et al., *Combining GHOST and Casper*, 2020. <https://arxiv.org/abs/2003.03052> | — | Gasper = LMD-GHOST + Casper FFG (navedeno kao literatura) |
| V. Buterin, V. Griffith, *Casper the Friendly Finality Gadget*, 2017. <https://arxiv.org/abs/1710.09437> | — | navedeno kao literatura |

Nije provjereno u specifikaciji (`ethereum/consensus-specs` stranice vratile su 404): konstante se oslanjaju na ethereum.org i EIP-ove.

Izvedeno, nije preuzeto iz izvora: algebra $(h_L + b) + (h_D + b) = 1 + b \geq 4/3$; brojevi u dijagramima `ghost` i `leak` (ilustrativni); brzina curenja u simulaciji (10 % po epohi, označeno kao pojednostavljenje).
