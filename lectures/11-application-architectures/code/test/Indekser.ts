import { expect } from "chai";
import { network } from "hardhat";
import { Contract } from "ethers";
import { Indekser } from "../indekser/indekser.js";
import { izostavljeni, provjeriRad } from "../app/provjera.js";
import { ABI } from "../app/registar.js";

const { ethers } = await network.create();
const H = (ime: string) => ethers.keccak256(ethers.toUtf8Bytes(ime));

describe("Indekser", function () {
  async function postavi() {
    const [A, B, C] = await ethers.getSigners();
    const registar = await ethers.deployContract("Registar");
    const adresa = await registar.getAddress();
    const indekser = new Indekser(ethers.provider, adresa);
    const citac = new Contract(adresa, ABI, ethers.provider); // klijent
    await registar.registriraj(H("plakat.png"), "Plakat izložbe");
    await registar.connect(B).registriraj(H("katalog.pdf"), "Katalog izložbe");
    await indekser.uskladi();
    return { registar, indekser, citac, A, B, C };
  }

  it("pretražuje radove po dijelu naziva", async function () {
    const { indekser, citac } = await postavi();
    const odgovor = indekser.trazi("IZLOŽBE".toLowerCase());
    expect(odgovor.radovi.map((r: any) => r.id)).to.deep.equal([1, 2]);
    expect(indekser.trazi("plakat").radovi).to.have.length(1);
    expect(indekser.trazi("%").radovi).to.have.length(0);
    expect(await provjeriRad(citac, odgovor, odgovor.radovi[0]))
      .to.equal("odgovara ugovoru");
  });

  it("prati prijenos, i kad su dva prijenosa u istom bloku", async function () {
    const { registar, indekser, citac, A, B, C } = await postavi();
    await ethers.provider.send("evm_setAutomine", [false]);
    const opcije = { gasLimit: 200_000n };
    await registar.prenesi(1, B.address, { ...opcije, maxPriorityFeePerGas: 2_000_000_000n });
    await registar.connect(B).prenesi(1, C.address, { ...opcije, maxPriorityFeePerGas: 1_000_000_000n });
    await ethers.provider.send("evm_mine", []);
    await ethers.provider.send("evm_setAutomine", [true]);
    await indekser.uskladi();
    const odgovor = indekser.trazi("plakat");
    expect(odgovor.radovi[0].vlasnik).to.equal(C.address);
    expect(await provjeriRad(citac, odgovor, odgovor.radovi[0]))
      .to.equal("odgovara ugovoru");
  });

  it("klijent razlikuje zastarjeli od netočnog podatka", async function () {
    const { registar, indekser, citac, A, B, C } = await postavi();
    await registar.prenesi(1, C.address); // indeks još nije usklađen
    const odgovor = indekser.trazi("plakat");
    expect(odgovor.radovi[0].vlasnik).to.equal(A.address);
    expect(await provjeriRad(citac, odgovor, odgovor.radovi[0]))
      .to.equal("indeks kasni");
    const laz = { ...odgovor.radovi[0], vlasnik: B.address };
    expect(await provjeriRad(citac, odgovor, laz))
      .to.equal("indeks vraća netočan podatak");
  });

  it("izostavljen rad otkriva samo čitanje svih radova", async function () {
    const { indekser, citac } = await postavi();
    const odgovor = indekser.trazi("izložbe");
    odgovor.radovi.splice(1, 1); // indekser izostavlja rad 2
    expect(await provjeriRad(citac, odgovor, odgovor.radovi[0]))
      .to.equal("odgovara ugovoru");
    expect(await izostavljeni(citac, odgovor, "izložbe")).to.deep.equal([2]);
  });

  it("nakon reorganizacije uklanja zapise zamijenjenih blokova", async function () {
    const { registar, indekser, citac, B, C } = await postavi();
    const prije = await ethers.provider.send("evm_snapshot", []);
    await registar.registriraj(H("letak.pdf"), "Letak");
    await registar.prenesi(1, B.address);
    await indekser.uskladi();
    const stari = indekser.trazi("letak");
    expect(stari.radovi).to.have.length(1);

    await ethers.provider.send("evm_revert", [prije]);
    await registar.connect(C).registriraj(H("foto.jpg"), "Fotografija postava");
    // stari odgovor poziva se na blok koji više ne postoji
    expect(await provjeriRad(citac, stari, stari.radovi[0]))
      .to.equal("indeks opisuje nepostojeći blok");

    await indekser.uskladi();
    expect(indekser.trazi("letak").radovi).to.have.length(0);
    const svi = indekser.trazi("");
    expect(svi.radovi.map((r: any) => r.naziv)).to.deep.equal(
      ["Plakat izložbe", "Katalog izložbe", "Fotografija postava"]);
    for (const rad of svi.radovi) {
      expect(await provjeriRad(citac, svi, rad)).to.equal("odgovara ugovoru");
    }
  });
});

describe("Pretraga u ugovoru", function () {
  it("trošak raste s brojem radova", async function () {
    const ugovor = await ethers.deployContract("PretragaUUgovoru");
    const gas: Record<number, bigint> = {};
    let n = 0;
    for (const cilj of [10, 100, 1000]) {
      while (n < cilj) {
        const k = Math.min(cilj - n, 100);
        await ugovor.dodaj(Array.from({ length: k }, (_, i) => `Rad ${n + i + 1}`));
        n += k;
      }
      gas[cilj] = await ugovor.pronadi.estimateGas(`Rad ${cilj}`);
      console.log(`      ${cilj} radova: ${gas[cilj]} gasa`);
    }
    expect(gas[1000] > 9n * gas[100]).to.equal(true);
  });
});
