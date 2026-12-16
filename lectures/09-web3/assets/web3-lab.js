/* Interactive simulations for lecture 09.
 * Embedded as <div class="cl" data-w="abi|tx|events"></div>.
 * Shared look copied from lecture 08 (sec-lab.js). Teaching models of the registry frontend in ../code/app:
 * ABI encoding of three registry calls (selectors computed with ethers 6), the transaction states the
 * interface shows (outcomes observed on a local Hardhat 3 node, 2026-12-10), and event logs with a
 * chain reorganization (the JSON-RPC log field `removed`). Hashes and block numbers are illustrative.
 */
(function () {
  'use strict';
  if (window.__w3Lab) return;
  window.__w3Lab = true;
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
    if (document.getElementById('w3-css')) return;
    var st = document.createElement('style'); st.id = 'w3-css';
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
  function codeBox(lines, cur, done, bad) {
    return lines.map(function (l, i) {
      var c = i === cur ? (bad ? ' class="cur bad"' : ' class="cur"') : (done && done[i] ? ' class="done"' : '');
      return '<div' + c + '>' + esc(l) + '</div>';
    }).join('');
  }
  var CODE_CSS = '.cl .code{font-family:Menlo,Consolas,monospace;font-size:17px;line-height:1.45;padding:8px 6px}' +
    '.cl .code div{padding:0 8px;border-radius:5px;white-space:pre}.cl .code div.cur{background:' + C.blue + ';color:#fff}' +
    '.cl .code div.cur.bad{background:' + C.red + '}.cl .code div.done{color:' + C.muted + '}' +
    '.cl .term{font-family:Menlo,Consolas,monospace;font-size:14px;line-height:1.45;background:#1f2b35;color:#dfe8ee;border-radius:12px;padding:8px 12px;height:150px;overflow:auto}' +
    '.cl .term .ok{color:#8fd6a5}.cl .term .bad{color:#f19aa5}.cl .term .call{color:#8fc6ea}' +
    '.cl button.tx{border-color:#e2a85b;background:#fdf1e1;color:#8a5a1c;font-weight:700}.cl button.view{border-color:#7fb6d6;background:#e7f3fb;color:#1d4a68;font-weight:700}';

  /* ---------- 1. ABI encoding of a call ---------- */
  var FN = {
    vlasnikRada: { sel: 'e8fd9bd0', sig: 'vlasnikRada(uint256)', args: ['id'] },
    prenesi: { sel: 'be92eda7', sig: 'prenesi(uint256,address)', args: ['id', 'adresa'] },
    registriraj: { sel: 'afe7ea8b', sig: 'registriraj(bytes32,string)', args: ['sazetak', 'naziv'] }
  };
  function pad(h, right) { while (h.length % 64) h = right ? h + '0' : '0' + h; return h; }
  function utf8hex(s) { return Array.prototype.map.call(new TextEncoder().encode(s), function (b) { return ('0' + b.toString(16)).slice(-2); }).join(''); }
  function encode(f, v) {
    var words = [];
    if (f === 'vlasnikRada' || f === 'prenesi') {
      if (!/^\d+$/.test(v.id)) throw 'id mora biti nenegativan cijeli broj';
      words.push(['id (uint256)', pad(BigInt(v.id).toString(16)), 'b']);
    }
    if (f === 'prenesi') {
      var a = v.adresa.toLowerCase().replace(/^0x/, '');
      if (!/^[0-9a-f]{40}$/.test(a)) throw 'adresa mora imati 20 bajtova (40 heksadekadskih znamenki)';
      words.push(['noviVlasnik (address)', pad(a), 'b']);
    }
    if (f === 'registriraj') {
      var h = v.sazetak.toLowerCase().replace(/^0x/, '');
      if (!/^[0-9a-f]{64}$/.test(h)) throw 'sažetak mora imati 32 bajta (64 heksadekadske znamenke)';
      var d = utf8hex(v.naziv), n = d.length / 2;
      words.push(['sazetak (bytes32)', h, 'b']);
      words.push(['pomak do naziva: 64', pad((64).toString(16)), 'v']);
      words.push(['duljina naziva: ' + n + ' B', pad(n.toString(16)), 'v']);
      var p = n ? pad(d, true) : '';
      for (var i = 0; i < p.length; i += 64) words.push(['naziv, dio ' + (i / 64 + 1), p.slice(i, i + 64), 'v']);
    }
    return words;
  }
  function wAbi(root) {
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><span>funkcija:</span>' +
      Object.keys(FN).map(function (k, i) { return '<button data-f="' + k + '"' + (i === 2 ? ' class="on"' : '') + '>' + k + '</button>'; }).join('') + '</div>' +
      '<div class="row" style="margin-bottom:8px" data-in></div>' +
      '<div class="card"><div class="cap" data-sig></div><div data-words></div></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    var f = 'registriraj', vals = { id: '1', adresa: '0x70997970C51812dc3A010C7d01b50e0d17dc79C8', sazetak: '0xde4d37a1932c26d847b4338716af1a78bc4adb968b6f4cb6064baac75147bf40', naziv: 'Plakat izložbe' };
    var W = { id: 70, adresa: 470, sazetak: 760, naziv: 230 };
    function inputs() {
      el(root, '[data-in]').innerHTML = FN[f].args.map(function (a) {
        return '<label>' + a + ' <input type="text" data-a="' + a + '" value="' + esc(vals[a]) + '" style="width:' + W[a] + 'px;font:inherit;font-size:16px;font-family:Menlo,Consolas,monospace;padding:3px 6px;border:1.5px solid #b8cad6;border-radius:8px"></label>';
      }).join('');
      Array.prototype.forEach.call(root.querySelectorAll('[data-a]'), function (x) { x.addEventListener('input', function () { vals[x.getAttribute('data-a')] = x.value; render(); }); });
    }
    function render() {
      el(root, '[data-sig]').textContent = 'selektor = prva 4 bajta keccak256("' + FN[f].sig + '")';
      var o = el(root, '[data-out]');
      try {
        var w = encode(f, vals), col = { b: C.blue, v: '#594079' };
        el(root, '[data-words]').innerHTML = '<div class="kv"><span style="color:#9a6a1f;font-weight:700">selektor</span><span class="mono" style="color:#9a6a1f;font-weight:700">0x' + FN[f].sel + '</span></div>' +
          w.map(function (x) { return '<div class="kv"><span style="color:' + col[x[2]] + ';font-weight:600">' + esc(x[0]) + '</span><span class="mono" style="font-size:16px">' + x[1] + '</span></div>'; }).join('');
        o.className = 'verdict v-good';
        o.textContent = 'Podaci poziva: 4 + ' + w.length + ' × 32 = ' + (4 + 32 * w.length) + ' bajta. ' + (f === 'registriraj' ? 'Promjena sažetka mijenja jednu riječ; promjena naziva mijenja njegovu duljinu i podatke, a može i dodati riječ.' : 'Promjena argumenta mijenja samo njegovu riječ od 32 bajta.');
      } catch (err) { el(root, '[data-words]').innerHTML = ''; o.className = 'verdict v-bad'; o.textContent = 'ABI ne može kodirati poziv: ' + err + '.'; }
    }
    root.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('[data-f]'); if (!b) return;
      f = b.getAttribute('data-f'); Array.prototype.forEach.call(root.querySelectorAll('[data-f]'), function (x) { x.className = x === b ? 'on' : ''; });
      inputs(); render();
    });
    inputs(); render();
  }

  /* ---------- 2. Transaction states in the interface ---------- */
  function wTx(root) {
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><label><input type="checkbox" data-o="dup"> datoteka je već registrirana</label>' +
      '<label><input type="checkbox" data-o="rej"> korisnik odbija potpis</label><label><input type="checkbox" data-o="fr"> C preduhitruje s većom naknadom</label>' +
      '<span style="flex:1"></span><button class="go" data-a="step">Sljedeći korak</button><button data-a="reset">Vrati</button></div>' +
      '<div style="display:grid;grid-template-columns:1.1fr 1fr;gap:10px"><div class="card"><div class="cap">JSON-RPC i novčanik</div><div data-log style="font-size:17px;min-height:190px"></div></div>' +
      '<div class="card"><div class="cap">stanje u sučelju</div><div data-states style="font-size:18px"></div></div></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    var STATES = ['priprema', 'čeka potpis', 'poslano', 'u bloku', 'konačno'];
    var k, log, cur, end;
    function opt(n) { return el(root, '[data-o="' + n + '"]').checked; }
    function reset() { k = 0; log = []; cur = -1; end = null; render('Korisnik je odabrao datoteku i naziv te pritisnuo „Registriraj”.', 'v-idle'); }
    function render(msg, cls) {
      el(root, '[data-log]').innerHTML = log.map(function (l) { return '<div class="mono" style="font-size:15px;margin:3px 0;color:' + (l[1] || C.ink) + '">' + esc(l[0]) + '</div>'; }).join('') || '<span class="muted">još ništa</span>';
      el(root, '[data-states]').innerHTML = STATES.map(function (s, i) {
        var st = i < cur ? 'ok' : i === cur ? (end === 'bad' ? 'bad' : 'ok') : 'muted';
        return '<div class="kv"><span class="' + st + '">' + (i === cur ? '▶ ' : '') + s + '</span><span class="muted">' + (i <= cur ? (i === cur && end === 'bad' ? 'prekinuto' : 'prošlo') : '') + '</span></div>';
      }).join('');
      var o = el(root, '[data-out]'); o.className = 'verdict ' + cls; o.textContent = 'Sučelje: ' + msg;
    }
    function step() {
      if (end) return;
      k++;
      if (k === 1) { cur = 0; log.push(['→ eth_estimateGas(registriraj…)']);
        if (opt('dup')) { log.push(['← greška: VecRegistriran(H, 1)', C.red]); end = 'bad'; return render('„Ta je datoteka već registrirana kao rad 1.” Ništa nije poslano ni plaćeno.', 'v-bad'); }
        log.push(['← 0x27355 (oko 160 000 gasa)']); return render('Priprema: čvor je izvršio poziv na probu i procijenio gas.', 'v-warn'); }
      if (k === 2) { cur = 1; log.push(['novčanik: prikaz transakcije, čeka korisnika', '#9a6a1f']);
        return render('„Čeka se potpis u novčaniku…”', 'v-warn'); }
      if (k === 3) { if (opt('rej')) { log.push(['← korisnik odbio (EIP-1193, kod 4001)', C.red]); end = 'bad'; return render('„Potpis je odbijen u novčaniku; ništa nije poslano.”', 'v-bad'); }
        cur = 2; log.push(['novčanik potpisuje (chainId 31337, nonce 0)', '#9a6a1f']); log.push(['→ eth_sendRawTransaction(0x02f8f2…)']); log.push(['← hash 0x5bb0…45d1']);
        return render('„Poslano: 0x5bb0…45d1. Čeka se uključenje u blok…” Hash još nije uspjeh.', 'v-warn'); }
      if (k === 4) { log.push(['→ eth_getTransactionReceipt(0x5bb0…)']); log.push(['← null (još na čekanju)', C.muted]);
        return render('Transakcija čeka; sučelje ponavlja upit.', 'v-warn'); }
      if (k === 5) { cur = 3; log.push(['→ eth_getTransactionReceipt(0x5bb0…)']);
        if (opt('fr')) { log.push(['← blok 9, status 0 (C je bio prvi)', C.red]); end = 'bad';
          return render('„Transakcija je u bloku, ali je poništena (status 0); pročitajte registar ponovno.” Gas je plaćen, razlog nije u izvješću.', 'v-bad'); }
        log.push(['← blok 9, status 1, zapis Registriran(1, A, H)', C.green]);
        return render('„Uključeno u blok 9, status 1.” Tablica se osvježava iz događaja.', 'v-good'); }
      if (k === 6) { cur = 4; end = 'good'; log.push(['→ eth_getBlockByNumber("finalized")']); log.push(['← blok ≥ 9', C.green]);
        return render('Blok 9 je finaliziran (na Ethereumu nakon oko 13 minuta, predavanje 06). Lokalni lanac to ne simulira.', 'v-good'); }
    }
    root.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('[data-a]'); if (!a) return; if (a.getAttribute('data-a') === 'reset') reset(); else step(); });
    Array.prototype.forEach.call(root.querySelectorAll('[data-o]'), function (x) { x.addEventListener('change', reset); });
    reset();
  }

  /* ---------- 3. Events, reorganization and finality ---------- */
  function wEvents(root) {
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><button class="go" data-a="new">Novi blok s registracijom</button><button data-a="empty">Prazan blok</button>' +
      '<button class="atk" data-a="reorg">Reorganizacija zadnjeg bloka</button><button data-a="reset">Vrati</button><span style="flex:1"></span>' +
      '<label><input type="checkbox" data-h checked> sučelje obrađuje <span class="mono">removed: true</span></label></div>' +
      '<div class="card" style="margin-bottom:8px"><div class="cap">lanac (finalno: blokovi stariji od 2 bloka u ovom modelu)</div><div class="row" data-chain></div></div>' +
      '<div class="card"><div class="cap">tablica radova u sučelju</div><table class="t"><thead><tr><th>id</th><th>naziv</th><th>blok</th><th>stanje</th></tr></thead><tbody data-rows></tbody></table></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    var NAMES = ['Plakat izložbe', 'Katalog 2026.', 'Fotografija postava', 'Letak'];
    var chain, rows, n, msg, cls;
    function reset() { chain = [{ num: 1, ev: null }]; rows = []; n = 0; msg = 'Sučelje prati događaje Registriran (eth_getFilterChanges).'; cls = 'v-idle'; render(); }
    function fin(b) { return chain[chain.length - 1].num - b >= 2; }
    function add(withEv) {
      var b = { num: chain[chain.length - 1].num + 1, ev: null };
      if (withEv) { n++; b.ev = { id: n, naziv: NAMES[(n - 1) % NAMES.length] }; rows.push({ id: n, naziv: b.ev.naziv, blok: b.num, removed: false }); }
      chain.push(b);
      msg = withEv ? 'Novi zapis Registriran(' + n + ') u bloku ' + b.num + '; sučelje dodaje redak.' : 'Prazan blok ' + b.num + '.'; cls = 'v-good';
    }
    function reorg() {
      var last = chain[chain.length - 1];
      if (fin(last.num) || chain.length < 2) { msg = 'Nema bloka koji se može zamijeniti.'; cls = 'v-idle'; return; }
      chain.pop(); chain.push({ num: last.num, ev: null, alt: true });
      if (last.ev) {
        n--;
        var r = rows.filter(function (x) { return x.blok === last.num; })[0];
        if (el(root, '[data-h]').checked) { rows = rows.filter(function (x) { return x !== r; }); msg = 'Čvor šalje isti zapis s removed: true; sučelje uklanja redak ' + r.id + '. Transakcija se vraća među transakcije na čekanju.'; cls = 'v-warn'; }
        else { r.removed = true; msg = 'Blok ' + last.num + ' zamijenjen je drugim blokom bez zapisa, ali sučelje i dalje prikazuje rad ' + r.id + ' koji više nije na lancu.'; cls = 'v-bad'; }
      } else { msg = 'Blok ' + last.num + ' zamijenjen je drugim praznim blokom; tablica se ne mijenja.'; cls = 'v-idle'; }
    }
    function render() {
      el(root, '[data-chain]').innerHTML = chain.map(function (b) {
        var f = fin(b.num);
        return '<div class="card" style="padding:4px 10px;min-width:118px;border-color:' + (b.alt ? '#e3a5ad' : f ? '#9cc9ad' : '#d7e1e7') + '"><div class="cap" style="margin:0">blok ' + b.num + (b.alt ? '′' : '') + (f ? ' · finalno' : '') + '</div><div style="font-size:16px">' + (b.ev ? 'Registriran(' + b.ev.id + ')' : '<span class="muted">bez zapisa</span>') + '</div></div>';
      }).join('');
      el(root, '[data-rows]').innerHTML = rows.map(function (r) {
        var st = r.removed ? '<span class="bad">više nije na lancu</span>' : fin(r.blok) ? '<span class="ok">konačno</span>' : '<span style="color:#9a6a1f;font-weight:700">uključeno, nije konačno</span>';
        return '<tr><td>' + r.id + '</td><td>' + esc(r.naziv) + '</td><td>' + r.blok + '</td><td>' + st + '</td></tr>';
      }).join('') || '<tr><td colspan="4" class="muted">još nema radova</td></tr>';
      var o = el(root, '[data-out]'); o.className = 'verdict ' + cls; o.textContent = msg;
    }
    root.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('[data-a]'); if (!a) return; a = a.getAttribute('data-a');
      if (a === 'reset') return reset(); if (a === 'new') add(true); if (a === 'empty') add(false); if (a === 'reorg') reorg(); render();
    });
    reset();
  }

  var WIDGETS = { abi: wAbi, tx: wTx, events: wEvents };
  function init() {
    injectCss();
    if (!document.getElementById('w3-code-css')) { var st = document.createElement('style'); st.id = 'w3-code-css'; st.textContent = CODE_CSS; document.head.appendChild(st); }
    Array.prototype.forEach.call(document.querySelectorAll('.cl[data-w]'), function (e) {
      if (e.__w3Done) return; e.__w3Done = true;
      var f = WIDGETS[e.getAttribute('data-w')];
      if (f) f(e);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
