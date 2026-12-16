# Izvori — 09 Razvoj Web3 aplikacija

Provjereno 2026-12-10. Stranice je preuzeo i pročitao pomoćni agent; doslovni citati u poglavlju i slajdovima preuzeti su iz njegova izvještaja. Vrijednosti s lokalnog lanca izmjerene su na Hardhat 3.25.0 i ethers 6.17 (vidi README).

| Izvor | Mjesto | Potkrijepljena tvrdnja |
|---|---|---|
| ethereum.org, JSON-RPC API <https://ethereum.org/developers/docs/apis/json-rpc/> | uvod; eth_call; eth_sendRawTransaction; eth_getLogs; eth_estimateGas; default block parameter; log objekt | „stateless, light-weight remote procedure call (RPC) protocol”; opisi metoda; oznake latest/safe/finalized; `removed` „true when the log was removed, due to a chain reorganization” |
| ethereum.org, Wallets <https://ethereum.org/wallets/> | What's a wallet; fraza za oporavak | „A wallet is a tool that lets you interact with your account, using your keys”; „don't have custody of your funds”; frazu zapisati i ne čuvati na računalu |
| Solidity, Contract ABI Specification <https://docs.soliditylang.org/en/latest/abi-spec.html> | Function Selector; Formal Specification of the Encoding; Events; Errors | selektor = prva 4 bajta keccak256 potpisa bez razmaka i povratnog tipa; pomaci za dinamičke tipove; topics[0] = sažetak potpisa događaja, najviše 3 indeksirana; greške kodirane kao pozivi |
| ethers v6 <https://docs.ethers.org/v6/> | Providers (BrowserProvider, JsonRpcProvider); Signer; Contract (queryFilter, on); ABI (Human-Readable); Errors (ACTION_REJECTED) | opisi uloga; čitljiv ABI; `signMessage` „Signs an EIP-191 prefixed personal message” |
| EIP-1193 <https://eips.ethereum.org/EIPS/eip-1193> (Final) | request; events; errors | `request({ method, params })`; `accountsChanged`, `chainChanged`; 4001 „User Rejected Request” |
| EIP-6963 <https://eips.ethereum.org/EIPS/eip-6963> (Final) | Motivation; events | sukob više novčanika oko `window.ethereum`; `eip6963:announceProvider`, `eip6963:requestProvider` |
| EIP-155 <https://eips.ethereum.org/EIPS/eip-155> (Final) | naslov; specifikacija | „Simple replay attack protection”; chainId u potpisanim podacima |
| EIP-3326 <https://eips.ethereum.org/EIPS/eip-3326> (Stagnant) | specifikacija | `wallet_switchEthereumChain` |
| EIP-4361 <https://eips.ethereum.org/EIPS/eip-4361> (Final) | Abstract | prijava vanjskim uslugama „by signing a standard message format” (ERC-191) |
| MetaMask, Run a development network <https://docs.metamask.io/wallet/how-to/run-devnet/> | Hardhat | lokalna mreža na http://127.0.0.1:8545 s chain ID 1337 (Hardhat 3.25 vraća 31337, izmjereno); zaseban razvojni novčanik |
| Hardhat 3.25.0 (npm) | `hardhat node` ispis; `hardhat keystore --help` | chainId 31337, 20 testnih računa, upozorenje o javnim ključevima (doslovno); podnaredbe spremišta ključeva |

Neprovjereno: oblik podataka greške kod stvarnih novčanika (testirano samo testnim novčanikom); široka podrška za EIP-3326 navedena je bez izvora.
