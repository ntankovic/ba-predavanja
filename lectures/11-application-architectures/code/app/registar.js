// Adresa iz ispisa naredbe ignition deploy na svježem lokalnom čvoru.
export const ADRESA = "0x5FbDB2315678afecb367f032d93F642f64180aa3";
export const RPC = "http://127.0.0.1:8545";
export const INDEKSER = "http://127.0.0.1:3011";

// Samo ono što indekser i klijent čitaju iz registra (predavanje 10).
export const ABI = [
  "function radovi(uint256 id) view returns (address vlasnik, " +
    "bytes32 sazetak, string naziv, uint256 vrijeme, bool sporan)",
  "function brojRadova() view returns (uint256)",
  "event Registriran(uint256 indexed id, address indexed vlasnik, " +
    "bytes32 sazetak)",
  "event Prenesen(uint256 indexed id, address indexed od, " +
    "address indexed na)",
];
