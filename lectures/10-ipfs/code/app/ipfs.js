import { CID } from "multiformats/cid";
import * as raw from "multiformats/codecs/raw";
import { sha256 } from "multiformats/hashes/sha2";

// Pristupnik lokalnog IPFS čvora (kubo, `ipfs daemon`).
export const PRISTUPNIK = "http://127.0.0.1:8080";

// Sadržaj koji nitko nema pristupnik traži dugo; čekamo najviše 10 s.
export async function dohvati(adresa) {
  const odgovor = await fetch(adresa, { signal: AbortSignal.timeout(10_000) });
  if (!odgovor.ok) throw new Error(`pristupnik: ${odgovor.status}`);
  return new Uint8Array(await odgovor.arrayBuffer());
}

// Dohvaća blok i sam provjerava da odgovara CID-u.
// shortcut: samo CID-ovi s kodekom raw (jedan blok, do 256 KiB);
// za veće datoteke provjerava se cijeli DAG (npr. @helia/verified-fetch)
export async function dohvatiProvjereno(tekst) {
  const cid = CID.parse(tekst);
  if (cid.code !== raw.code) throw new Error("očekivan CID bafkrei…");
  const bajtovi = await dohvati(`${PRISTUPNIK}/ipfs/${cid}?format=raw`);
  const izracunat = CID.create(1, raw.code, await sha256.digest(bajtovi));
  if (!izracunat.equals(cid)) throw new Error("sadržaj ne odgovara CID-u");
  return bajtovi;
}

// ipfs://<CID>/put → adresa na pristupniku; ostale sheme se odbijaju.
export function uPristupnik(uri) {
  if (!uri?.startsWith("ipfs://")) throw new Error("slika nije na IPFS-u");
  return `${PRISTUPNIK}/ipfs/${uri.slice("ipfs://".length)}`;
}
