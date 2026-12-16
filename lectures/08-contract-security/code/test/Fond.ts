import { expect } from "chai";
import { network } from "hardhat";

const { ethers } = await network.create();
const eth = (x: string) => ethers.parseEther(x);

describe("Fond i ponovni ulazak", function () {
  async function postavi(ime: string) {
    const [A, B, C] = await ethers.getSigners();
    const fond = await ethers.deployContract(ime);
    await fond.connect(A).polozi({ value: eth("5") });
    await fond.connect(B).polozi({ value: eth("5") });
    const napadac = await ethers.deployContract("Napadac", [await fond.getAddress()], C);
    return { fond, napadac, A, B, C };
  }

  it("ranjivi fond: napadač s 1 ETH odnosi svih 11 ETH", async function () {
    const { fond, napadac, C } = await postavi("FondRanjiv");
    await napadac.connect(C).napadni({ value: eth("1") });
    expect(await ethers.provider.getBalance(fond)).to.equal(0n);
    expect(await ethers.provider.getBalance(napadac)).to.equal(eth("11"));
    expect(await napadac.ulazaka()).to.equal(11n);
    expect(await fond.saldo(await napadac.getAddress())).to.equal(0n);
  });

  it("ispravljeni fond: isti napad poništava se u cijelosti", async function () {
    const { fond, napadac, C } = await postavi("FondIspravljen");
    await expect(napadac.connect(C).napadni({ value: eth("1") })).to.be.revertedWith("slanje nije uspjelo");
    expect(await ethers.provider.getBalance(fond)).to.equal(eth("10"));
  });

  it("ispravljeni fond: pošteno povlačenje radi", async function () {
    const { fond, A } = await postavi("FondIspravljen");
    await expect(fond.connect(A).povuci()).to.changeEtherBalances(ethers, [A, fond], [eth("5"), -eth("5")]);
  });
});
