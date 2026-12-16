/* Interactive simulations for lecture 07.
 * Embedded as <div class="cl" data-w="trace|location|console"></div>.
 * Shared look copied from lecture 06 (pos-lab.js). Teaching models of the contracts in ../code/:
 * Budzet.isplati line by line, memory copy versus storage reference (LokacijePodataka.sol),
 * and a Remix-like console for Registar.sol. Behaviour checked against the compiled contracts
 * (solc 0.8.39 and 0.9.0, local ganache chain, 2026-12-09); gas is not modelled.
 */
(function () {
  'use strict';
  if (window.__solLab) return;
  window.__solLab = true;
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
    if (document.getElementById('sl-css')) return;
    var st = document.createElement('style'); st.id = 'sl-css';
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

  /* ---------- 1. Budzet.isplati line by line ---------- */
  function wTrace(root) {
    var L = ['function isplati(address primatelj, uint256 iznos) external {',
             '    require(iznos <= saldo, "nedovoljno sredstava");',
             '    saldo -= iznos;',
             '    primljeno[primatelj] += iznos;',
             '    emit Isplata(primatelj, iznos);',
             '}'];
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><label>pozivatelj <select data-f><option>A</option><option>B</option></select></label>' +
      '<label>primatelj <select data-p><option>X</option><option>Y</option></select></label>' +
      '<label>iznos <input type="number" data-i value="80" min="0"></label><span style="flex:1"></span>' +
      '<button data-a="step">Korak</button><button class="go" data-a="run">Izvrši do kraja</button><button data-a="reset">Vrati</button></div>' +
      '<div style="display:grid;grid-template-columns:1.55fr 1fr;gap:12px"><div class="card code" data-code></div>' +
      '<div class="card"><div class="cap">Pohrana ugovora Budzet</div><div class="kv"><span>saldo</span><b data-s></b></div>' +
      '<div class="kv"><span>primljeno[X]</span><b data-x></b></div><div class="kv"><span>primljeno[Y]</span><b data-y></b></div>' +
      '<div class="cap" style="margin-top:8px">Događaji</div><div data-ev class="muted" style="font-size:17px"></div></div></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    var st, pend, pc_, done, status, logs, calls = 0;
    function reset() { st = { saldo: 100, X: 0, Y: 0 }; logs = []; start(); calls = 0; }
    function start() { pend = JSON.parse(JSON.stringify(st)); pc_ = -1; done = {}; status = 'idle'; render(); }
    function step() {
      if (status === 'ok' || status === 'rev') start();
      var amt = Math.max(0, Math.floor(+el(root, '[data-i]').value || 0)), p = el(root, '[data-p]').value;
      pc_++; done[pc_ - 1] = true; status = 'run';
      if (pc_ === 1 && !(amt <= pend.saldo)) { status = 'rev'; }
      if (pc_ === 2) pend.saldo -= amt;
      if (pc_ === 3) pend[p] += amt;
      if (pc_ === 4) pend.ev = 'Isplata(' + p + ', ' + amt + ')';
      if (pc_ === 5) { status = 'ok'; st = { saldo: pend.saldo, X: pend.X, Y: pend.Y }; logs.push(pend.ev); calls++; }
      render();
    }
    function render() {
      var amt = Math.floor(+el(root, '[data-i]').value || 0), p = el(root, '[data-p]').value;
      el(root, '[data-code]').innerHTML = codeBox(L, pc_, done, status === 'rev');
      var show = status === 'rev' ? st : pend;
      function cell(k) { var ch = status === 'run' && pend[k] !== st[k]; return '<span' + (ch ? ' class="chg"' : '') + '>' + show[k] + (ch ? ' (bilo ' + st[k] + ')' : '') + '</span>'; }
      el(root, '[data-s]').innerHTML = cell('saldo'); el(root, '[data-x]').innerHTML = cell('X'); el(root, '[data-y]').innerHTML = cell('Y');
      el(root, '[data-ev]').innerHTML = (logs.length ? logs.join('<br>') : '—') + (status === 'run' && pend.ev ? '<br><span class="chg">' + pend.ev + ' (na čekanju)</span>' : '');
      var o = el(root, '[data-out]'), f = el(root, '[data-f]').value;
      if (status === 'idle') { o.className = 'verdict v-idle'; o.textContent = 'Transakcija: ' + f + ' poziva isplati(' + p + ', ' + amt + '). msg.sender = ' + f + '. Pritisnite „Korak”.'; }
      else if (status === 'rev') { o.className = 'verdict v-bad'; o.textContent = 'require ne prolazi (' + amt + ' > ' + st.saldo + '): revert „nedovoljno sredstava”. Sve promjene ovog poziva se poništavaju; status 0, gas se plaća.'; }
      else if (status === 'ok') { o.className = 'verdict v-good'; o.textContent = 'Kraj funkcije: promjene pohrane i događaj postaju dio novog stanja (status 1).'; }
      else { o.className = 'verdict v-warn'; o.textContent = pc_ === 0 ? 'Ulaz u funkciju: argumenti dolaze iz podataka poziva.' : pc_ === 1 ? 'Provjera prolazi: ' + amt + ' ≤ ' + st.saldo + '.' : 'Promjene su privremene dok funkcija ne završi bez greške.'; }
    }
    root.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('[data-a]'); if (!a) return; a = a.getAttribute('data-a');
      if (a === 'reset') { reset(); return; }
      if (a === 'step') { step(); return; }
      if (status === 'ok' || status === 'rev') start();
      do { step(); } while (status === 'run');
    });
    ['[data-i]', '[data-p]', '[data-f]'].forEach(function (k) { el(root, k).addEventListener('input', start); });
    reset();
  }

  /* ---------- 2. memory copy versus storage reference ---------- */
  function wLocation(root) {
    var F = {
      memory: ['function preimenujKopiju(uint256 id, string calldata naziv) external samoVlasnik(id) {',
               '    Rad memory kopija = radovi[id];', '    kopija.naziv = naziv;', '}'],
      storage: ['function preimenuj(uint256 id, string calldata naziv) external samoVlasnik(id) {',
                '    Rad storage rad = radovi[id];', '    rad.naziv = naziv;', '}']
    };
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><span>lokalna varijabla:</span><button data-m="memory" class="on">Rad memory kopija</button><button data-m="storage">Rad storage rad</button>' +
      '<label style="margin-left:10px">naziv <input data-n value="Novo ime" style="font:inherit;font-size:18px;width:150px;padding:3px 8px;border:1.5px solid #b8cad6;border-radius:8px"></label><span style="flex:1"></span>' +
      '<button data-a="step">Korak</button><button data-a="reset">Vrati</button></div>' +
      '<div class="card code" data-code></div>' +
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:10px"><div class="card"><div class="cap">Pohrana: radovi[1]</div><div class="kv"><span>vlasnik</span><b>A</b></div><div class="kv"><span>naziv</span><b data-s></b></div></div>' +
      '<div class="card"><div class="cap" data-lc>Lokalna varijabla (u memoriji)</div><div data-l class="muted" style="font-size:18px">još ne postoji</div></div></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    var mode = 'memory', pc_, stored, local;
    function reset() { stored = 'Plakat izložbe'; pc_ = -1; local = null; render(); }
    function step() {
      if (pc_ >= 3) { pc_ = -1; local = null; }
      pc_++;
      var n = el(root, '[data-n]').value;
      if (pc_ === 1) local = mode === 'memory' ? { naziv: stored } : { ref: true };
      if (pc_ === 2) { if (mode === 'memory') local.naziv = n; else stored = n; }
      if (pc_ === 3) local = null;
      render();
    }
    function render() {
      var d = {}; for (var i = 0; i < pc_; i++) d[i] = true;
      el(root, '[data-code]').innerHTML = codeBox(F[mode], pc_, d);
      el(root, '[data-s]').innerHTML = '<span' + (mode === 'storage' && pc_ === 2 ? ' class="chg"' : '') + '>„' + esc(stored) + '”</span>';
      el(root, '[data-lc]').textContent = mode === 'memory' ? 'kopija (memory: kopija za ovaj poziv)' : 'rad (storage: referenca na pohranu)';
      el(root, '[data-l]').innerHTML = !local ? (pc_ >= 3 ? 'poziv je završio: lokalna varijabla više ne postoji' : 'još ne postoji') :
        local.ref ? '<b>→ radovi[1] u pohrani</b> (svaka promjena ide izravno u pohranu)' : 'naziv: <b' + (pc_ === 2 ? ' class="chg"' : '') + '>„' + esc(local.naziv) + '”</b>';
      var o = el(root, '[data-out]');
      if (pc_ < 3) { o.className = 'verdict v-idle'; o.textContent = 'Vlasnik A poziva ' + (mode === 'memory' ? 'preimenujKopiju' : 'preimenuj') + '(1, „' + el(root, '[data-n]').value + '”). Pritisnite „Korak”.'; }
      else if (mode === 'memory') { o.className = 'verdict v-bad'; o.textContent = 'Pohrana je i dalje „' + stored + '”: promijenjena je samo kopija, koja je nestala s krajem poziva. Kompajler upozorava da funkcija može biti view.'; }
      else { o.className = 'verdict v-good'; o.textContent = 'Pohrana je sada „' + stored + '”: lokalna varijabla storage pokazuje na isti zapis.'; }
    }
    root.addEventListener('click', function (e) {
      var m = e.target.closest && e.target.closest('[data-m]'), a = e.target.closest && e.target.closest('[data-a]');
      if (m) { mode = m.getAttribute('data-m'); Array.prototype.forEach.call(root.querySelectorAll('[data-m]'), function (x) { x.className = x === m ? 'on' : ''; }); reset(); return; }
      if (a) { if (a.getAttribute('data-a') === 'reset') reset(); else step(); }
    });
    reset();
  }

  /* ---------- 3. Registar console (Remix-like) ---------- */
  function wConsole(root) {
    // keccak256 of the file names (computed offline with ethers v6); a stand-in for a digest of the file content
    var FILES = { 'plakat.png': '0xde4d37a1932c26d847b4338716af1a78bc4adb968b6f4cb6064baac75147bf40',
                  'katalog.pdf': '0xb94c45c9f455c83441cc4009a056795606858f20f4036ec3cced20ecfabd2775',
                  'fotografija.jpg': '0x6d96111520d47c17afb4a31fbea114d8ab57eeb3da69cf8a19df2e1237e7921d' };
    function sh(h) { return h.slice(0, 6) + '…' + h.slice(-4); }
    var opts = function (xs) { return xs.map(function (x) { return '<option>' + x + '</option>'; }).join(''); };
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><label>račun (msg.sender) <select data-acc>' + opts(['A', 'B', 'C']) + '</select></label>' +
      '<span class="muted" style="font-size:16px">narančasto: transakcija · plavo: čitanje bez transakcije</span><span style="flex:1"></span><button data-a="reset">Vrati</button></div>' +
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px"><div class="card" style="display:grid;gap:7px">' +
      '<div class="row"><button class="tx" data-a="reg">registriraj</button><select data-file>' + opts(Object.keys(FILES)) + '</select><input data-naziv value="Plakat izložbe" style="font:inherit;font-size:17px;width:150px;padding:3px 7px;border:1.5px solid #b8cad6;border-radius:8px"></div>' +
      '<div class="row"><button class="tx" data-a="pren">prenesi</button><label>id <input type="number" data-pid value="1" min="0"></label><label>na <select data-to>' + opts(['A', 'B', 'C']) + '</select></label></div>' +
      '<div class="row"><button class="view" data-a="vl">vlasnikRada</button><label>id <input type="number" data-vid value="1" min="0"></label>' +
      '<button class="view" data-a="br">brojRadova</button></div></div>' +
      '<div class="card"><div class="cap">Stanje ugovora (pohrana)</div><table class="t"><thead><tr><th>id</th><th>vlasnik</th><th>naziv</th><th>sazetak</th></tr></thead><tbody data-tb></tbody></table>' +
      '<div class="kv" style="margin-top:4px"><span>blok · nonce A/B/C</span><b data-bn></b></div></div></div>' +
      '<div class="term" style="margin-top:10px" data-term></div>';
    var radovi, byHash, n, blk, nonce, lines;
    function reset() { radovi = {}; byHash = {}; n = 0; blk = 8; nonce = { A: 0, B: 0, C: 0 }; lines = ['<span class="muted">Remix VM: ugovor Registar postavljen; pozovite funkciju.</span>']; render(); }
    function out(cls, t) { lines.push('<span class="' + cls + '">' + t + '</span>'); }
    function tx(f, args, body) {
      var who = el(root, '[data-acc]').value; nonce[who]++; blk++;
      var r = body(who);
      if (r.err) out('bad', '✗ blok ' + blk + ' · ' + who + ' → ' + f + '(' + args + ') · status 0 · revert ' + r.err + ' · gas plaćen');
      else out('ok', '✓ blok ' + blk + ' · ' + who + ' → ' + f + '(' + args + ') · status 1 · događaj ' + r.ev);
    }
    function render() {
      var ids = Object.keys(radovi);
      el(root, '[data-tb]').innerHTML = ids.length ? ids.map(function (i) { var r = radovi[i]; return '<tr><td>' + i + '</td><td><span class="acc">' + r.v + '</span></td><td>' + esc(r.naziv) + '</td><td class="mono" style="font-size:14px">' + sh(r.h) + '</td></tr>'; }).join('') :
        '<tr><td colspan="4" class="muted">prazno: svi zapisi imaju zadane vrijednosti</td></tr>';
      el(root, '[data-bn]').textContent = blk + ' · ' + nonce.A + '/' + nonce.B + '/' + nonce.C;
      var t = el(root, '[data-term]'); t.innerHTML = lines.slice(-30).join('<br>'); t.scrollTop = t.scrollHeight;
    }
    root.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('[data-a]'); if (!a) return; a = a.getAttribute('data-a');
      var who = el(root, '[data-acc]').value;
      if (a === 'reset') { reset(); return; }
      if (a === 'reg') {
        var f = el(root, '[data-file]').value, h = FILES[f], nz = el(root, '[data-naziv]').value;
        tx('registriraj', sh(h) + ', „' + esc(nz) + '”', function (w) {
          if (byHash[h]) return { err: 'VecRegistriran(' + sh(h) + ', ' + byHash[h] + ')' };
          n++; radovi[n] = { v: w, h: h, naziv: nz }; byHash[h] = n;
          return { ev: 'Registriran(id=' + n + ', vlasnik=' + w + ', sazetak=' + sh(h) + ')' };
        });
      }
      if (a === 'pren') {
        var id = Math.floor(+el(root, '[data-pid]').value), to = el(root, '[data-to]').value;
        tx('prenesi', id + ', ' + to, function (w) {
          var cur = radovi[id] ? radovi[id].v : '0x0…0';
          if (cur !== w) return { err: 'NisiVlasnik(' + id + ', ' + w + ')' + (radovi[id] ? '' : ' — zapis ne postoji, vlasnik je adresa 0') };
          radovi[id].v = to; return { ev: 'Prenesen(id=' + id + ', od=' + w + ', na=' + to + ')' };
        });
      }
      if (a === 'vl') {
        var vid = Math.floor(+el(root, '[data-vid]').value);
        if (vid >= 1 && vid <= n) out('call', 'call vlasnikRada(' + vid + ') → ' + radovi[vid].v + ' · bez transakcije, blok i nonce isti');
        else out('call', 'call vlasnikRada(' + vid + ') → revert NepostojeciRad(' + vid + ') · bez transakcije');
      }
      if (a === 'br') out('call', 'call brojRadova() → ' + n + ' · bez transakcije');
      render();
    });
    reset();
  }

  var WIDGETS = { trace: wTrace, location: wLocation, console: wConsole };
  function init() {
    injectCss();
    if (!document.getElementById('sl-code-css')) { var st = document.createElement('style'); st.id = 'sl-code-css'; st.textContent = CODE_CSS; document.head.appendChild(st); }
    Array.prototype.forEach.call(document.querySelectorAll('.cl[data-w]'), function (e) {
      if (e.__slDone) return; e.__slDone = true;
      var f = WIDGETS[e.getAttribute('data-w')];
      if (f) f(e);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
