import { expect } from "chai";
import { network } from "hardhat";
const { ethers } = await network.create();
describe("NagradniFond (vježba)", function () {
  it("dijeljenje prije množenja: 10 wei, 3 boda od 4 daje 6 wei umjesto 7", async function () {
    const [A, B] = await ethers.getSigners();
    const f = await ethers.deployContract("NagradniFond");
    await f.dodijeli(A.address, 3); await f.dodijeli(B.address, 1);
    await A.sendTransaction({ to: await f.getAddress(), value: 10n });
    await expect(f.connect(A).isplati()).to.changeEtherBalance(ethers, f, -6n);
  });
  it("bez dodijeljenih bodova isplati pada (dijeljenje s nulom)", async function () {
    const f = await ethers.deployContract("NagradniFond");
    await expect(f.isplati()).to.be.revertedWithPanic(0x12);
  });
});
