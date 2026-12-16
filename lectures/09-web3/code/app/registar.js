// Adresa iz ispisa naredbe ignition deploy na svježem lokalnom lancu.
export const ADRESA = "0x5FbDB2315678afecb367f032d93F642f64180aa3";
export const CHAIN_ID = 31337n; // lokalni Hardhat lanac

// ABI u čitljivom obliku: samo ono što sučelje koristi.
export const ABI = [
  "function registriraj(bytes32 sazetak, string naziv) returns (uint256 id)",
  "function radovi(uint256 id) view returns (address vlasnik, " +
    "bytes32 sazetak, string naziv, uint256 vrijeme, bool sporan)",
  "event Registriran(uint256 indexed id, address indexed vlasnik, " +
    "bytes32 sazetak)",
  "error VecRegistriran(bytes32 sazetak, uint256 id)",
];
