import { expect } from "chai";
import { network } from "hardhat";

const { ethers } = await network.create();
const H = (ime: string) => ethers.keccak256(ethers.toUtf8Bytes(ime));

describe("Registar", function () {
  async function postavi() {
    const [A, B, C] = await ethers.getSigners();
    const registar = await ethers.deployContract("Registar");   // A postavlja i postaje administrator
    return { registar, A, B, C };
  }

  it("zapisuje rad i objavljuje događaj Registriran", async function () {
    const { registar, A } = await postavi();
    await expect(registar.registriraj(H("plakat.png"), "Plakat izložbe"))
      .to.emit(registar, "Registriran")
      .withArgs(1n, A.address, H("plakat.png"));
    expect(await registar.vlasnikRada(1)).to.equal(A.address);
  });

  it("odbija isti sažetak drugi put", async function () {
    const { registar, C } = await postavi();
    await registar.registriraj(H("plakat.png"), "Plakat izložbe");
    await expect(registar.connect(C).registriraj(H("plakat.png"), "Moj plakat"))
      .to.be.revertedWithCustomError(registar, "VecRegistriran")
      .withArgs(H("plakat.png"), 1n);
  });

  it("dopušta prijenos samo vlasniku", async function () {
    const { registar, B, C } = await postavi();
    await registar.registriraj(H("plakat.png"), "Plakat izložbe");
    await expect(registar.connect(B).prenesi(1, C.address))
      .to.be.revertedWithCustomError(registar, "NisiVlasnik")
      .withArgs(1n, B.address);
  });

  it("vlasnik prenosi rad", async function () {
    const { registar, A, B } = await postavi();
    await registar.registriraj(H("plakat.png"), "Plakat izložbe");
    await expect(registar.prenesi(1, B.address))
      .to.emit(registar, "Prenesen").withArgs(1n, A.address, B.address);
    expect(await registar.vlasnikRada(1)).to.equal(B.address);
  });

  it("odbija prijenos na adresu 0", async function () {
    const { registar } = await postavi();
    await registar.registriraj(H("plakat.png"), "Plakat izložbe");
    await expect(registar.prenesi(1, ethers.ZeroAddress))
      .to.be.revertedWithCustomError(registar, "NevaljanaAdresa");
  });

  it("samo administrator označava spor", async function () {
    const { registar, A, B } = await postavi();
    await registar.connect(B).registriraj(H("katalog.pdf"), "Katalog 2026.");
    await expect(registar.connect(B).oznaciSporan(1, true))
      .to.be.revertedWithCustomError(registar, "SamoAdministrator")
      .withArgs(B.address);
    await expect(registar.connect(A).oznaciSporan(1, true))
      .to.emit(registar, "OznakaSpora").withArgs(1n, true);
    expect((await registar.radovi(1)).sporan).to.equal(true);
  });
});
