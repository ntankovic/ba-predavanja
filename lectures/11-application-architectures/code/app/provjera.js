// Klijentova provjera odgovora indeksera prema ugovoru.
// odgovor = { blok, hash, radovi: [{ id, naziv, vlasnik, sazetak }] }
const isti = (a, b) =>
  a.naziv === b.naziv && a.vlasnik === b.vlasnik && a.sazetak === b.sazetak;

// Ispravnost: je li vraćeni rad jednak zapisu u ugovoru?
export async function provjeriRad(registar, odgovor, rad) {
  if (isti(rad, await registar.radovi(rad.id))) return "odgovara ugovoru";
  // razlika još ne znači laž: indeks možda kasni
  const blok = await registar.runner.provider.getBlock(odgovor.blok);
  if (blok?.hash !== odgovor.hash) return "indeks opisuje nepostojeći blok";
  const tada = await registar.radovi(rad.id, { blockTag: odgovor.blok });
  return isti(rad, tada) ? "indeks kasni" : "indeks vraća netočan podatak";
}

// Potpunost: koji su radovi s traženim nazivom izostavljeni?
// shortcut: čita sve radove, jedan upit po radu; za velik registar preskupo
export async function izostavljeni(registar, odgovor, trazi) {
  const vraceni = new Set(odgovor.radovi.map((r) => r.id));
  const ukupno = Number(await registar.brojRadova());
  const manjkaju = [];
  for (let id = 1; id <= ukupno; id++) {
    const { naziv } = await registar.radovi(id);
    const odgovara = naziv.toLowerCase().includes(trazi.toLowerCase());
    if (odgovara && !vraceni.has(id)) manjkaju.push(id);
  }
  return manjkaju;
}
