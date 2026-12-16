import { expect } from "chai";
import { network } from "hardhat";

const { ethers, networkHelpers } = await network.create();
const H = (ime: string) => ethers.keccak256(ethers.toUtf8Bytes(ime));
const gwei = (x: string) => ethers.parseUnits(x, "gwei");

describe("Preduhitrivanje", function () {
  it("bez zaštite: C kopira sažetak s većom naknadom i biva zapisan prvi", async function () {
    const [A, , C] = await ethers.getSigners();
    const registar = await ethers.deployContract("Registar");
    await ethers.provider.send("evm_setAutomine", [false]);
    const txA = await registar.connect(A).registriraj(H("plakat.png"), "Plakat izložbe",
      { maxPriorityFeePerGas: gwei("1"), maxFeePerGas: gwei("100"), gasLimit: 300000 });
    const txC = await registar.connect(C).registriraj(H("plakat.png"), "Plakat izložbe",
      { maxPriorityFeePerGas: gwei("3"), maxFeePerGas: gwei("100"), gasLimit: 300000 });
    await networkHelpers.mine();
    await ethers.provider.send("evm_setAutomine", [true]);
    const [rA, rC] = [await ethers.provider.getTransactionReceipt(txA.hash), await ethers.provider.getTransactionReceipt(txC.hash)];
    expect(rC!.index).to.be.lessThan(rA!.index);          // veća naknada, raniji položaj u bloku
    expect(rC!.status).to.equal(1);
    expect(rA!.status).to.equal(0);
    expect(await registar.vlasnikRada(1)).to.equal(C.address);
  });

  it("obveza i otkrivanje: kopirana tajna ne pomaže bez vlastite obveze", async function () {
    const [A, , C] = await ethers.getSigners();
    const r = await ethers.deployContract("RegistarSObvezom");
    const tajna = ethers.hexlify(ethers.randomBytes(32));
    const obveza = ethers.keccak256(ethers.AbiCoder.defaultAbiCoder().encode(
      ["address", "bytes32", "bytes32"], [A.address, H("plakat.png"), tajna]));
    await r.connect(A).obvezi(obveza);
    await expect(r.connect(C).otkrij(H("plakat.png"), tajna)).to.be.revertedWithCustomError(r, "NemaObveze");
    await expect(r.connect(A).otkrij(H("plakat.png"), tajna)).to.emit(r, "Registriran").withArgs(H("plakat.png"), A.address);
  });

  it("obveza i otkrivanje: otkrivanje u istom bloku kao obveza se odbija", async function () {
    const [A] = await ethers.getSigners();
    const r = await ethers.deployContract("RegistarSObvezom");
    const tajna = ethers.hexlify(ethers.randomBytes(32));
    const obveza = ethers.keccak256(ethers.AbiCoder.defaultAbiCoder().encode(
      ["address", "bytes32", "bytes32"], [A.address, H("plakat.png"), tajna]));
    await ethers.provider.send("evm_setAutomine", [false]);
    await r.connect(A).obvezi(obveza, { gasLimit: 200000 });
    const tx = await r.connect(A).otkrij(H("plakat.png"), tajna, { gasLimit: 200000 });
    await networkHelpers.mine();
    await ethers.provider.send("evm_setAutomine", [true]);
    expect((await ethers.provider.getTransactionReceipt(tx.hash))!.status).to.equal(0);
  });

  it("obveza i otkrivanje: C ne može prepisati tuđu obvezu i tako odgoditi otkrivanje", async function () {
    const [A, , C] = await ethers.getSigners();
    const r = await ethers.deployContract("RegistarSObvezom");
    const tajna = ethers.hexlify(ethers.randomBytes(32));
    const obveza = ethers.keccak256(ethers.AbiCoder.defaultAbiCoder().encode(
      ["address", "bytes32", "bytes32"], [A.address, H("plakat.png"), tajna]));
    await r.connect(A).obvezi(obveza);
    await ethers.provider.send("evm_setAutomine", [false]);
    const txC = await r.connect(C).obvezi(obveza,
      { maxPriorityFeePerGas: gwei("3"), maxFeePerGas: gwei("100"), gasLimit: 200000 });
    const txA = await r.connect(A).otkrij(H("plakat.png"), tajna,
      { maxPriorityFeePerGas: gwei("1"), maxFeePerGas: gwei("100"), gasLimit: 200000 });
    await networkHelpers.mine();
    await ethers.provider.send("evm_setAutomine", [true]);
    const [rA, rC] = [await ethers.provider.getTransactionReceipt(txA.hash), await ethers.provider.getTransactionReceipt(txC.hash)];
    expect(rC!.index).to.be.lessThan(rA!.index);
    expect(rC!.status).to.equal(0);                       // ObvezaPostoji
    expect(rA!.status).to.equal(1);
    expect(await r.prviVlasnik(H("plakat.png"))).to.equal(A.address);
  });
});
