// HTTP poslužitelj indeksera: GET /radovi?trazi=plakat
import { createServer } from "node:http";
import { JsonRpcProvider } from "ethers";
import { Indekser } from "./indekser.js";
import { ADRESA, RPC } from "../app/registar.js";

const provider = new JsonRpcProvider(process.env.RPC ?? RPC, undefined, {
  cacheTimeout: -1, // bez međuspremnika: indekser mora vidjeti reorganizaciju
});
const indekser = new Indekser(provider, process.env.ADRESA ?? ADRESA);
const PORT = Number(process.env.PORT ?? 3011);

async function prati() {
  try {
    await indekser.uskladi();
  } catch (e) {
    console.error(`Usklađivanje nije uspjelo: ${e.shortMessage ?? e.message}`);
  }
  setTimeout(prati, 1000);
}
prati();

createServer((zahtjev, odgovor) => {
  const url = new URL(zahtjev.url, "http://localhost");
  odgovor.setHeader("Access-Control-Allow-Origin", "*"); // javni podaci
  odgovor.setHeader("Content-Type", "application/json; charset=utf-8");
  if (zahtjev.method !== "GET" || url.pathname !== "/radovi") {
    odgovor.statusCode = 404;
    return odgovor.end('{"greska":"upotrijebite GET /radovi?trazi=…"}');
  }
  odgovor.end(JSON.stringify(indekser.trazi(url.searchParams.get("trazi") ?? "")));
}).listen(PORT, "127.0.0.1", () =>
  console.log(`Indekser: http://127.0.0.1:${PORT}/radovi?trazi=`));
