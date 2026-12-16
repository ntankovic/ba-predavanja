/* Interactive simulations for lecture 11.
 * Embedded as <div class="cl" data-w="place|index|dao"></div>.
 * Shared look copied from lecture 09 (web3-lab.js). Teaching models:
 * place: where five parts of the registry can live and what follows;
 * index: the checks of ../code/app/provjera.js over a tiny event history (block labels are illustrative);
 * dao: quorum and majority counted as in OpenZeppelin GovernorCountingSimple (quorum = for + abstain, for > against).
 */
(function () {
  'use strict';
  if (window.__archLab) return;
  window.__archLab = true;
  /* ---------- shared look (lecture 04 style) ---------- */
  var C = { ink: '#20384d', muted: '#5d7282', blue: '#1585b4', amber: '#c27612', green: '#2f7a4f', red: '#b23a48',
            line: '#d5e1e8', paper: '#f7fafc', violet: '#6d5fa6' };
  var CSS = '' +
    '.cl{font-family:"Source Sans 3","Source Sans Pro",Arial,sans-serif;color:' + C.ink + ';text-align:left;font-size:20px;line-height:1.3;margin-top:-4px}' +
    '.cl *{box-sizing:border-box}' +
    '.cl button{font:inherit;font-size:18px;padding:5px 13px;border:1.5px solid #b8cad6;border-radius:9px;background:#fff;color:' + C.ink + ';cursor:pointer}' +
    '.cl button:hover{background:#eef6fa}' +
    '.cl button.go{background:' + C.blue + ';border-color:' + C.blue + ';color:#fff;font-weight:700}' +
    '.cl button.atk{border-color:#e3a5ad;color:' + C.red + ';font-weight:600}' +
    '.cl button.on{background:#e7f3fb;border-color:' + C.blue + ';font-weight:700}' +
    '.cl select,.cl input[type=number]{font:inherit;font-size:18px;padding:3px 8px;border:1.5px solid #b8cad6;border-radius:8px;background:#fff;color:' + C.ink + '}' +
    '.cl input[type=number]{width:70px}' +
    '.cl label{display:inline-flex;gap:7px;align-items:center;font-size:18px}' +
    '.cl .row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}' +
    '.cl .muted{color:' + C.muted + '}' +
    '.cl .card{background:' + C.paper + ';border:1px solid ' + C.line + ';border-radius:14px;padding:10px 14px;box-shadow:0 2px 6px #24445c0d}' +
    '.cl .cap{font-size:14px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:' + C.muted + ';margin-bottom:4px}' +
    '.cl-dig{font-family:Menlo,Consolas,monospace;font-size:.86em;white-space:nowrap;display:inline-flex;align-items:center;gap:5px}' +
    '.cl-dig i{display:inline-block;width:.72em;height:.72em;border-radius:50%;flex:none}' +
    '.cl .ok{color:' + C.green + ';font-weight:700}.cl .bad{color:' + C.red + ';font-weight:700}' +
    '.cl .verdict{font-weight:700;padding:8px 14px;border-radius:10px;font-size:19px}' +
    '.cl .v-good{background:#e8f4ec;color:' + C.green + '}.cl .v-bad{background:#fbeaec;color:' + C.red + '}.cl .v-idle{background:#f1f5f8;color:' + C.muted + '}.cl .v-warn{background:#fdf1e1;color:#9a5c0c}' +
    '.cl .mono{font-family:Menlo,Consolas,monospace}' +
    '.cl table.t{border-collapse:collapse;width:100%}.cl table.t th{font-size:15px;color:' + C.muted + ';text-align:left;border-bottom:1.5px solid ' + C.line + ';padding:3px 8px}' +
    '.cl table.t td{padding:3px 8px;border-bottom:1px solid #edf2f5;font-variant-numeric:tabular-nums;font-size:18px}' +
    '.cl .chg{background:#fff3c4;border-radius:4px}' +
    '.cl .acc{display:inline-block;padding:0 8px;border-radius:6px;border:1.5px solid #b5a0d4;background:#f0ebfa;color:#594079;font-weight:700}' +
    '.cl .kv{display:flex;justify-content:space-between;font-size:18px;margin:2px 0}' +
    '.cl input[type=range]{width:200px}' +
    '';

  function injectCss() {
    if (document.getElementById('arch-css')) return;
    var st = document.createElement('style'); st.id = 'arch-css';
    st.textContent = CSS + '.cl svg{width:100%;height:auto;background:#fff;border:1px solid ' + C.line + ';border-radius:12px}' +
      '.cl .vchip{display:inline-block;min-width:44px;text-align:center;padding:2px 6px;margin:2px;border-radius:7px;border:1.5px solid #8fb6cd;background:#eaf3f9;color:#1d4a68;font-weight:700;font-size:17px;cursor:pointer}' +
      '.cl .vchip.sel{background:' + C.blue + ';color:#fff;border-color:' + C.blue + '}' +
      '.cl .bar{height:30px;border-radius:8px;background:#e8eef2;position:relative;overflow:hidden;margin:4px 0}' +
      '.cl .bar b{position:absolute;left:0;top:0;bottom:0}.cl .bar i{position:absolute;top:-2px;bottom:-2px;width:3px;background:' + C.red + '}' +
      '.cl .bar span{position:absolute;left:10px;top:3px;font-weight:700;font-size:17px;color:#fff;text-shadow:0 0 3px #0005}';
    document.head.appendChild(st);
  }
  function el(root, s) { return root.querySelector(s); }
  function pc(x) { return (100 * x).toFixed(1).replace('.', ',') + ' %'; }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;'); }
  function verdict(root, cls, msg) { var o = el(root, '[data-out]'); o.className = 'verdict ' + cls; o.textContent = msg; }

  /* ---------- 1. Placing parts of the application ---------- */
  var MJESTA = ['stanje ugovora', 'izvan, sažetak u ugovoru', 'izvedeno iz blockchaina', 'vlastita baza'];
  // rating: g = suitable, w = possible with a cost or a limit, b = fails the requirement
  var DIJELOVI = [
    { ime: 'vlasnik rada', treba: 'A, B i C moraju vidjeti istog vlasnika', start: 0, m: [
      ['g', 'prijenos oko 30 000 gasa; zapis je javan', 'vlasnika mijenja samo njegov potpis', 'zapis čuvaju svi čvorovi'],
      ['b', 'svaka promjena traži novi sažetak', 'A i B mogu dobiti različite stare datoteke', 'bez datoteke sažetak ne otkriva vlasnika'],
      ['b', 'nema događaja iz kojih bi se izvelo', 'izvor istine ne postoji', 'nema iz čega ponovno izračunati'],
      ['b', 'jeftino i brzo', 'operater sam mijenja vlasnika', 'zapis o vlasništvu nestaje']] },
    { ime: 'slika plakata (909 250 B)', treba: 'svatko mora moći provjeriti da je slika ona registrirana', start: 1, m: [
      ['b', 'oko 628 milijuna gasa, najmanje 38 transakcija', 'sliku nitko ne može neprimjetno zamijeniti', 'zapis čuvaju svi čvorovi'],
      ['g', 'na blockchainu samo 32 bajta', 'zamijenjena slika ne odgovara sažetku', 'slika je nedostupna ako je nitko drugi ne čuva'],
      ['b', 'slika nije u događajima', 'nema izvora za usporedbu', 'nema iz čega ponovno izračunati'],
      ['b', 'jeftino', 'zamijenjena slika se ne otkriva', 'slika nestaje']] },
    { ime: 'pretraga po nazivu', treba: 'brz odgovor koji se može provjeriti', start: 2, m: [
      ['b', 'oko 2,9 milijuna gasa za 1000 radova', 'rezultat provode pravila ugovora', 'zapis čuvaju svi čvorovi'],
      ['w', 'svaki novi rad traži novi sažetak indeksa', 'izmijenjen indeks ne odgovara sažetku', 'treba druga kopija indeksa'],
      ['g', 'trošak snosi operater indeksa', 'vraćeni se redak provjerava u ugovoru; izostavljeni ostaje skriven', 'novi se indeks gradi iz događaja'],
      ['w', 'jeftino i brzo', 'bez veze s ugovorom korisnik nema s čime usporediti', 'popis nestaje s bazom']] },
    { ime: 'e-pošta kontakta', treba: 'privatno, ispravljivo i izbrisivo', start: 3, m: [
      ['b', 'podatak je javan, a povijest ga čuva i nakon brisanja', 'mijenja se samo prema pravilima ugovora', 'zapis ostaje, i kad ga treba izbrisati'],
      ['b', 'sažetak e-adrese može se pogoditi isprobavanjem', 'izmjena se otkriva', 'sažetak ostaje javan'],
      ['b', 'podatak bi morao biti u javnim događajima', 'može se usporediti s događajem', 'povijest ostaje javna'],
      ['g', 'jeftino; može se ispraviti i izbrisati', 'prikazuje krivi kontakt; A, B i C se ipak ne moraju složiti o njemu', 'kontakt treba ponovno upisati']] },
    { ime: 'mjerenja iz prijevoza', treba: 'naknadna izmjena mora biti vidljiva', start: 1, m: [
      ['w', '12 000 mjerenja po 32 bajta: oko 265 milijuna gasa', 'upisana mjerenja ne mijenja, ali je i prije upisa mogao lagati', 'zapis čuvaju svi čvorovi'],
      ['g', 'na blockchainu samo 32 bajta', 'naknadna izmjena ne odgovara sažetku; netočan senzor se ne otkriva', 'mjerenja su izgubljena ako ih nitko drugi ne čuva'],
      ['b', 'mjerenja nisu u događajima', 'nema izvora za usporedbu', 'nema iz čega ponovno izračunati'],
      ['b', 'jeftino', 'mijenja mjerenja bez traga', 'mjerenja nestaju']] }
  ];
  function wPlace(root) {
    var sel, mode;
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><span>Prikaži:</span>' +
      ['trošak i javnost', 'operater laže', 'operater nestane'].map(function (t, i) { return '<button data-m="' + i + '">' + t + '</button>'; }).join('') +
      '<span style="flex:1"></span><button data-a="bad">Sve u ugovor</button><button data-a="db">Sve u vlastitu bazu</button><button data-a="reset">Predloženi raspored</button></div>' +
      '<div class="card"><table class="t"><thead><tr><th style="width:25%">dio i zahtjev</th><th style="width:25%">mjesto</th><th data-h></th></tr></thead><tbody data-rows></tbody></table></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    var T = { g: ['#e8f4ec', 'ok', 'ispunjava zahtjev'], w: ['#fdf1e1', '', 'uz ograničenje'], b: ['#fbeaec', 'bad', 'ne ispunjava zahtjev'] };
    function render() {
      Array.prototype.forEach.call(root.querySelectorAll('[data-m]'), function (b) { b.className = +b.getAttribute('data-m') === mode ? 'on' : ''; });
      el(root, '[data-h]').textContent = ['trošak i javnost', 'ako operater laže', 'ako operater nestane'][mode];
      el(root, '[data-rows]').innerHTML = DIJELOVI.map(function (d, i) {
        var m = d.m[sel[i]], t = T[m[0]];
        return '<tr><td><b>' + d.ime + '</b><br><span class="muted" style="font-size:16px">' + d.treba + '</span></td><td><select data-i="' + i + '" aria-label="mjesto: ' + d.ime + '">' +
          MJESTA.map(function (n, k) { return '<option value="' + k + '"' + (k === sel[i] ? ' selected' : '') + '>' + n + '</option>'; }).join('') +
          '</select></td><td style="background:' + t[0] + '">' + m[mode + 1] + '<br><span class="' + t[1] + '" style="font-size:16px' + (m[0] === 'w' ? ';color:#8a5a1c;font-weight:700' : '') + '">' + t[2] + '</span></td></tr>';
      }).join('');
      var n = { g: 0, w: 0, b: 0 }; DIJELOVI.forEach(function (d, i) { n[d.m[sel[i]][0]]++; });
      verdict(root, n.b ? 'v-bad' : n.w ? 'v-warn' : 'v-good',
        n.b ? 'Broj dijelova koji na odabranom mjestu ne ispunjavaju svoj zahtjev: ' + n.b + ' od 5.' :
        n.w ? 'Svi su zahtjevi ostvarivi, a ' + n.w + (n.w === 1 ? ' dio ima' : ' dijela imaju') + ' dodatno ograničenje.' :
        'Svaki dio ispunjava svoj zahtjev. Na blockchainu su samo vlasnik i dva sažetka.');
    }
    root.addEventListener('change', function (e) { var i = e.target.getAttribute('data-i'); if (i !== null) { sel[+i] = +e.target.value; render(); } });
    root.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('button'); if (!b) return;
      var a = b.getAttribute('data-a');
      if (a === null) mode = +b.getAttribute('data-m');
      else sel = DIJELOVI.map(function (d) { return a === 'bad' ? 0 : a === 'db' ? 3 : d.start; });
      render();
    });
    sel = DIJELOVI.map(function (d) { return d.start; }); mode = 0; render();
  }

  /* ---------- 2. Indexer: lag, lies and a reorganization ---------- */
  var NAZIVI = ['Plakat izložbe', 'Katalog izložbe', 'Letak izložbe', 'Vodič izložbe'], ORG = ['A', 'B', 'C'];
  function stanje(blokovi) { // replays events, like the contract
    var r = [];
    blokovi.forEach(function (b) {
      if (!b.ev) return;
      if (b.ev.t === 'reg') r.push({ id: r.length + 1, naziv: b.ev.naziv, vlasnik: b.ev.v });
      else r[b.ev.id - 1].vlasnik = b.ev.v;
    });
    return r;
  }
  function wIndex(root) {
    var lanac, indeks, mijenja, izostavlja, svi, oznaka;
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><button class="txb" data-a="reg">Registriraj rad</button><button class="txb" data-a="pren">Prenesi rad 1</button>' +
      '<button class="atk" data-a="reorg">Zamijeni zadnji blok</button><button class="go" data-a="sync">Uskladi indeks</button><span style="flex:1"></span><button data-a="reset">Vrati</button></div>' +
      '<div class="row" style="margin-bottom:8px"><span class="muted" style="font-size:18px">Nepošten indekser:</span><label><input type="checkbox" data-o="mij"> mijenja vlasnika rada 1</label>' +
      '<label><input type="checkbox" data-o="izo"> izostavlja rad 2</label></div>' +
      '<div class="card" style="margin-bottom:8px"><div class="cap">blockchain</div><div class="row" data-l style="min-height:46px"></div><div class="cap" style="margin-top:6px">blokovi u indeksu</div><div class="row" data-x style="min-height:46px"></div></div>' +
      '<div class="card"><div class="cap">odgovor indeksera na upit „izložbe” i provjera klijenta</div><table class="t"><thead><tr><th>rad</th><th>naziv</th><th>vlasnik u odgovoru</th><th>vlasnik u ugovoru</th><th>provjera</th></tr></thead><tbody data-rows></tbody></table>' +
      '<div class="row" style="margin-top:6px"><button data-a="svi">Pročitaj sve radove iz ugovora</button><span data-svi style="font-size:18px"></span></div></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    function blok(ev) { oznaka++; lanac.push({ n: lanac.length + 1, h: ('000' + ((oznaka * 40503 + 7919) % 65536).toString(16)).slice(-4), ev: ev }); }
    function uskladi() {
      var k = 0;
      while (k < indeks.length && k < lanac.length && indeks[k].h === lanac[k].h) k++;
      var maknuto = indeks.length - k; indeks = indeks.slice(0, k).concat(lanac.slice(k)); return maknuto;
    }
    function reset() {
      oznaka = 0; lanac = []; blok({ t: 'reg', naziv: NAZIVI[0], v: 'A' }); blok({ t: 'reg', naziv: NAZIVI[1], v: 'B' });
      indeks = lanac.slice(); mijenja = izostavlja = svi = false;
      Array.prototype.forEach.call(root.querySelectorAll('[data-o]'), function (x) { x.checked = false; });
      render('Indeks je usklađen s vrhom blockchaina, pa svaki redak odgovara ugovoru.');
    }
    function odgovor() {
      var r = stanje(indeks), u = stanje(lanac);
      if (mijenja && r[0]) r[0].vlasnik = ORG.filter(function (o) { return o !== r[0].vlasnik && !(u[0] && u[0].vlasnik === o); })[0];
      return izostavlja ? r.filter(function (x) { return x.id !== 2; }) : r;
    }
    function provjeri(rad) { // same order of checks as provjeriRad in code/app/provjera.js
      var isti = function (a) { return a && a.naziv === rad.naziv && a.vlasnik === rad.vlasnik; };
      if (isti(stanje(lanac)[rad.id - 1])) return ['ok', 'odgovara ugovoru'];
      var z = indeks[indeks.length - 1], b = lanac[z.n - 1];
      if (!b || b.h !== z.h) return ['bad', 'indeks opisuje nepostojeći blok'];
      return isti(stanje(lanac.slice(0, z.n))[rad.id - 1]) ? ['kasni', 'indeks kasni'] : ['bad', 'indeks vraća netočan podatak'];
    }
    function opis(ev) { return !ev ? 'bez događaja' : ev.t === 'reg' ? 'Registriran: ' + ev.naziv.split(' ')[0] : 'Prenesen: rad ' + ev.id + ' → ' + ev.v; }
    function crtaj(l, drugi) {
      return l.map(function (b, i) {
        var d = drugi[i], razl = d && d.h !== b.h, c = razl ? '#e3a5ad' : d ? '#9cc9ad' : '#e2bf86';
        return '<div style="border:1.8px solid ' + c + ';border-radius:9px;padding:2px 8px;font-size:15px;line-height:1.25"><b>blok ' + b.n + '</b> <span class="mono muted">' + b.h + '</span><br>' + opis(b.ev) + '</div>';
      }).join('');
    }
    function render(msg, cls) {
      var u = stanje(lanac), o = odgovor(), ish = o.map(provjeri);
      el(root, '[data-l]').innerHTML = crtaj(lanac, indeks); el(root, '[data-x]').innerHTML = crtaj(indeks, lanac);
      el(root, '[data-rows]').innerHTML = o.map(function (r, i) {
        var c = ish[i][0];
        return '<tr><td>' + r.id + '</td><td>' + r.naziv + '</td><td><span class="acc">' + r.vlasnik + '</span></td><td>' + (u[r.id - 1] ? '<span class="acc">' + u[r.id - 1].vlasnik + '</span>' : '<span class="muted">nema tog rada</span>') +
          '</td><td><span class="' + c + '"' + (c === 'kasni' ? ' style="color:#8a5a1c;font-weight:700"' : '') + '>' + ish[i][1] + '</span></td></tr>';
      }).join('');
      var vraceni = o.map(function (r) { return r.id; }), manjka = u.filter(function (r) { return vraceni.indexOf(r.id) < 0; }).map(function (r) { return r.id; });
      el(root, '[data-svi]').innerHTML = !svi ? '<span class="muted">Provjera vraćenih redaka ne govori nedostaje li koji rad.</span>' :
        (manjka.length ? '<span class="bad">Pročitano radova: ' + u.length + '. U odgovoru nedostaje: rad ' + manjka.join(', rad ') + '.</span>' : '<span class="ok">Pročitano radova: ' + u.length + '. Nijedan ne nedostaje.</span>');
      var lose = ish.some(function (x) { return x[0] === 'bad'; }), kasni = ish.some(function (x) { return x[0] === 'kasni'; });
      verdict(root, cls || (lose ? 'v-bad' : kasni ? 'v-warn' : 'v-idle'), msg);
      el(root, '[data-a="reg"]').disabled = u.length >= NAZIVI.length || lanac.length >= 6;
      el(root, '[data-a="pren"]').disabled = lanac.length >= 6;
      el(root, '[data-a="reorg"]').disabled = lanac.length <= 2;
    }
    root.addEventListener('change', function (e) {
      var o = e.target.getAttribute('data-o'); if (!o) return;
      if (o === 'mij') mijenja = e.target.checked; else izostavlja = e.target.checked;
      svi = false;
      render(o === 'mij' ? (mijenja ? 'Indekser u odgovoru navodi drugog vlasnika rada 1. Usporedba s ugovorom to otkriva.' : 'Indekser ponovno vraća vlasnika iz svojeg indeksa.') :
        (izostavlja ? 'Indekser izostavlja rad 2. Vraćeni reci mogu biti točni, ali odgovor nije potpun.' : 'Indekser ponovno vraća rad 2.'), o === 'izo' && izostavlja ? 'v-warn' : '');
    });
    root.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('[data-a]'); if (!a || a.disabled) return; a = a.getAttribute('data-a');
      if (a === 'reset') return reset();
      if (a !== 'svi') svi = false;
      if (a === 'reg') { var u = stanje(lanac); blok({ t: 'reg', naziv: NAZIVI[u.length], v: ORG[u.length % 3] }); render('Rad ' + (u.length + 1) + ' zapisan je u bloku ' + lanac.length + '. Indeks ga ne sadrži dok se ne uskladi.', 'v-warn'); }
      if (a === 'pren') { var v = stanje(lanac)[0].vlasnik, n = ORG[(ORG.indexOf(v) + 2) % 3]; blok({ t: 'pren', id: 1, v: n }); render('Rad 1 prenesen je s ' + v + ' na ' + n + ' u bloku ' + lanac.length + '. Indeks to još ne zna.', 'v-warn'); }
      if (a === 'reorg') { var s = lanac.pop(); blok(null); render('Blok ' + s.n + ' zamijenjen je blokom bez događaja. ' + (indeks.length >= s.n ? 'Indeks i dalje sadrži stari blok, pa ga mora ukloniti pri usklađivanju.' : 'Indeks stari blok nije ni sadržavao.'), 'v-warn'); }
      if (a === 'sync') { var pr = indeks.length, m = uskladi(), d = indeks.length - pr + m; render(m || d ? 'Uklonjeno zamijenjenih blokova: ' + m + '. Dodano novih blokova: ' + d + '.' + (mijenja || izostavlja ? ' Nepošten indekser i dalje mijenja odgovor.' : '') : 'Indeks je već bio usklađen.' + (mijenja || izostavlja ? ' Nepošten indekser i dalje mijenja odgovor.' : '')); }
      if (a === 'svi') { svi = true; render('Klijent je pročitao svaki rad iz ugovora: potpuna provjera, ali jedan upit po radu.'); }
    });
    reset();
  }

  /* ---------- 3. Token-weighted vote ---------- */
  function wDao(root) {
    var CL = ['A muzej', 'B galerija', 'C udruga', 'D arhiv', 'E fakultet'];
    var RAS = { 'podijeljeno': [34, 25, 20, 12, 9], 'ravnomjerno': [20, 20, 20, 20, 20], 'koncentrirano': [52, 18, 14, 10, 6] };
    var G = ['za', 'protiv', 'suzdržan', 'nije glasao'], COL = [C.green, C.red, '#9a6a1f', '#a4b0ba'];
    var ras, gl, kv;
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><span>Raspodjela 100 glasova:</span>' + Object.keys(RAS).map(function (k) { return '<button data-r="' + k + '">' + k + '</button>'; }).join('') +
      '<span style="flex:1"></span><label>kvorum <input type="range" min="10" max="90" step="5" data-k aria-label="kvorum"> <b data-kv style="width:48px"></b></label><button data-a="reset">Vrati</button></div>' +
      '<div style="display:grid;grid-template-columns:1.35fr 1fr;gap:10px"><div class="card"><div class="cap">prijedlog: udruga C preuzima označavanje spora</div><table class="t"><thead><tr><th>član</th><th>glasovi</th><th>odluka člana</th></tr></thead><tbody data-rows></tbody></table></div>' +
      '<div class="card"><div class="cap">zbroj glasova</div><div data-bar></div><div data-sum></div></div></div><div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    function reset() { ras = 'podijeljeno'; gl = [0, 1, 0, 3, 3]; kv = 40; render(); }
    function render() {
      var w = RAS[ras], z = [0, 0, 0, 0], ljudi = [0, 0, 0, 0];
      gl.forEach(function (g, i) { z[g] += w[i]; ljudi[g]++; });
      Array.prototype.forEach.call(root.querySelectorAll('[data-r]'), function (b) { b.className = b.getAttribute('data-r') === ras ? 'on' : ''; });
      el(root, '[data-k]').value = kv; el(root, '[data-kv]').textContent = kv + ' %';
      el(root, '[data-rows]').innerHTML = CL.map(function (c, i) {
        return '<tr><td>' + c + '</td><td><b>' + w[i] + '</b></td><td>' + G.map(function (g, k) { return '<button data-i="' + i + '" data-g="' + k + '" aria-pressed="' + (gl[i] === k) + '" style="font-size:16px;padding:3px 8px;margin-right:3px' + (gl[i] === k ? ';background:' + COL[k] + ';border-color:' + COL[k] + ';color:#fff;font-weight:700' : '') + '">' + g + '</button>'; }).join('') + '</td></tr>';
      }).join('');
      var x = 0;
      el(root, '[data-bar]').innerHTML = '<div style="position:relative;height:34px;border-radius:8px;background:#e8eef2;overflow:hidden;margin:4px 0">' + [0, 2, 1].map(function (k) { var s = '<b style="position:absolute;top:0;bottom:0;left:' + x + '%;width:' + z[k] + '%;background:' + COL[k] + '"></b>'; x += z[k]; return s; }).join('') + '</div>';
      var kvor = z[0] + z[2] >= kv, vec = z[0] > z[1];
      var red = w.slice().sort(function (a, b) { return b - a; }), s = 0, n = 0; while (s <= 50) s += red[n++];
      el(root, '[data-sum]').innerHTML = [0, 1, 2, 3].map(function (k) { return '<div class="kv"><span style="color:' + (k === 3 ? C.muted : COL[k]) + ';font-weight:700">' + G[k] + '</span><b>' + z[k] + '</b></div>'; }).join('') +
        '<hr style="border:0;border-top:1px solid ' + C.line + ';margin:6px 0"><div class="kv"><span>kvorum: za + suzdržan ≥ ' + kv + '</span><span class="' + (kvor ? 'ok' : 'bad') + '">' + (z[0] + z[2]) + (kvor ? ' da' : ' ne') + '</span></div>' +
        '<div class="kv"><span>većina: za &gt; protiv</span><span class="' + (vec ? 'ok' : 'bad') + '">' + (vec ? 'da' : 'ne') + '</span></div>' +
        '<div class="kv"><span>članova za : protiv</span><b>' + ljudi[0] + ' : ' + ljudi[1] + '</b></div>' +
        '<div class="kv"><span>najmanje članova s više od 50 glasova</span><b>' + n + '</b></div>';
      var usv = kvor && vec;
      var dod = usv && ljudi[0] < ljudi[1] ? ' Usvojen je iako je više članova glasovalo protiv.' : !usv && kvor && ljudi[0] > ljudi[1] ? ' Nije usvojen iako je više članova glasovalo za.' : n === 1 ? ' Jedan član ima više od polovice glasova, pa ostali ne mogu ništa usvojiti ako on glasuje protiv.' : '';
      verdict(root, usv ? 'v-good' : 'v-bad', (usv ? 'Prijedlog je usvojen, a ugovor ga može izvršiti.' : 'Prijedlog nije usvojen: ' + (!kvor && !vec ? 'nema ni kvoruma ni većine.' : !kvor ? 'nema kvoruma.' : 'glasova za nije više nego glasova protiv.')) + dod);
    }
    root.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('button'); if (!b) return;
      if (b.hasAttribute('data-r')) ras = b.getAttribute('data-r');
      else if (b.hasAttribute('data-g')) gl[+b.getAttribute('data-i')] = +b.getAttribute('data-g');
      else return reset();
      render();
    });
    el(root, '[data-k]').addEventListener('input', function (e) { kv = +e.target.value; render(); });
    reset();
  }

  var WIDGETS = { place: wPlace, index: wIndex, dao: wDao };
  function init() {
    injectCss();
    if (!document.getElementById('arch-extra-css')) { var st = document.createElement('style'); st.id = 'arch-extra-css'; st.textContent = '.cl button.txb{border-color:#e2a85b;background:#fdf1e1;color:#8a5a1c;font-weight:700}.cl button:disabled{opacity:.45;cursor:default}.cl select{max-width:100%}'; document.head.appendChild(st); }
    Array.prototype.forEach.call(document.querySelectorAll('.cl[data-w]'), function (e) {
      if (e.__archDone) return; e.__archDone = true;
      var f = WIDGETS[e.getAttribute('data-w')]; if (f) f(e);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
