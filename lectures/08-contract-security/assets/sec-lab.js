/* Interactive simulations for lecture 08.
 * Embedded as <div class="cl" data-w="reentry|split|front"></div>.
 * Shared look copied from lecture 07 (sol-lab.js). Teaching models of the contracts in ../code/contracts:
 * FondRanjiv/FondIspravljen with Napadac (reentrancy), integer division order, and front-running of
 * Registar.registriraj with the commit-reveal defence (RegistarSObvezom). Outcomes match the Hardhat tests
 * in ../code/test (2026-12-10); gas is not modelled and the proposer orders by priority fee only.
 */
(function () {
  'use strict';
  if (window.__secLab) return;
  window.__secLab = true;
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
    if (document.getElementById('sc-css')) return;
    var st = document.createElement('style'); st.id = 'sc-css';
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

  /* ---------- 1. Reentrancy step by step ---------- */
  function wReentry(root) {
    var FV = ['function povuci() external {', '    uint256 iznos = saldo[msg.sender];', '    require(iznos > 0, "nema sredstava");',
              '    (bool uspjelo, ) = msg.sender.call{value: iznos}("");', '    require(uspjelo, "slanje nije uspjelo");', '    saldo[msg.sender] = 0;', '}'];
    var FI = ['function povuci() external {', '    uint256 iznos = saldo[msg.sender];', '    require(iznos > 0, "nema sredstava");',
              '    saldo[msg.sender] = 0;', '    (bool uspjelo, ) = msg.sender.call{value: iznos}("");', '    require(uspjelo, "slanje nije uspjelo");', '}'];
    var NR = ['receive() external payable {', '    ulazaka++;', '    if (address(fond).balance >= msg.value) {', '        fond.povuci();', '    }', '}'];
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><span>ugovor:</span><button data-m="v" class="on">FondRanjiv</button><button data-m="i">FondIspravljen</button><span style="flex:1"></span>' +
      '<button data-a="step">Korak</button><button data-a="ten">+10</button><button class="go" data-a="run">Do kraja</button><button data-a="reset">Vrati</button></div>' +
      '<div style="display:grid;grid-template-columns:1.25fr 1fr;gap:10px"><div class="card code" data-f></div><div class="card code" data-n></div></div>' +
      '<div style="display:grid;grid-template-columns:1fr 1fr 1fr 1.2fr;gap:10px;margin-top:8px">' +
      '<div class="card"><div class="cap">ETH u fondu</div><b data-fe style="font-size:24px"></b></div><div class="card"><div class="cap">saldo[Napadac]</div><b data-sn style="font-size:24px"></b></div>' +
      '<div class="card"><div class="cap">ETH napadača</div><b data-ne style="font-size:24px"></b></div><div class="card"><div class="cap">dubina poziva · ulazaka</div><b data-d style="font-size:24px"></b></div></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    var mode = 'v', steps, k;
    function build() {
      var st = { fe: 11, sn: 1, ne: 0, ul: 0 }, out = [];
      function snap(box, line, depth, note, bad) { out.push({ box: box, line: line, depth: depth, note: note, bad: bad, st: JSON.parse(JSON.stringify(st)) }); }
      out.push({ box: '', line: -1, depth: 0, note: 'Napadač je uplatio 1 ETH (A i B ranije po 5 ETH) i poziva povuci().', st: JSON.parse(JSON.stringify(st)) });
      function povuci(d) {
        snap('f', 0, d, 'Fond: ulaz u povuci() (dubina ' + d + ').');
        var iz = st.sn; snap('f', 1, d, 'iznos = saldo[Napadac] = ' + iz + ' ETH.');
        if (!(iz > 0)) { snap('f', 2, d, 'require(iznos > 0) ne prolazi: revert „nema sredstava”.', true); return false; }
        snap('f', 2, d, 'require(iznos > 0) prolazi.');
        if (mode === 'i') { st.sn = 0; snap('f', 3, d, 'Učinak prije interakcije: saldo[Napadac] = 0.'); }
        st.fe -= iz; st.ne += iz;
        snap('f', mode === 'v' ? 3 : 4, d, 'call šalje ' + iz + ' ETH napadaču i predaje mu kontrolu.');
        var ok = receive(d);
        if (!ok) { st.fe += iz; st.ne -= iz; snap('f', mode === 'v' ? 4 : 5, d, 'uspjelo = false: require(uspjelo) ne prolazi, revert „slanje nije uspjelo”.', true); return false; }
        snap('f', mode === 'v' ? 4 : 5, d, 'uspjelo = true.');
        if (mode === 'v') { st.sn = 0; snap('f', 5, d, 'Tek sada saldo[Napadac] = 0 (dubina ' + d + ').'); }
        return true;
      }
      function receive(d) {
        st.ul++; snap('n', 1, d, 'Napadač: receive(), ulazak ' + st.ul + '.');
        if (st.fe >= 1) { snap('n', 2, d, 'U fondu je još ' + st.fe + ' ETH: ponovno zove povuci().'); snap('n', 3, d, 'fond.povuci() — novi ulazak dok prvi poziv još traje.');
          if (!povuci(d + 1)) { snap('n', 3, d, 'Unutarnji poziv je poništen; poništava se i receive().', true); return false; } }
        else snap('n', 2, d, 'Fond je prazan: receive() završava.');
        return true;
      }
      var ok = povuci(1);
      if (!ok) { var s0 = { fe: 10, sn: 0, ne: 0, ul: 0 }; out.push({ box: '', line: -1, depth: 0, note: 'Cijela transakcija napadni() je poništena: fond ima 10 ETH, napadač nema ništa, plaća samo gas.', st: s0, end: 'good' }); }
      else out.push({ box: '', line: -1, depth: 0, note: 'Transakcija uspijeva: napadač je u ' + st.ul + ' ulazaka odnio ' + st.ne + ' ETH, a uplatio je 1 ETH. Fond je prazan.', st: JSON.parse(JSON.stringify(st)), end: 'bad' });
      return out;
    }
    function reset() { steps = build(); k = 0; render(); }
    function render() {
      var s = steps[k];
      el(root, '[data-f]').innerHTML = codeBox(mode === 'v' ? FV : FI, s.box === 'f' ? s.line : -1, null, s.bad && s.box === 'f');
      el(root, '[data-n]').innerHTML = codeBox(NR, s.box === 'n' ? s.line : -1, null, s.bad && s.box === 'n');
      el(root, '[data-fe]').textContent = s.st.fe + ' ETH'; el(root, '[data-sn]').textContent = s.st.sn + ' ETH'; el(root, '[data-ne]').textContent = s.st.ne + ' ETH';
      el(root, '[data-d]').textContent = s.depth + ' · ' + s.st.ul;
      var o = el(root, '[data-out]'); o.textContent = '(' + k + '/' + (steps.length - 1) + ') ' + s.note;
      o.className = 'verdict ' + (s.end === 'bad' ? 'v-bad' : s.end === 'good' ? 'v-good' : s.bad ? 'v-bad' : k ? 'v-warn' : 'v-idle');
    }
    root.addEventListener('click', function (e) {
      var m = e.target.closest && e.target.closest('[data-m]'), a = e.target.closest && e.target.closest('[data-a]');
      if (m) { mode = m.getAttribute('data-m'); Array.prototype.forEach.call(root.querySelectorAll('[data-m]'), function (x) { x.className = x === m ? 'on' : ''; }); reset(); return; }
      if (!a) return; a = a.getAttribute('data-a');
      if (a === 'reset') { reset(); return; }
      k = Math.min(steps.length - 1, a === 'run' ? steps.length - 1 : k + (a === 'ten' ? 10 : 1)); render();
    });
    reset();
  }

  /* ---------- 2. Integer division and order of operations ---------- */
  function wSplit(root) {
    root.innerHTML = '<div class="row" style="margin-bottom:10px"><label>iznos (wei) <input type="number" data-x value="5000" min="0" style="width:120px"></label>' +
      '<label>udio (bazni bodovi, 10000 = 100 %) <input type="number" data-u value="3000" min="0" max="10000" style="width:90px"></label>' +
      '<label>primatelja <input type="number" data-n value="3" min="1" max="20" style="width:60px"></label></div>' +
      '<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px">' +
      '<div class="card"><div class="cap">dijeli pa množi</div><div class="mono" style="font-size:17px">iznos / 10000 * udio</div><b data-a1 style="font-size:28px"></b></div>' +
      '<div class="card"><div class="cap">množi pa dijeli</div><div class="mono" style="font-size:17px">iznos * udio / 10000</div><b data-a2 style="font-size:28px"></b></div>' +
      '<div class="card"><div class="cap">jednaka podjela</div><div class="mono" style="font-size:17px">iznos / primatelja</div><b data-a3 style="font-size:28px"></b><div data-r class="muted" style="font-size:17px"></div></div></div>' +
      '<div class="verdict v-idle" style="margin-top:10px" data-out></div>';
    function big(sel) { var v = String(el(root, sel).value || '0').replace(/\D/g, ''); return BigInt(v || '0'); }
    function render() {
      var x = big('[data-x]'), u = big('[data-u]'), n = big('[data-n]'); if (n < 1n) n = 1n;
      var a1 = x / 10000n * u, a2 = x * u / 10000n, each = x / n, rest = x - each * n;
      el(root, '[data-a1]').textContent = a1 + ' wei'; el(root, '[data-a2]').textContent = a2 + ' wei';
      el(root, '[data-a3]').textContent = each + ' wei'; el(root, '[data-r]').textContent = 'ostaje u ugovoru: ' + rest + ' wei';
      var o = el(root, '[data-out]');
      if (a1 !== a2) { o.className = 'verdict v-bad'; o.textContent = 'Redoslijed mijenja rezultat za ' + (a2 - a1) + ' wei: cjelobrojno dijeljenje odbacuje ostatak, pa se prvo množi, a zatim dijeli.'; }
      else if (rest) { o.className = 'verdict v-warn'; o.textContent = 'Udio je točan, ali jednaka podjela ostavlja ' + rest + ' wei koje nitko ne dobiva: ugovor mora odlučiti što s ostatkom.'; }
      else { o.className = 'verdict v-good'; o.textContent = 'Ovdje nema gubitka; probajte iznos 5000 i udio 3000 ili 100 wei na 3 primatelja.'; }
    }
    ['[data-x]', '[data-u]', '[data-n]'].forEach(function (k) { el(root, k).addEventListener('input', render); });
    render();
  }

  /* ---------- 3. Front-running and commit-reveal ---------- */
  function wFront(root) {
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><label>naknada A <input type="number" data-fa value="1" min="0" style="width:60px"> gwei</label>' +
      '<label><input type="checkbox" data-c checked> C preduhitruje s <input type="number" data-fc value="3" min="0" style="width:60px"> gwei</label>' +
      '<label><input type="checkbox" data-p> zaštita: commit-reveal</label><span style="flex:1"></span><button class="go" data-a="go">Predlagatelj slaže blokove</button></div>' +
      '<div data-blocks style="display:grid;grid-template-columns:1fr 1fr;gap:12px"></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    function li(t, cls) { return '<div class="kv" style="margin:4px 0"><span>' + t + '</span><b class="' + (cls || '') + '">' + (cls === 'ok' ? 'status 1' : cls === 'bad' ? 'status 0' : '') + '</b></div>'; }
    function run() {
      var fa = +el(root, '[data-fa]').value || 0, fc = +el(root, '[data-fc]').value || 0, c = el(root, '[data-c]').checked, p = el(root, '[data-p]').checked, B = el(root, '[data-blocks]'), o = el(root, '[data-out]');
      if (!p) {
        var txs = [{ who: 'A', fee: fa, ord: 0 }]; if (c) txs.push({ who: 'C', fee: fc, ord: 1 });
        txs.sort(function (x, y) { return (y.fee - x.fee) || (x.ord - y.ord); });
        var owner = null, rows = txs.map(function (t, i) { var ok = !owner; if (ok) owner = t.who; return li((i + 1) + '. <span class="acc">' + t.who + '</span> registriraj(H) · ' + t.fee + ' gwei' + (ok ? '' : ' → VecRegistriran'), ok ? 'ok' : 'bad'); }).join('');
        B.innerHTML = '<div class="card"><div class="cap">na čekanju (svi vide H)</div>' + li('<span class="acc">A</span> registriraj(H, „Plakat”) · ' + fa + ' gwei') + (c ? li('<span class="acc">C</span> kopija: registriraj(H, „Plakat”) · ' + fc + ' gwei') : '') + '</div>' +
          '<div class="card"><div class="cap">blok 9 (redoslijed po naknadi)</div>' + rows + '</div>';
        o.className = 'verdict ' + (owner === 'A' ? 'v-good' : 'v-bad');
        o.textContent = owner === 'A' ? 'A je zapisan prvi.' + (c ? ' C je platio manje, pa je iza A i njegova se transakcija poništava (ali plaća gas).' : '') : 'C je zapisan kao prvi vlasnik: vidio je H u transakciji A i ponudio veću naknadu za prioritet. Transakcija A se poništava.';
      } else {
        B.innerHTML = '<div class="card"><div class="cap">blok 9: obveza</div>' + li('<span class="acc">A</span> obvezi(O) · O = keccak256(A, H, tajna)', 'ok') + (c ? li('<span class="acc">C</span> vidi samo O; ne zna H', '') : '') + '</div>' +
          '<div class="card"><div class="cap">blok 10: otkrivanje</div>' + (c && fc > fa ? li('1. <span class="acc">C</span> otkrij(H, tajna) · ' + fc + ' gwei → NemaObveze', 'bad') : '') +
          li((c && fc > fa ? '2. ' : '1. ') + '<span class="acc">A</span> otkrij(H, tajna) · ' + fa + ' gwei', 'ok') + (c && !(fc > fa) ? li('2. <span class="acc">C</span> otkrij(H, tajna) · ' + fc + ' gwei → NemaObveze', 'bad') : '') +
          (c ? li('<span class="acc">C</span> obvezi(O<sub>C</sub>) sada: može otkriti tek u bloku 11 → VecRegistriran', '') : '') + '</div>';
        o.className = 'verdict v-good';
        o.textContent = 'A je zapisan prvi' + (c && fc > fa ? ' iako C nudi više' : '') + ': obveza veže adresu A i ne može se prepisati. Uvjet: otkrivanje A ulazi u blok prije nego što C otkrije vlastitu obvezu.';
      }
    }
    root.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('[data-a]')) run(); });
    ['[data-fa]', '[data-fc]', '[data-c]', '[data-p]'].forEach(function (k) { el(root, k).addEventListener('input', run); });
    run();
  }

  var WIDGETS = { reentry: wReentry, split: wSplit, front: wFront };
  function init() {
    injectCss();
    if (!document.getElementById('sc-code-css')) { var st = document.createElement('style'); st.id = 'sc-code-css'; st.textContent = CODE_CSS; document.head.appendChild(st); }
    Array.prototype.forEach.call(document.querySelectorAll('.cl[data-w]'), function (e) {
      if (e.__scDone) return; e.__scDone = true;
      var f = WIDGETS[e.getAttribute('data-w')];
      if (f) f(e);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
