/* Interactive simulations for lecture 04 (lecturer request, 2026-11-27).
 * Embedded as <div class="cl" data-w="utxo|mine|race|attack"></div>.
 * SHA-256 and the shared look are copied from lecture 03 (crypto-lab.js); block headers here use double SHA-256,
 * as Bitcoin does (Bitcoin Core, src/hash.h). The attack widget implements Nakamoto (2008), §11.
 */
(function () {
  'use strict';
  if (window.__bitcoinLab) return;
  window.__bitcoinLab = true;

  /* ---------- SHA-256 ---------- */
  var K = [], H0 = [];
  (function () {
    var primes = [], n = 2;
    while (primes.length < 64) {
      var ok = true;
      for (var i = 0; i < primes.length && primes[i] * primes[i] <= n; i++) if (n % primes[i] === 0) { ok = false; break; }
      if (ok) primes.push(n);
      n++;
    }
    var frac = function (x) { return ((x - Math.floor(x)) * 4294967296) | 0; };
    for (var j = 0; j < 64; j++) { K[j] = frac(Math.cbrt(primes[j])); if (j < 8) H0[j] = frac(Math.sqrt(primes[j])); }
  })();
  var W = new Int32Array(64);
  function sha256(msg) {
    var l = msg.length, bitLen = l * 8, total = ((l + 9 + 63) >> 6) << 6;
    var m = new Uint8Array(total);
    m.set(msg); m[l] = 0x80;
    var hi = Math.floor(bitLen / 4294967296);
    m[total - 8] = hi >>> 24; m[total - 7] = hi >>> 16; m[total - 6] = hi >>> 8; m[total - 5] = hi;
    m[total - 4] = bitLen >>> 24; m[total - 3] = bitLen >>> 16; m[total - 2] = bitLen >>> 8; m[total - 1] = bitLen;
    var h = H0.slice();
    for (var off = 0; off < total; off += 64) {
      for (var t = 0; t < 16; t++) W[t] = (m[off + 4 * t] << 24) | (m[off + 4 * t + 1] << 16) | (m[off + 4 * t + 2] << 8) | m[off + 4 * t + 3];
      for (t = 16; t < 64; t++) {
        var a15 = W[t - 15], a2 = W[t - 2];
        var s0 = ((a15 >>> 7) | (a15 << 25)) ^ ((a15 >>> 18) | (a15 << 14)) ^ (a15 >>> 3);
        var s1 = ((a2 >>> 17) | (a2 << 15)) ^ ((a2 >>> 19) | (a2 << 13)) ^ (a2 >>> 10);
        W[t] = (W[t - 16] + s0 + W[t - 7] + s1) | 0;
      }
      var a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], k = h[7];
      for (t = 0; t < 64; t++) {
        var S1 = ((e >>> 6) | (e << 26)) ^ ((e >>> 11) | (e << 21)) ^ ((e >>> 25) | (e << 7));
        var t1 = (k + S1 + ((e & f) ^ (~e & g)) + K[t] + W[t]) | 0;
        var S0 = ((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10));
        var t2 = (S0 + ((a & b) ^ (a & c) ^ (b & c))) | 0;
        k = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
      }
      h[0] = (h[0] + a) | 0; h[1] = (h[1] + b) | 0; h[2] = (h[2] + c) | 0; h[3] = (h[3] + d) | 0;
      h[4] = (h[4] + e) | 0; h[5] = (h[5] + f) | 0; h[6] = (h[6] + g) | 0; h[7] = (h[7] + k) | 0;
    }
    var out = new Uint8Array(32);
    for (var q = 0; q < 8; q++) { out[4 * q] = h[q] >>> 24; out[4 * q + 1] = h[q] >>> 16; out[4 * q + 2] = h[q] >>> 8; out[4 * q + 3] = h[q]; }
    return out;
  }
  var enc = new TextEncoder();
  function hexOf(b) { var s = ''; for (var i = 0; i < b.length; i++) s += (b[i] < 16 ? '0' : '') + b[i].toString(16); return s; }
  function H(str) { return hexOf(sha256(enc.encode(str))); }
  function colourOf(hex) { return 'hsl(' + (parseInt(hex.slice(0, 4), 16) % 360) + ',58%,46%)'; }
  function short(hex) { return hex.slice(0, 6) + '…' + hex.slice(-4); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function dig(hex, cls) { return '<span class="cl-dig ' + (cls || '') + '"><i style="background:' + colourOf(hex) + '"></i>' + short(hex) + '</span>'; }
  function fmt(n) { return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' '); }
  function sub(s) { return s.replace(/\b([a-zσS]+)_?(\d+|[A-D])\b/g, function (m, a, b) { return a === 'krug' ? m : a + '<sub>' + b + '</sub>'; }); }

  /* ---------- shared look ---------- */
  var C = { ink: '#20384d', muted: '#5d7282', blue: '#1585b4', amber: '#c27612', green: '#2f7a4f', red: '#b23a48',
            line: '#d5e1e8', paper: '#f7fafc', violet: '#6d5fa6' };
  var CSS = '' +
    '.cl{font-family:"Source Sans 3","Source Sans Pro",Arial,sans-serif;color:' + C.ink + ';text-align:left;font-size:21px;line-height:1.3;margin-top:-4px}' +
    '.cl *{box-sizing:border-box}' +
    '.cl button{font:inherit;font-size:19px;padding:6px 14px;border:1.5px solid #b8cad6;border-radius:9px;background:#fff;color:' + C.ink + ';cursor:pointer}' +
    '.cl button:hover{background:#eef6fa}' +
    '.cl button.go{background:' + C.blue + ';border-color:' + C.blue + ';color:#fff;font-weight:700}' +
    '.cl button.atk{border-color:#e3a5ad;color:' + C.red + ';font-weight:600}' +
    '.cl button.atk:hover{background:#fbeaec}' +
    '.cl input[type=text]{font:inherit;font-size:22px;padding:6px 12px;border:1.5px solid #b8cad6;border-radius:9px;width:100%;color:' + C.ink + ';background:#fff}' +
    '.cl input[type=text]:focus{outline:none;border-color:' + C.blue + ';box-shadow:0 0 0 3px #1585b422}' +
    '.cl label{display:inline-flex;gap:7px;align-items:center;font-size:19px}' +
    '.cl .row{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center}' +
    '.cl .muted{color:' + C.muted + '}' +
    '.cl .card{background:' + C.paper + ';border:1px solid ' + C.line + ';border-radius:14px;padding:12px 16px;box-shadow:0 2px 6px #24445c0d}' +
    '.cl .cap{font-size:15px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:' + C.muted + '}' +
    '.cl-dig{font-family:Menlo,Consolas,monospace;font-size:.86em;white-space:nowrap;display:inline-flex;align-items:center;gap:5px}' +
    '.cl-dig i{display:inline-block;width:.72em;height:.72em;border-radius:50%;flex:none}' +
    '.cl .ok{color:' + C.green + ';font-weight:700}.cl .bad{color:' + C.red + ';font-weight:700}' +
    '.cl .verdict{font-weight:700;padding:9px 16px;border-radius:10px;font-size:20px}' +
    '.cl .v-good{background:#e8f4ec;color:' + C.green + '}.cl .v-bad{background:#fbeaec;color:' + C.red + '}.cl .v-idle{background:#f1f5f8;color:' + C.muted + '}.cl .v-warn{background:#fdf1e1;color:#9a5c0c}' +
    '.cl .big{font-size:50px;font-weight:700;font-variant-numeric:tabular-nums;line-height:1.1}' +
    '.cl .mono{font-family:Menlo,Consolas,monospace}' +
    '.cl table.hist{border-collapse:collapse}.cl table.hist th{font-size:16px;color:' + C.muted + ';text-align:left;border-bottom:1.5px solid ' + C.line + ';padding:4px 10px}.cl table.hist td{padding:4px 10px;border-bottom:1px solid #edf2f5;font-variant-numeric:tabular-nums}' +
    /* utxo */
    '.cl-ux{display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px}' +
    '.cl .u{display:inline-flex;align-items:center;gap:6px;padding:3px 12px;border-radius:999px;border:1.5px solid #8cc7bc;background:#e4f4f1;color:#2f8577;font-weight:700;margin:3px 4px 3px 0}' +
    '.cl .u.spent{background:#f1f3f5;border-color:#c9d1d8;color:' + C.muted + ';text-decoration:line-through}' +
    '.cl .t{display:block;padding:6px 12px;border-radius:10px;border:1.5px solid #e2bf86;background:#fff6ea;margin:5px 0;font-size:18px}' +
    '.cl .t.rej{border-color:#e3a5ad;background:#fbeaec;color:' + C.red + '}' +
    '.cl .log{font-size:17px;color:' + C.muted + ';min-height:44px;margin-top:6px}' +
    /* mine */
    '.cl-mine{display:grid;grid-template-columns:1fr 330px;gap:16px}' +
    '.cl-mine .hdr div{display:flex;justify-content:space-between;font-size:19px;margin:3px 0}' +
    '.cl-mine .hx{font-family:Menlo,Consolas,monospace;font-size:21px;line-height:1.4;word-break:break-all;margin-top:8px}' +
    '.cl-mine .hx b{background:#e2f2e9;color:' + C.green + '}.cl-mine .hx.no b{background:#fbeaec;color:' + C.red + '}' +
    '.cl input[type=range]{width:180px}' +
    /* race */
    '.cl-race svg{width:100%;height:auto;background:#fff;border:1px solid ' + C.line + ';border-radius:12px}' +
    '.cl-race .stats{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:10px}' +
    '.cl-race .stats .card div:last-child{font-size:30px;font-weight:700}' +
    /* attack */
    '.cl-att{display:grid;grid-template-columns:340px 1fr;gap:16px}.cl-att label{display:flex;justify-content:space-between;width:100%}.cl-att input[type=range]{width:130px}' +
    '.cl-att svg{width:100%;height:auto;background:#fff;border:1px solid ' + C.line + ';border-radius:12px}' +
    '';

  function injectCss() {
    if (document.getElementById('bl-css')) return;
    var st = document.createElement('style'); st.id = 'bl-css'; st.textContent = CSS; document.head.appendChild(st);
  }
  function el(root, s) { return root.querySelector(s); }

  /* ---------- 1. UTXO set, two nodes, mempools and a block ---------- */
  function wUtxo(root) {
    var TX = {
      tx1: { id: 'tx1', input: 'u1', outs: [['u2', 80, 'X'], ['u3', 19, 'F']], fee: 1 },
      tx2: { id: 'tx2', input: 'u1', outs: [['u4', 60, 'Y'], ['u5', 39, 'F']], fee: 1 }
    };
    var st;
    function reset() {
      st = { utxo: [['u1', 100, 'F']], spent: [], nodes: { N1: { pool: [], log: 'čeka transakcije' }, N2: { pool: [], log: 'čeka transakcije' } }, block: null };
    }
    root.innerHTML = '<div class="cl-ux">' +
      '<div class="card"><div class="cap">UTXO skup (potvrđeno u blokovima)</div><div data-set style="margin-top:8px"></div><div class="log" data-bal></div></div>' +
      '<div class="card" data-n="N1"></div><div class="card" data-n="N2"></div></div>' +
      '<div class="row" style="margin-top:12px"><button class="go" data-a="s1">F potpiše tx1 (80 za X) → N1</button><button class="atk" data-a="s2">F potpiše tx2 (60 za Y) → N2</button>' +
      '<button data-a="gossip">Čvorovi razmijene transakcije</button><button class="go" data-a="mine1">N1 pronađe blok</button><button data-a="mine2">N2 pronađe blok</button><button data-a="reset">Vrati</button></div>' +
      '<div class="verdict v-idle" style="margin-top:12px" data-v></div>';
    function chip(u, spent) { return '<span class="u' + (spent ? ' spent' : '') + '">' + sub(u[0]) + ' · ' + u[1] + ' · ' + u[2] + '</span>'; }
    function inSet(id) { return st.utxo.some(function (u) { return u[0] === id; }); }
    function offer(n, t) {
      var node = st.nodes[n];
      if (node.pool.indexOf(t) >= 0) return;
      if (!inSet(t.input)) { node.log = sub(t.id) + ' odbijena: ' + sub(t.input) + ' nije u UTXO skupu'; return; }
      var clash = node.pool.filter(function (x) { return x.input === t.input; })[0];
      if (clash) { node.log = sub(t.id) + ' odbijena: ' + sub(clash.id) + ' već troši ' + sub(t.input); return; }
      node.pool.push(t); node.log = sub(t.id) + ' prihvaćena u mempool';
    }
    function mine(n) {
      var pool = st.nodes[n].pool;
      if (!pool.length) { st.nodes[n].log = 'mempool je prazan; blok bez transakcija'; return; }
      st.block = { by: n, txs: pool.slice() };
      pool.forEach(function (t) {
        st.utxo = st.utxo.filter(function (u) { if (u[0] === t.input) { st.spent.push(u); return false; } return true; });
        t.outs.forEach(function (o) { st.utxo.push(o); });
      });
      ['N1', 'N2'].forEach(function (m) {
        var before = st.nodes[m].pool.length;
        st.nodes[m].pool = st.nodes[m].pool.filter(function (t) { return st.block.txs.indexOf(t) < 0 && inSet(t.input); });
        var dropped = before - st.nodes[m].pool.length - (m === n ? st.block.txs.length : st.block.txs.filter(function (t) { return true; }).length);
        st.nodes[m].log = m === n ? 'izrudario je blok s transakcijom ' + st.block.txs.map(function (t) { return sub(t.id); }).join(', ') : 'primio je blok; transakcije u sukobu izbačene su iz mempoola';
      });
    }
    function render() {
      el(root, '[data-set]').innerHTML = st.utxo.map(function (u) { return chip(u); }).join('') + st.spent.map(function (u) { return chip(u, true); }).join('');
      var bal = {}; st.utxo.forEach(function (u) { bal[u[2]] = (bal[u[2]] || 0) + u[1]; });
      el(root, '[data-bal]').innerHTML = 'salda (izračunata iz izlaza): ' + Object.keys(bal).sort().map(function (k) { return k + ' ' + bal[k]; }).join(' · ');
      ['N1', 'N2'].forEach(function (n) {
        var node = st.nodes[n];
        el(root, '[data-n=' + n + ']').innerHTML = '<div class="cap">Čvor ' + n + ': mempool</div>' +
          (node.pool.length ? node.pool.map(function (t) { return '<span class="t">' + sub(t.id) + ': troši ' + sub(t.input) + ' → ' + t.outs.map(function (o) { return o[1] + ' ' + o[2]; }).join(', ') + ' · naknada ' + t.fee + '</span>'; }).join('') : '<div class="muted" style="margin:8px 0">prazno</div>') +
          '<div class="log">' + node.log + '</div>';
      });
      var v = el(root, '[data-v]'), p1 = st.nodes.N1.pool, p2 = st.nodes.N2.pool;
      if (st.block) { v.className = 'verdict v-good'; v.innerHTML = 'Blok čvora ' + st.block.by + ' odlučio je: vrijedi ' + st.block.txs.map(function (t) { return sub(t.id); }).join(', ') + ', a ' + sub('u1') + ' je potrošen. Druga transakcija više nije valjana ni na jednom čvoru.'; }
      else if (p1.length && p2.length && p1[0] !== p2[0]) { v.className = 'verdict v-bad'; v.innerHTML = 'Čvorovi se ne slažu: N1 drži ' + sub(p1[0].id) + ', a N2 drži ' + sub(p2[0].id) + '. Obje transakcije troše ' + sub('u1') + ', pa svaki čvor odbija onu koju je primio drugu.'; }
      else { v.className = 'verdict v-idle'; v.textContent = 'F posjeduje jedan izlaz od 100. Pošaljite dvije transakcije različitim čvorovima.'; }
    }
    root.addEventListener('click', function (e) {
      var a = e.target.getAttribute && e.target.getAttribute('data-a'); if (!a) return;
      if (a === 'reset') reset();
      if (a === 's1') offer('N1', TX.tx1);
      if (a === 's2') offer('N2', TX.tx2);
      if (a === 'gossip') { var a1 = st.nodes.N1.pool.slice(), a2 = st.nodes.N2.pool.slice(); a2.forEach(function (t) { offer('N1', t); }); a1.forEach(function (t) { offer('N2', t); }); }
      if (a === 'mine1' && !st.block) mine('N1');
      if (a === 'mine2' && !st.block) mine('N2');
      render();
    });
    reset(); render();
  }

  /* ---------- 2. Mining: nonce search on a double SHA-256 header ---------- */
  function wMine(root) {
    root.innerHTML = '<div class="cl-mine"><div>' +
      '<div class="card hdr"><div class="cap">Zaglavlje bloka 8</div>' +
      '<div><span class="muted">prethodni</span><span class="mono">' + short(H('blok 7')) + '</span></div>' +
      '<div><span class="muted">korijen transakcija</span><span class="mono">' + short(H('tx1')) + '</span></div>' +
      '<div><span class="muted">nonce</span><b class="mono" data-nonce>0</b></div></div>' +
      '<div class="cap" style="margin-top:12px">dvostruki SHA-256 zaglavlja</div><div class="hx" data-hx></div>' +
      '<div class="row" style="margin-top:12px"><label>Cilj: prvih <input type="range" min="8" max="24" value="16" data-bits> <b data-b></b> bitova = 0</label></div>' +
      '<div class="row" style="margin-top:8px"><button data-a="step">nonce + 1</button><button class="go" data-a="mine">Rudari</button><button data-a="stop">Zaustavi</button><button data-a="check">Provjeri (1 sažetak)</button></div></div>' +
      '<div class="card"><div class="cap">Pokušaji</div><div class="big" data-n>0</div><div class="muted">očekivano oko <b data-exp></b></div>' +
      '<div class="muted" style="margin-top:8px" data-rate></div>' +
      '<table class="hist" style="margin-top:10px;font-size:18px;width:100%"><thead><tr><th>bitova</th><th>pokušaja</th></tr></thead><tbody data-h></tbody></table></div></div>' +
      '<div class="verdict v-idle" style="margin-top:12px" data-v>Mijenjajte nonce dok sažetak ne počne traženim brojem nultih bitova.</div>';
    var prev = H('blok 7'), root_ = H('tx1'), nonce = 0, tries = 0, running = false, t0 = 0;
    var bitsEl = el(root, '[data-bits]');
    function hdr(n) { return 'prethodni:' + prev + '|korijen:' + root_ + '|nonce:' + n; }
    function dsha(n) { return sha256(sha256(enc.encode(hdr(n)))); }
    function zeros(d) { var z = 0; for (var i = 0; i < 32; i++) { if (d[i] === 0) { z += 8; continue; } var b = d[i]; while (!(b & 0x80)) { z++; b <<= 1; } break; } return z; }
    function show(d) {
      var bits = +bitsEl.value, hx = hexOf(d), z = zeros(d), ok = z >= bits;
      var bin = ''; for (var i = 0; i < 4; i++) bin += ('00000000' + d[i].toString(2)).slice(-8);
      el(root, '[data-hx]').className = 'hx' + (ok ? '' : ' no');
      el(root, '[data-hx]').innerHTML = '<span class="muted" style="font-size:17px">binarno: </span><b>' + bin.slice(0, bits) + '</b>' + bin.slice(bits, 32) + '…<br>' + hx.slice(0, 32) + '<br>' + hx.slice(32);
      el(root, '[data-nonce]').textContent = fmt(nonce);
      el(root, '[data-n]').textContent = fmt(tries);
      return ok;
    }
    function setup() { var b = +bitsEl.value; el(root, '[data-b]').textContent = b; el(root, '[data-exp]').innerHTML = '2<sup>' + b + '</sup> = ' + fmt(Math.pow(2, b)); }
    function found() {
      running = false;
      var v = el(root, '[data-v]'); v.className = 'verdict v-good';
      v.innerHTML = 'Dokaz rada pronađen: nonce ' + fmt(nonce) + ' nakon ' + fmt(tries) + ' pokušaja. Svaki čvor to provjerava jednim sažetkom.';
      el(root, '[data-h]').insertAdjacentHTML('beforeend', '<tr><td>' + bitsEl.value + '</td><td>' + fmt(tries) + '</td></tr>');
      var tb = el(root, '[data-h]'); while (tb.children.length > 5) tb.removeChild(tb.firstChild);
    }
    function loop() {
      if (!running) return;
      var start = performance.now(), d, bits = +bitsEl.value;
      while (performance.now() - start < 30) {
        nonce++; tries++; d = dsha(nonce);
        if (zeros(d) >= bits) { show(d); found(); return; }
      }
      show(d);
      var sec = (performance.now() - t0) / 1000;
      el(root, '[data-rate]').textContent = 'brzina: ' + fmt(tries / Math.max(sec, 0.001)) + ' sažetaka/s u pregledniku';
      requestAnimationFrame(loop);
    }
    root.addEventListener('click', function (e) {
      var a = e.target.getAttribute && e.target.getAttribute('data-a'); if (!a) return;
      var v = el(root, '[data-v]');
      if (a === 'step') { running = false; nonce++; tries++; if (show(dsha(nonce))) found(); else { v.className = 'verdict v-idle'; v.textContent = 'Sažetak je iznad cilja; pokušajte sljedeći nonce.'; } }
      if (a === 'mine') { if (show(dsha(nonce)) && tries) { nonce++; } tries = 0; running = true; t0 = performance.now(); v.className = 'verdict v-warn'; v.textContent = 'Rudarenje…'; requestAnimationFrame(loop); }
      if (a === 'stop') running = false;
      if (a === 'check') { var ok = show(dsha(nonce)); v.className = 'verdict ' + (ok ? 'v-good' : 'v-bad'); v.textContent = ok ? 'Provjera jednim sažetkom: prvih ' + bitsEl.value + ' bitova su nule, pa je blok valjan.' : 'Provjera jednim sažetkom: uvjet nije ispunjen, pa bi blok bio odbijen.'; }
    });
    bitsEl.addEventListener('input', function () { running = false; tries = 0; setup(); show(dsha(nonce)); });
    setup(); show(dsha(nonce));
  }

  /* ---------- 3. Branch race: two groups of miners, network delay, heaviest branch ---------- */
  function wRace(root) {
    root.innerHTML = '<div class="cl-race"><div class="row" style="margin-bottom:8px">' +
      '<label>udio skupine A <input type="range" min="10" max="90" value="60" data-q> <b data-qv></b></label>' +
      '<label style="margin-left:12px">kašnjenje mreže <input type="range" min="0" max="300" value="30" data-d> <b data-dv></b></label>' +
      '<span style="flex:1"></span><button data-a="step">Sljedeći blok</button><button class="go" data-a="run">Pokreni</button><button data-a="stop">Zaustavi</button><button data-a="reset">Vrati</button></div>' +
      '<svg viewBox="0 0 1000 250" data-svg></svg>' +
      '<div class="stats"><div class="card"><div class="cap">blokova</div><div data-s1>0</div></div><div class="card"><div class="cap">napuštenih</div><div data-s2>0</div></div>' +
      '<div class="card"><div class="cap">reorganizacija</div><div data-s3>0</div></div><div class="card"><div class="cap">najdublja</div><div data-s4>0</div></div></div>' +
      '<div class="verdict v-idle" style="margin-top:10px" data-v></div></div>';
    var B, tip, t, pending, stats, timer = null, last = '';
    function reset() {
      B = [{ id: 0, h: 0, parent: -1, by: '' }]; tip = { A: 0, B: 0 }; t = 0; pending = []; stats = { reorg: 0, deep: 0 }; last = 'Obje skupine rudare na istom bloku.';
    }
    function ancestorAt(id, h) { while (B[id].h > h) id = B[id].parent; return id; }
    function deliver(to, id) {
      var cur = tip[to];
      if (B[id].h > B[cur].h) {
        var anc = ancestorAt(id, B[cur].h);
        if (anc !== cur) { var depth = 0, a = cur, b = anc; while (a !== b) { a = B[a].parent; b = B[b].parent; depth++; } stats.reorg++; stats.deep = Math.max(stats.deep, depth); last = 'Skupina ' + to + ' prelazi na težu granu: reorganizacija dubine ' + depth + '.'; }
        tip[to] = id;
      }
    }
    function step() {
      // Mean block interval 10 minutes; the delay slider is in seconds.
      var q = +el(root, '[data-q]').value / 100, d = +el(root, '[data-d]').value / 60;
      t += -Math.log(1 - Math.random()) * 10;
      pending.sort(function (x, y) { return x.at - y.at; });
      while (pending.length && pending[0].at <= t) { var p = pending.shift(); deliver(p.to, p.id); }
      var g = Math.random() < q ? 'A' : 'B', other = g === 'A' ? 'B' : 'A';
      var nb = { id: B.length, h: B[tip[g]].h + 1, parent: tip[g], by: g };
      B.push(nb); tip[g] = nb.id; pending.push({ to: other, id: nb.id, at: t + d });
      if (last.indexOf('reorganizacija') < 0) last = 'Skupina ' + g + ' pronašla je blok na visini ' + nb.h + '.';
      render(); last = '';
    }
    function mainSet() {
      var best = B.reduce(function (m, b) { return b.h > m.h ? b : m; }, B[0]), s = {}, id = best.id;
      while (id >= 0) { s[id] = true; id = B[id].parent; }
      return s;
    }
    function render() {
      el(root, '[data-qv]').textContent = el(root, '[data-q]').value + ' %';
      el(root, '[data-dv]').textContent = el(root, '[data-d]').value + ' s';
      var main = mainSet(), maxH = B.reduce(function (m, b) { return Math.max(m, b.h); }, 0), from = Math.max(0, maxH - 13);
      var rowOf = {}, rows = {}, s = '';
      B.forEach(function (b) { if (b.h < from) return; var r = main[b.id] ? 0 : 1; while (rows[b.h + ':' + r]) r++; rows[b.h + ':' + r] = true; rowOf[b.id] = r; });
      function xy(b) { return [40 + (b.h - from) * 70, 200 - rowOf[b.id] * 70]; }
      B.forEach(function (b) {
        if (b.h <= from || rowOf[b.id] === undefined || rowOf[b.parent] === undefined) return;
        var a = xy(b), p = xy(B[b.parent]);
        s += '<line x1="' + (a[0] - 26) + '" y1="' + a[1] + '" x2="' + (p[0] + 26) + '" y2="' + p[1] + '" stroke="#b3c4d0" stroke-width="2"/>';
      });
      B.forEach(function (b) {
        if (rowOf[b.id] === undefined) return;
        var p = xy(b), on = main[b.id], c = b.by === 'A' ? C.blue : b.by === 'B' ? C.violet : C.muted;
        s += '<rect x="' + (p[0] - 26) + '" y="' + (p[1] - 22) + '" width="52" height="44" rx="10" fill="' + (on ? '#fff' : '#f1f3f5') + '" stroke="' + (on ? c : '#c9d1d8') + '" stroke-width="2.4"' + (on ? '' : ' stroke-dasharray="5 4"') + '/>' +
          '<text x="' + p[0] + '" y="' + (p[1] + 7) + '" text-anchor="middle" font-size="18" font-weight="700" fill="' + (on ? c : C.muted) + '" font-family="Source Sans 3,Arial">' + (b.by || 'G') + '</text>';
        if (tip.A === b.id) s += '<text x="' + p[0] + '" y="' + (p[1] - 30) + '" text-anchor="middle" font-size="15" fill="' + C.blue + '" font-family="Source Sans 3,Arial">vrh A</text>';
        if (tip.B === b.id) s += '<text x="' + p[0] + '" y="' + (p[1] + (tip.A === b.id ? 42 : -30)) + '" text-anchor="middle" font-size="15" fill="' + C.violet + '" font-family="Source Sans 3,Arial">vrh B</text>';
      });
      el(root, '[data-svg]').innerHTML = s;
      var stale = B.filter(function (b) { return b.id && !main[b.id]; }).length;
      el(root, '[data-s1]').textContent = B.length - 1; el(root, '[data-s2]').textContent = stale; el(root, '[data-s3]').textContent = stats.reorg; el(root, '[data-s4]').textContent = stats.deep;
      var v = el(root, '[data-v]');
      v.className = 'verdict ' + (last.indexOf('reorganizacija') >= 0 ? 'v-warn' : 'v-idle');
      v.textContent = (last || ('Vrijeme: ' + fmt(t) + ' min. ')) + ' Isprekidani blokovi su na napuštenim granama.';
    }
    root.addEventListener('click', function (e) {
      var a = e.target.getAttribute && e.target.getAttribute('data-a'); if (!a) return;
      if (a === 'step') step();
      if (a === 'run' && !timer) timer = setInterval(step, 450);
      if (a === 'stop' || a === 'reset') { clearInterval(timer); timer = null; }
      if (a === 'reset') { reset(); render(); }
    });
    ['[data-q]', '[data-d]'].forEach(function (k) { el(root, k).addEventListener('input', render); });
    reset(); render();
  }

  /* ---------- 4. Double-spend attack: Nakamoto formula vs simulation ---------- */
  function nakamoto(q, z) {
    // Nakamoto (2008), §11, AttackerSuccessProbability.
    var p = 1 - q, lambda = z * (q / p), sum = 1;
    if (q >= p) return 1;
    for (var k = 0; k <= z; k++) {
      var poisson = Math.exp(-lambda);
      for (var i = 1; i <= k; i++) poisson *= lambda / i;
      sum -= poisson * (1 - Math.pow(q / p, z - k));
    }
    return sum;
  }
  function wAttack(root) {
    root.innerHTML = '<div class="cl-att"><div style="display:flex;flex-direction:column;gap:10px">' +
      '<div class="card"><label>udio napadača q <input type="range" min="5" max="50" value="10" data-q> <b data-qv></b></label>' +
      '<label style="margin-top:8px">potvrde z <input type="range" min="0" max="12" value="1" data-z> <b data-zv></b></label></div>' +
      '<div class="card"><div class="cap">Nakamotova formula</div><div class="big" data-f></div></div>' +
      '<div class="card"><div class="cap">Simulacija (20 000 utrka)</div><div class="big" data-m>–</div><button class="go" data-a="sim" style="margin-top:6px">Pokreni utrke</button></div></div>' +
      '<div><div class="cap" style="margin-bottom:6px">Vjerojatnost uspjeha napada prema broju potvrda (logaritamska skala)</div><svg viewBox="0 0 640 380" data-svg></svg>' +
      '<div class="muted" style="font-size:16px;margin-top:6px">Simulacija dodaje blok po blok; svaki je napadačev s vjerojatnošću q, a napadač uspijeva ako sustigne javnu granu. Formula pretpostavlja da napadačev napredak slijedi Poissonovu razdiobu; simulacija obično daje nešto veće brojeve, ali jednak pad s brojem potvrda.</div></div></div>' +
      '<div class="verdict v-idle" style="margin-top:10px" data-v></div>';
    function need(k) { var few = k % 10 >= 2 && k % 10 <= 4 && (k % 100 < 12 || k % 100 > 14), one = k % 10 === 1 && k % 100 !== 11; return one ? 'potrebna je ' + k + ' potvrda' : few ? 'potrebne su ' + k + ' potvrde' : 'potrebno je ' + k + ' potvrda'; }
    function vals() { return { q: +el(root, '[data-q]').value / 100, z: +el(root, '[data-z]').value }; }
    function pct(x) { return x >= 0.01 ? (x * 100).toFixed(1).replace('.', ',') + ' %' : (x * 100).toPrecision(2).replace('.', ',') + ' %'; }
    function simulate(q, z, n) {
      var ok = 0;
      for (var r = 0; r < n; r++) {
        var hon = 0, att = 0;
        while (hon < z) { if (Math.random() < q) att++; else hon++; }
        var deficit = z - att;
        // Catch up from the deficit (gambler's ruin); give up after a large deficit.
        while (deficit > 0 && deficit < 80) { if (Math.random() < q) deficit--; else deficit++; }
        if (deficit <= 0) ok++;
      }
      return ok / n;
    }
    function render(sim) {
      var v = vals();
      el(root, '[data-qv]').textContent = v.q.toFixed(2).replace('.', ','); el(root, '[data-zv]').textContent = v.z;
      var P = nakamoto(v.q, v.z);
      el(root, '[data-f]').textContent = pct(P);
      if (sim !== undefined) el(root, '[data-m]').textContent = pct(sim); else el(root, '[data-m]').textContent = '–';
      var s = '', x0 = 60, y0 = 330, w = 560, hgt = 300;
      [1, 1e-1, 1e-2, 1e-3, 1e-4, 1e-5, 1e-6].forEach(function (g, i) {
        var y = y0 - (6 - i) * hgt / 6;
        s += '<line x1="' + x0 + '" x2="' + (x0 + w) + '" y1="' + y + '" y2="' + y + '" stroke="#edf2f5"/><text x="' + (x0 - 8) + '" y="' + (y + 5) + '" text-anchor="end" font-size="14" fill="' + C.muted + '" font-family="Source Sans 3,Arial">' + (i ? '10⁻' + '¹²³⁴⁵⁶'[i - 1] : '1') + '</text>';
      });
      var y0p = y0 - hgt * (Math.log10(0.001) + 6) / 6 - 0;
      var yThr = y0 - (6 + Math.log10(0.001)) * hgt / 6;
      s += '<line x1="' + x0 + '" x2="' + (x0 + w) + '" y1="' + yThr + '" y2="' + yThr + '" stroke="' + C.red + '" stroke-dasharray="6 5"/><text x="' + (x0 + w) + '" y="' + (yThr - 6) + '" text-anchor="end" font-size="14" fill="' + C.red + '" font-family="Source Sans 3,Arial">0,1 %</text>';
      for (var z = 0; z <= 12; z++) {
        var p = Math.max(nakamoto(v.q, z), 1e-6), bh = (6 + Math.log10(p)) * hgt / 6, x = x0 + 8 + z * (w / 13);
        s += '<rect x="' + x + '" y="' + (y0 - bh) + '" width="' + (w / 13 - 10) + '" height="' + bh + '" rx="4" fill="' + (z === v.z ? C.amber : '#9fc3d8') + '"/>' +
          '<text x="' + (x + (w / 13 - 10) / 2) + '" y="' + (y0 + 20) + '" text-anchor="middle" font-size="15" fill="' + C.ink + '" font-family="Source Sans 3,Arial">' + z + '</text>';
      }
      s += '<text x="' + (x0 + w / 2) + '" y="' + (y0 + 44) + '" text-anchor="middle" font-size="15" fill="' + C.muted + '" font-family="Source Sans 3,Arial">broj potvrda z</text>';
      el(root, '[data-svg]').innerHTML = s;
      var zNeed = null; for (var k = 0; k < 400; k++) if (nakamoto(v.q, k) < 0.001) { zNeed = k; break; }
      var vd = el(root, '[data-v]');
      vd.className = 'verdict ' + (v.q >= 0.5 ? 'v-bad' : P < 0.001 ? 'v-good' : 'v-warn');
      vd.textContent = v.q >= 0.5 ? 'Uz q ≥ 0,5 napadač s dovoljno vremena uvijek sustiže javnu granu, pa potvrde ne pomažu.' :
        'Uz q = ' + v.q.toFixed(2).replace('.', ',') + ' i z = ' + v.z + ' napad uspijeva s vjerojatnošću ' + pct(P) + '. Za vjerojatnost manju od 0,1 % ' + need(zNeed) + '.';
    }
    el(root, '[data-a=sim]').addEventListener('click', function () { var v = vals(); render(simulate(v.q, v.z, 20000)); });
    ['[data-q]', '[data-z]'].forEach(function (k) { el(root, k).addEventListener('input', function () { render(); }); });
    render();
  }

  var WIDGETS = { utxo: wUtxo, mine: wMine, race: wRace, attack: wAttack };
  function init() {
    injectCss();
    Array.prototype.forEach.call(document.querySelectorAll('.cl[data-w]'), function (e) {
      if (e.__blDone) return; e.__blDone = true;
      var f = WIDGETS[e.getAttribute('data-w')];
      if (f) f(e);
    });
  }
  window.__bitcoinLabNakamoto = nakamoto;
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
