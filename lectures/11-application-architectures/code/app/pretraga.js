import { Contract, JsonRpcProvider } from "ethers";
import { ABI, ADRESA, INDEKSER, RPC } from "./registar.js";
import { provjeriRad } from "./provjera.js";

const $ = (id) => document.getElementById(id);
const registar = new Contract(ADRESA, ABI, new JsonRpcProvider(RPC));

async function trazi(dogadaj) {
  dogadaj.preventDefault();
  try {
    const upit = encodeURIComponent($("trazi").value);
    const http = await fetch(`${INDEKSER}/radovi?trazi=${upit}`);
    if (!http.ok) throw new Error(`indekser: ${http.status}`);
    const odgovor = await http.json();
    const redovi = [];
    for (const rad of odgovor.radovi) {
      const ishod = await provjeriRad(registar, odgovor, rad);
      const red = document.createElement("tr");
      for (const v of [rad.id, rad.naziv, rad.vlasnik, ishod]) {
        red.insertCell().textContent = String(v); // nepouzdan ulaz
      }
      redovi.push(red);
    }
    $("radovi").replaceChildren(...redovi);
    $("status").textContent =
      `${redovi.length} radova, stanje indeksa: blok ${odgovor.blok}. ` +
      "Izostavljene radove ova provjera ne otkriva.";
  } catch (e) {
    $("status").textContent = `Pretraga nije uspjela: ${e.message}`;
  }
}
$("pretraga").onsubmit = trazi;
