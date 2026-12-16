// Cijeli pokaz iz predavanja 11 na lokalnom čvoru u procesu:
// npx hardhat run scripts/pokaz.ts
import { network } from "hardhat";
import { Contract } from "ethers";
import { Indekser } from "../indekser/indekser.js";
import { izostavljeni, provjeriRad } from "../app/provjera.js";
import { ABI } from "../app/registar.js";

const { ethers } = await network.create();
const [A, B, C] = await ethers.getSigners();
const ime = (a: string) =>
  ({ [A.address]: "A", [B.address]: "B", [C.address]: "C" })[a];
const H = (d: string) => ethers.keccak256(ethers.toUtf8Bytes(d));
const registar = await ethers.deployContract("Registar");
const adresa = await registar.getAddress();
const indekser = new Indekser(ethers.provider, adresa);
const citac = new Contract(adresa, ABI, ethers.provider);

async function provjeri(naslov: string, odgovor: any) {
  console.log(`\n${naslov} (indeks: blok ${odgovor.blok}, ${odgovor.hash.slice(0, 10)}…)`);
  for (const rad of odgovor.radovi) {
    const ishod = await provjeriRad(citac, odgovor, rad);
    console.log(`  rad ${rad.id}, vlasnik ${ime(rad.vlasnik)}: ${ishod}`);
  }
}

await registar.registriraj(H("plakat.png"), "Plakat izložbe");
await registar.connect(B).registriraj(H("katalog.pdf"), "Katalog izložbe");
await indekser.uskladi();
await provjeri("1. usklađen indeks", indekser.trazi("izložbe"));

await registar.prenesi(1, C.address);
await provjeri("2. A prenio rad 1 na C, indeks kasni", indekser.trazi("izložbe"));
await indekser.uskladi();

const laz = indekser.trazi("izložbe");
laz.radovi[0].vlasnik = B.address;
await provjeri("3. indekser mijenja vlasnika", laz);

const rupa = indekser.trazi("izložbe");
rupa.radovi.pop();
await provjeri("4. indekser izostavlja rad 2", rupa);
console.log(`  izostavljeni radovi: ${await izostavljeni(citac, rupa, "izložbe")}`);

const prije = await ethers.provider.send("evm_snapshot", []);
await registar.connect(C).registriraj(H("letak.pdf"), "Letak izložbe");
await indekser.uskladi();
const stari = indekser.trazi("letak");
await provjeri("5. rad 3 u bloku koji će biti zamijenjen", stari);
await ethers.provider.send("evm_revert", [prije]);
await registar.connect(B).registriraj(H("foto.jpg"), "Fotografija postava");
await provjeri("6. blok zamijenjen, stari odgovor", stari);
await indekser.uskladi();
await provjeri("7. indeks ponovno usklađen", indekser.trazi(""));
