import { BrowserProvider, Contract, keccak256 } from "ethers";
import { ADRESA, ABI, CHAIN_ID } from "./registar.js";

const $ = (id) => document.getElementById(id);
const status = (tekst) => ($("status").textContent = tekst);
let registar; // ugovor povezan s potpisnikom iz novčanika

async function poveziNovcanik() {
  if (!window.ethereum) return status("U pregledniku nema novčanika.");
  const provider = new BrowserProvider(window.ethereum);
  // novčanik pita korisnika smije li aplikacija vidjeti račun
  await provider.send("eth_requestAccounts", []);
  const { chainId } = await provider.getNetwork();
  if (chainId !== CHAIN_ID) {
    return status(`Pogrešna mreža ${chainId}; odaberite lanac 31337.`);
  }
  const potpisnik = await provider.getSigner();
  registar = new Contract(ADRESA, ABI, potpisnik);
  $("racun").textContent = await potpisnik.getAddress();
  status("Povezano s lokalnim lancem 31337.");
  await prikaziRadove();
  // osvježi tablicu na svaki novi događaj
  registar.on("Registriran", prikaziRadove);
}

async function prikaziRadove() {
  const filtar = registar.filters.Registriran();
  const dogadaji = await registar.queryFilter(filtar);
  const redovi = []; // tablica se mijenja tek kad su svi redovi gotovi
  for (const d of dogadaji) {
    // trenutačni vlasnik iz pohrane, ne onaj iz događaja
    const rad = await registar.radovi(d.args.id);
    const red = document.createElement("tr");
    const kratki = rad.sazetak.slice(0, 10);
    const polja = [d.args.id, rad.naziv, rad.vlasnik, kratki];
    for (const v of polja) {
      red.insertCell().textContent = String(v); // naziv je nepouzdan ulaz
    }
    redovi.push(red);
  }
  // jedna zamjena: istodobni pozivi ne udvostručuju redove
  $("radovi").replaceChildren(...redovi);
}

async function registriraj() {
  const datoteka = $("datoteka").files[0];
  if (!registar || !datoteka) {
    return status("Povežite novčanik i odaberite datoteku.");
  }
  const sazetak = keccak256(new Uint8Array(await datoteka.arrayBuffer()));
  try {
    status("Čeka se potpis u novčaniku…");
    const tx = await registar.registriraj(sazetak, $("naziv").value);
    status(`Poslano: ${tx.hash}. Čeka se uključenje u blok…`);
    const izv = await tx.wait(); // izvješće o izvršavanju
    status(`Uključeno u blok ${izv.blockNumber}, status ${izv.status}.`);
  } catch (e) {
    status(opisGreske(e));
  }
}

function opisGreske(e) {
  if (e.code === "ACTION_REJECTED") {
    return "Potpis je odbijen u novčaniku; ništa nije poslano.";
  }
  if (e.receipt?.status === 0) {
    return "Transakcija je u bloku, ali je poništena (status 0).";
  }
  // podaci greške iz čvora dekodiraju se prema ABI-ju ugovora
  const greska = e.data ? registar.interface.parseError(e.data) : null;
  if (greska?.name === "VecRegistriran") {
    return `Ta je datoteka već registrirana kao rad ${greska.args.id}.`;
  }
  return `Greška: ${e.shortMessage ?? e.message}`;
}

$("povezi").onclick = poveziNovcanik;
$("registriraj").onclick = registriraj;
