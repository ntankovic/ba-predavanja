import { DatabaseSync } from "node:sqlite";
import { Contract } from "ethers";
import { ABI } from "../app/registar.js";

const SHEMA = `
CREATE TABLE IF NOT EXISTS blokovi (broj INTEGER PRIMARY KEY, hash TEXT);
CREATE TABLE IF NOT EXISTS radovi (
  id INTEGER PRIMARY KEY, naziv TEXT, sazetak TEXT, blok INTEGER);
CREATE TABLE IF NOT EXISTS vlasnici (
  id INTEGER, vlasnik TEXT, blok INTEGER, redni INTEGER,
  PRIMARY KEY (blok, redni));`;

export class Indekser {
  // odBloka: blok u kojem je ugovor postavljen (lokalno je dovoljna 0)
  constructor(provider, adresa, datoteka = ":memory:", odBloka = 0) {
    this.provider = provider;
    this.registar = new Contract(adresa, ABI, provider);
    this.odBloka = odBloka;
    this.db = new DatabaseSync(datoteka);
    this.db.exec(SHEMA);
  }

  zadnjiBlok() {
    return this.db
      .prepare("SELECT broj, hash FROM blokovi ORDER BY broj DESC LIMIT 1")
      .get();
  }

  // Dovodi indeks do trenutačnog vrha blockchaina.
  async uskladi() {
    await this.ukloniZamijenjene();
    const vrh = await this.provider.getBlockNumber();
    let broj = (this.zadnjiBlok()?.broj ?? this.odBloka - 1) + 1;
    while (broj <= vrh && (await this.obradi(broj))) broj++;
  }

  // Reorganizacija: briši od vrha dok se sažetak bloka ne podudara.
  async ukloniZamijenjene() {
    let z;
    while ((z = this.zadnjiBlok())) {
      const blok = await this.provider.getBlock(z.broj);
      if (blok?.hash === z.hash) return; // zajednički blok
      this.transakcija(() => {
        this.db.prepare("DELETE FROM radovi WHERE blok = ?").run(z.broj);
        this.db.prepare("DELETE FROM vlasnici WHERE blok = ?").run(z.broj);
        this.db.prepare("DELETE FROM blokovi WHERE broj = ?").run(z.broj);
      });
    }
  }

  // Upisuje događaje jednog bloka; false ako se blok u međuvremenu promijenio.
  async obradi(broj) {
    const blok = await this.provider.getBlock(broj);
    const prethodni = this.zadnjiBlok();
    if (!blok || (prethodni && blok.parentHash !== prethodni.hash)) return false;
    const zapisi = await this.provider.getLogs({
      address: this.registar.target, blockHash: blok.hash });
    const novi = [];
    for (const z of zapisi) {
      const d = this.registar.interface.parseLog(z);
      if (d?.name === "Registriran") {
        // naziv nije u događaju; čita se iz pohrane i nikad se ne mijenja,
        // pa je dovoljno trenutačno stanje
        const rad = await this.registar.radovi(d.args.id);
        novi.push({ z, d, naziv: rad.naziv, vlasnik: d.args.vlasnik });
      }
      if (d?.name === "Prenesen") novi.push({ z, d, vlasnik: d.args.na });
    }
    this.transakcija(() => {
      for (const { z, d, naziv, vlasnik } of novi) {
        const id = Number(d.args.id);
        if (d.name === "Registriran") {
          this.db.prepare("INSERT INTO radovi VALUES (?, ?, ?, ?)")
            .run(id, naziv, d.args.sazetak, broj);
        }
        this.db.prepare("INSERT INTO vlasnici VALUES (?, ?, ?, ?)")
          .run(id, vlasnik, broj, z.index);
      }
      this.db.prepare("INSERT INTO blokovi VALUES (?, ?)").run(broj, blok.hash);
    });
    return true;
  }

  // Blok se upisuje cijeli ili nikako, i kad se indekser prekine.
  transakcija(posao) {
    this.db.exec("BEGIN");
    try {
      posao();
      this.db.exec("COMMIT");
    } catch (e) {
      this.db.exec("ROLLBACK");
      throw e;
    }
  }

  // shortcut: instr čita cijelu tablicu, a lower() mijenja samo ASCII slova;
  // za velik registar ili složeniju pretragu upotrijebiti FTS5
  trazi(tekst) {
    const radovi = this.db.prepare(`
      SELECT id, naziv, sazetak, (SELECT vlasnik FROM vlasnici v
        WHERE v.id = r.id ORDER BY blok DESC, redni DESC LIMIT 1) AS vlasnik
      FROM radovi r WHERE instr(lower(naziv), lower(?)) > 0 ORDER BY id`);
    const vrh = this.zadnjiBlok();
    return { blok: vrh?.broj, hash: vrh?.hash, radovi: radovi.all(tekst) };
  }
}
