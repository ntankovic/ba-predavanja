# Izvori — 05 Ethereum i programabilni blockchain

Provjereno 2026-12-09 u izvornim tekstovima (stranice preuzete i pročitane; Yellow Paper kao tekst iz PDF-a).

| Izvor | Mjesto | Potkrijepljena tvrdnja |
|---|---|---|
| V. Buterin, *Ethereum Whitepaper*, 2014. <https://ethereum.org/whitepaper/> | „Scripting” | četiri ograničenja: lack of Turing-completeness, value-blindness, lack of state, blockchain-blindness; petlje izostavljene „to avoid infinite loops during transaction verification” |
| isto | „Bitcoin As A State Transition System” | APPLY(S,TX) -> S' or ERROR; stanje Bitcoina = UTXO |
| isto | „Ethereum Accounts” | dvije vrste računa; vanjski račun nema koda |
| isto | „Messages and Transactions” | gas: „to prevent accidental or hostile infinite loops or other computational wastage in code” |
| G. Wood, *Ethereum Yellow Paper*, inačica Shanghai efc5f9a, 2025-02-04. <https://ethereum.github.io/yellowpaper/paper.pdf> | §4.1 | svjetsko stanje: preslikavanje adresa u stanja računa, Merkle Patricia stablo |
| isto | §4.4, §4.4.1 | polja zaglavlja (stateRoot, transactionsRoot, receiptsRoot, logsBloom, gasLimit, gasUsed, baseFeePerGas; difficulty zastario); izvješće ima pet stavki (vrsta, status, kumulativni gas, zapisi, Bloom 256 B); zapis = adresa, teme, podaci |
| isto | §6 | izvršavanje počinje nepovratnim povećanjem nonce pošiljatelja i naplatom početnog troška |
| isto | §9, Dodatak F, H | stog najviše 1024; riječ 256 bita; pošiljatelj iz ECDSARECOVER; LOG4 = četiri teme |
| ethereum.org, Accounts | „An account examined” | četiri polja; nonce ugovora počinje od 1 (EIP-161); EIP-7702 delegacija |
| ethereum.org, Transactions | „What's a transaction?”, „Types of transactions” | transakciju započinje samo vanjski račun; polja tipa 2; stvaranje ugovora bez `to` |
| ethereum.org, EVM | — | stog 1024 × 256 bita; memorija ne traje između transakcija; determinizam; privremena pohrana |
| ethereum.org, Blocks | „What's in a block?”, „Block time” | svi klijenti ponovno izvršavaju transakcije; izvršni klijent predaje payload; slot 12 s |
| ethereum.org, Gas | — | „The fee is paid regardless of whether a transaction succeeds or fails”; 21 000 za prijenos |
| EIP-1559 | Abstract, Specification | osnovna naknada se spaljuje; prioritet predlagatelju; cilj = limit / 2; promjena ≤ 1/8; 16/4 gasa po bajtu podataka |
| EIP-2929 | Parameters | COLD_SLOAD_COST 2100, WARM_STORAGE_READ_COST 100, COLD_ACCOUNT_ACCESS_COST 2600, SSTORE_RESET_GAS 5000 − 2100 |
| EIP-2200 | Specification | SSTORE_SET_GAS 20 000; sentry 2300 |
| EIP-140 | Summary, Motivation | REVERT ne troši sav gas; iznimke troše sav preostali gas |
| EIP-658 | Specification | status 0/1 u izvješću |
| EIP-3529, EIP-150 | — | povrat najviše gasUsed/5; „all but one 64th” (samo u bilješkama provjere, ne na slajdovima) |
| ethereum/execution-specs, `vm/gas.py` (grana forks/bogota) | GasCosts | VERY_LOW 3, HIGH 10, BASE 2, LOG 375 + 375/temi + 8/bajtu; u toj grani TX_BASE 12 000 i COLD_ACCOUNT_ACCESS 3000 (buduća nadogradnja) |
| Solidity docs, Contracts | „Events”, „Creating Contracts” | ugovori ne mogu čitati zapise; nakon konstruktora pohranjuje se konačni kod |

Izvedeno, nije preuzeto iz izvora: svi iznosi gasa primjera (50 141, 23 710, 28 730), izračunati po gornjim cijenama u `assets/ethereum-lab.js`.

## Nije provjereno

- Trenutačno ograničenje gasa bloka na mainnetu (ne navodi se).
- Status grane `forks/bogota` (u razvoju) i točan datum aktivacije nadogradnji nakon Osake.
- Citat o eventima iz Solidity dokumentacije provjeren je preko sažetka stranice, ne doslovno.
