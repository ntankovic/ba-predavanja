# Izvori — 04 Bitcoin i dokaz rada

Provjereno 2026-11-27 u izvornim tekstovima. Nakamotov rad provjeren je u tekstu izvučenom pdftotextom, a Bitcoin Core u datotekama s grane master.

| Izvor | Mjesto | Potkrijepljena tvrdnja |
|---|---|---|
| S. Nakamoto, *Bitcoin: A Peer-to-Peer Electronic Cash System*, 2008. <https://bitcoin.org/bitcoin.pdf> | §2 | dvostruko trošenje; „The only way to confirm the absence of a transaction is to be aware of all transactions.” |
| isto | §4 | nulti bitovi i nonce; rad eksponencijalan u broju bitova, provjera jednim sažetkom; „one-CPU-one-vote”; najdulja grana = najviše dokaza rada; izmjena bloka traži ponovni rad za sve kasnije; pomični prosjek težine |
| isto | §5 | šest koraka mreže; pri istodobnim blokovima čvor radi na prvom primljenom i čuva drugu granu |
| isto | §6 | coinbase transakcija; naknada = ulazi − izlazi; argument poticaja |
| isto | §9 | više ulaza i izlaza; najviše dva izlaza: plaćanje i kusur |
| isto | §11 | napadač ne može stvoriti vrijednost ni uzeti tuđi novac; p, q, (q/p)^z; tablice za q = 0,1 i 0,3; z za P < 0,1 % (5, 8, 11, 15, 24, 41, 89, 340) |
| Bitcoin Core, `src/kernel/chainparams.cpp` (CMainParams) | — | `nSubsidyHalvingInterval = 210000`; `nPowTargetTimespan = 14 * 24 * 60 * 60`; `nPowTargetSpacing = 10 * 60` |
| Bitcoin Core, `src/consensus/params.h` | `DifficultyAdjustmentInterval()` | interval = timespan / spacing (= 2016, izračun) |
| Bitcoin Core, `src/pow.cpp` | `CalculateNextWorkRequired`, `CheckProofOfWorkImpl` | ograničenje promjene na faktor 4; blok nevaljan ako je sažetak > cilj |
| Bitcoin Core, `src/hash.h` | `HashWriter::GetHash` | dvostruki SHA-256 |
| Bitcoin Core, `src/chain.cpp` | `GetBitsProof` | rad bloka 2^256 / (cilj + 1) |
| Bitcoin Core, `src/node/blockstorage.cpp` | `AddToBlockIndex`, `CBlockIndexWorkComparator` | nChainWork = zbroj rada; „First sort by most total work” |
| Bitcoin Core, `src/validation.cpp` | `GetBlockSubsidy`, `ConnectBlock` | 50 BTC, prepolovljenje svakih 210 000 blokova; coinbase ≤ nagrada + naknade |
| Bitcoin Core, `src/consensus/consensus.h`, `amount.h`, `coins.h` | — | `COINBASE_MATURITY = 100`; `MAX_MONEY = 21 000 000 · COIN`; „A UTXO entry” |

Izvedeno, nije preuzeto iz izvora: nagrada 3,125 BTC od visine 840 000 (50 / 2⁴); datum tog bloka nije provjeren i ne navodi se.

## Nije provjereno

Narayanan et al., *Bitcoin and Cryptocurrency Technologies*, 2016, poglavlja 2–3. Navedeno samo kao dodatna literatura.
