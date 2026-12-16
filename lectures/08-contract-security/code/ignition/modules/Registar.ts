import { buildModule } from "@nomicfoundation/hardhat-ignition/modules";

export default buildModule("RegistarModule", (m) => {
  const registar = m.contract("Registar");
  return { registar };
});
