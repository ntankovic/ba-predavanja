/* Interactive simulations for lecture 03 (lecturer request, 2026-11-27).
 * Embedded as <div class="cl" data-w="hash|birthday|chain|merkle|sig|fork"></div>.
 * Hashes are real SHA-256 (synchronous implementation below, checked against FIPS 180-4 test vector "abc").
 * Signatures are real: WebCrypto Ed25519, with ECDSA P-256 as a fallback where Ed25519 is missing.
 * Every digest is shown short (first 6 and last 4 hex digits) with a colour dot derived from its first two bytes,
 * so equal digests look equal everywhere. Red marks a failed check or an attacker's action only.
 */
(function () {
  'use strict';
  if (window.__cryptoLab) return;
  window.__cryptoLab = true;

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
  // Merkle node: hash of the 64 concatenated digest bytes, not of their hex text.
  function HPair(a, b) { return hexOf(sha256(Uint8Array.from((a + b).match(/../g), function (x) { return parseInt(x, 16); }))); }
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
    /* hash */
    '.cl-hash{display:grid;grid-template-columns:1fr 350px;gap:14px 22px;align-items:start}' +
    '.cl-hash .hexline{font-family:Menlo,Consolas,monospace;font-size:25px;line-height:1.4;margin:10px 2px 0;white-space:nowrap}' +
    '.cl-hash .hexline b{background:#fde3bf;color:#7a4608;font-weight:700;border-radius:2px}' +
    '.cl-hash .grid{display:grid;grid-template-columns:repeat(16,17px);gap:3px}' +
    '.cl-hash .grid span{width:17px;height:17px;border-radius:2px;background:#e2eaf0}' +
    '.cl-hash .grid span.d{background:' + C.amber + '}' +
    /* birthday */
    '.cl-bd{display:grid;grid-template-columns:1fr 1fr;gap:14px}' +
    '.cl-bd .bar{height:18px;border-radius:9px;background:#e6edf2;overflow:hidden;margin:8px 0 4px}' +
    '.cl-bd .bar i{display:block;height:100%;width:0;border-radius:7px}' +
    '.cl-bd input[type=range]{width:170px}' +
    '.cl-bd .how{font-size:18px;margin-top:4px}.cl-bd .cmp{font-size:18px;color:' + C.ink + '}' +
    '.cl table.hist{width:100%;border-collapse:collapse}.cl table.hist th{font-size:16px;color:' + C.muted + ';text-align:left;border-bottom:1.5px solid ' + C.line + ';padding:4px 10px}.cl table.hist td{padding:4px 10px;border-bottom:1px solid #edf2f5;font-variant-numeric:tabular-nums}' +
    /* chain */
    '.cl-chain .blocks{display:flex;align-items:stretch;gap:0}' +
    '.cl-chain .blk{flex:1;border:1.5px solid #9fb3c2;border-radius:14px;background:#fff;overflow:hidden;box-shadow:0 3px 8px #24445c12;transition:border-color .2s}' +
    '.cl-chain .blk.tamper{border-color:' + C.amber + '}' +
    '.cl-chain .blk h4{margin:0;padding:8px 14px;font-size:23px;background:#eaf2f7;color:' + C.ink + ';display:flex;justify-content:space-between;align-items:center}' +
    '.cl-chain .blk .bd{padding:10px 14px;display:flex;flex-direction:column;gap:8px;font-size:19px}' +
    '.cl-chain .blk .bd input{font-size:21px;padding:6px 10px}' +
    '.cl-chain .blk .ft{padding:10px 14px;border-top:1px dashed #c9d7e1;background:#fbfcfd;font-size:19px}' +
    '.cl-chain .link{width:46px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:22px;font-weight:700}' +
    '.cl-chain .link svg{width:40px;height:22px}' +
    '.cl-chain .bottom{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:16px;min-height:120px}' +
    /* merkle */
    '.cl-mk{display:grid;grid-template-columns:1fr 300px;gap:12px;font-size:19px}' +
    '.cl-mk svg{width:100%;height:auto;background:#fff;border:1px solid ' + C.line + ';border-radius:12px}' +
    '.cl-mk svg .tx{cursor:pointer}' +
    '.cl-mk input[type=range]{width:100%}' +
    '.cl .sw{display:inline-block;width:.55em;height:.55em;border-radius:50%;vertical-align:.06em;margin-right:.15em}' +
    /* sig */
    '.cl-sig{display:grid;grid-template-columns:400px 1fr;gap:16px}' +
    '.cl-sig .acts{display:flex;flex-direction:column;gap:6px}' +
    '.cl-sig .acts button{text-align:left;font-size:18px;padding:6px 12px}' +
    '.cl-sig .inbox{display:flex;flex-direction:column;gap:7px;max-height:500px;overflow:auto}' +
    '.cl-sig .msg{border:1px solid ' + C.line + ';border-left:6px solid ' + C.blue + ';border-radius:10px;padding:7px 14px;background:#fff;font-size:17px}' +
    '.cl-sig .msg.rej{border-left-color:' + C.red + '}.cl-sig .msg.acc{border-left-color:' + C.green + '}.cl-sig .msg.eq{border-left-color:' + C.amber + '}' +
    '.cl-sig .msg .t{font-size:21px;font-weight:700}' +
    '.cl-sig [data-keys]>div{display:flex;gap:14px;align-items:center;font-size:19px;margin:3px 0}' +
    /* fork */
    '.cl-fork .props{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-bottom:10px}' +
    '.cl-fork .mem{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}' +
    '.cl-fork .m{border:1.5px solid #9fb3c2;border-radius:14px;padding:10px 14px;background:#fff;cursor:pointer;font-size:19px;min-height:215px;line-height:1.45}' +
    '.cl-fork .m h4{margin:0 0 6px;font-size:28px;display:flex;justify-content:space-between}' +
    '.cl-fork .m.a{border-color:' + C.blue + ';background:#f1f8fc}.cl-fork .m.b{border-color:' + C.violet + ';background:#f5f3fb}' +
    '.cl-fork .tag{display:inline-block;padding:1px 10px;border-radius:999px;font-weight:700;font-size:17px;color:#fff}' +
    '.cl-fork .ta{background:' + C.blue + '}.cl-fork .tb{background:' + C.violet + '}' +
    '';

  function injectCss() {
    if (document.getElementById('cl-css')) return;
    var st = document.createElement('style'); st.id = 'cl-css'; st.textContent = CSS; document.head.appendChild(st);
  }

  /* ---------- 1. Live hash and changed bits ---------- */
  function wHash(root) {
    root.innerHTML =
      '<div class="cl-hash">' +
      '<div>' +
      '<div class="cap">Ulaz 1</div><input type="text" data-i="0" value="tx1: 80 iz F na X"><div class="hexline" data-o="0"></div>' +
      '<div class="cap" style="margin-top:16px">Ulaz 2</div><input type="text" data-i="1" value="tx1: 90 iz F na X"><div class="hexline" data-o="1"></div>' +
      '<p class="muted" style="font-size:19px;margin:18px 0 0">SHA-256 u pregledniku, 64 heksadekadska znaka = 256 bitova. Istaknuti znakovi razlikuju se između dvaju sažetaka.</p>' +
      '</div>' +
      '<div class="card"><div class="cap">Bitovi koji se razlikuju</div><div class="grid" style="margin:10px 0"></div>' +
      '<div class="big" data-n></div><div class="muted" style="font-size:19px">od 256; slučajan niz dao bi oko 128</div></div>' +
      '</div>';
    var ins = root.querySelectorAll('input'), outs = root.querySelectorAll('.hexline'), grid = root.querySelector('.grid');
    for (var i = 0; i < 256; i++) grid.appendChild(document.createElement('span'));
    var cells = grid.children;
    function update() {
      var a = sha256(enc.encode(ins[0].value)), b = sha256(enc.encode(ins[1].value)), ha = hexOf(a), hb = hexOf(b), n = 0;
      [ha, hb].forEach(function (hx, k) {
        var other = k ? ha : hb, s = '';
        for (var j = 0; j < 64; j++) s += (j === 32 ? '<br>' : '') + (hx[j] !== other[j] ? '<b>' + hx[j] + '</b>' : hx[j]);
        outs[k].innerHTML = s;
      });
      for (var bit = 0; bit < 256; bit++) {
        var d = ((a[bit >> 3] ^ b[bit >> 3]) >> (7 - (bit & 7))) & 1;
        n += d; cells[bit].className = d ? 'd' : '';
      }
      root.querySelector('[data-n]').textContent = n;
    }
    ins[0].addEventListener('input', update); ins[1].addEventListener('input', update);
    update();
  }

  /* ---------- 2. Preimage vs collision on a truncated hash ---------- */
  function wBirthday(root) {
    root.innerHTML =
      '<div class="row" style="margin-bottom:10px"><label>Sažetak skraćen na <input type="range" min="12" max="24" value="20"> <b class="mono" data-bits></b></label>' +
      '<span class="muted" data-space></span><span style="flex:1"></span>' +
      '<button class="go" data-run>Pokreni oba napada</button><button data-stop>Zaustavi</button></div>' +
      '<div class="cl-bd">' +
      '<div class="card"><div class="cap" style="color:' + C.blue + '">Jednosmjernost: pogodi ulaz za zadani sažetak</div>' +
      '<div style="margin:6px 0">cilj: prvih <span data-b2></span> bitova od H(„tx1: 80 iz F na X”) = <b class="mono" data-target></b></div>' +
      '<div class="big" data-pa>0</div><div class="muted">pokušaja; očekivano oko <b data-pe></b></div>' +
      '<div class="how">svaki novi sažetak uspoređuje se <b>samo s ciljem</b></div>' +
      '<div class="bar"><i style="background:' + C.blue + '" data-pb></i></div><div class="cmp">usporedbi: <b data-pp>0</b> = broj pokušaja</div><div data-pr class="muted" style="min-height:52px">ulazi „pokušaj 1”, „pokušaj 2”, …</div></div>' +
      '<div class="card"><div class="cap" style="color:' + C.amber + '">Kolizija: bilo koja dva jednaka</div>' +
      '<div style="margin:6px 0">cilj: bilo koja dva ulaza s istih prvih <span data-b3></span> bitova</div>' +
      '<div class="big" data-ca>0</div><div class="muted">pokušaja; očekivano oko <b data-ce></b></div>' +
      '<div class="how">svaki novi sažetak uspoređuje se <b>sa svim dosad spremljenima</b> (tablica)</div>' +
      '<div class="bar"><i style="background:' + C.amber + '" data-cb></i></div><div class="cmp">parova uspoređeno: <b data-cp>0</b> ≈ k²/2</div><div data-cr class="muted" style="min-height:52px">ulazi „ulaz 1”, „ulaz 2”, …</div></div>' +
      '</div>' +
      '<table class="hist" style="margin-top:12px;font-size:19px"><thead><tr><th>n bitova</th><th>pogađanje ulaza: pokušaja</th><th>kolizija: pokušaja</th><th>omjer</th></tr></thead><tbody data-h><tr><td colspan="4" class="muted">pokrenite napad za nekoliko vrijednosti n</td></tr></tbody></table>' +
      '<div class="verdict v-idle" style="margin-top:12px" data-v>Za puni SHA-256 (n = 256): pogađanje ulaza oko 2<sup>256</sup>, kolizija oko 2<sup>128</sup> pokušaja.</div>';
    var q = function (s) { return root.querySelector(s); };
    var range = q('input[type=range]'), running = false, st;
    function setup() {
      var n = +range.value;
      q('[data-bits]').textContent = n + ' bitova';
      q('[data-space]').textContent = '(' + fmt(Math.pow(2, n)) + ' mogućih vrijednosti)';
      q('[data-b2]').textContent = n; q('[data-b3]').textContent = n;
      var t = sha256(enc.encode('tx1: 80 iz F na X'));
      st = { salt: Math.random().toString(36).slice(2, 6), n: n, target: trunc(t, n), pa: 0, ca: 0, pDone: false, cDone: false, seen: new Map(), pe: Math.pow(2, n), ce: Math.sqrt(Math.PI / 2 * Math.pow(2, n)) };
      q('[data-target]').textContent = '0x' + st.target.toString(16).padStart(Math.ceil(n / 4), '0');
      q('[data-pe]').innerHTML = '2<sup>' + n + '</sup> = ' + fmt(st.pe);
      q('[data-ce]').innerHTML = '2<sup>' + (n / 2) + '</sup> · 1,25 ≈ ' + fmt(st.ce);
      draw();
      q('[data-pr]').innerHTML = 'ulazi „pokušaj ' + st.salt + '-1”, „pokušaj ' + st.salt + '-2”, …'; q('[data-cr]').innerHTML = 'ulazi „ulaz ' + st.salt + '-1”, „ulaz ' + st.salt + '-2”, …';
    }
    function trunc(d, n) { var v = (d[0] * 16777216 + d[1] * 65536 + d[2] * 256 + d[3]); return Math.floor(v / Math.pow(2, 32 - n)); }
    function draw() {
      q('[data-pa]').textContent = fmt(st.pa); q('[data-ca]').textContent = fmt(st.ca);
      // Both bars measure comparisons against the same scale 2^n: one per attempt for the preimage, k(k-1)/2 pairs for the collision.
      var pairs = st.ca * (st.ca - 1) / 2;
      q('[data-pp]').textContent = fmt(st.pa); q('[data-cp]').textContent = fmt(pairs);
      q('[data-pb]').style.width = Math.min(100, 100 * st.pa / st.pe) + '%';
      q('[data-cb]').style.width = Math.min(100, 100 * pairs / st.pe) + '%';
    }
    function step() {
      if (!running) return;
      var t0 = performance.now();
      while (performance.now() - t0 < 30) {
        for (var r = 0; r < 200; r++) {
          if (!st.pDone) {
            st.pa++;
            if (trunc(sha256(enc.encode('pokušaj ' + st.salt + '-' + st.pa)), st.n) === st.target) {
              st.pDone = true;
              q('[data-pr]').innerHTML = '<span class="ok">pronađeno:</span> „pokušaj ' + st.salt + '-' + st.pa + '” ima istih prvih ' + st.n + ' bitova';
            }
          }
          if (!st.cDone) {
            st.ca++;
            var v = trunc(sha256(enc.encode('ulaz ' + st.salt + '-' + st.ca)), st.n);
            if (st.seen.has(v)) {
              st.cDone = true;
              q('[data-cr]').innerHTML = '<span class="ok">pronađeno:</span> „ulaz ' + st.salt + '-' + st.seen.get(v) + '” i „ulaz ' + st.salt + '-' + st.ca + '” → 0x' + v.toString(16);
            } else st.seen.set(v, st.ca);
          }
          if (st.pDone && st.cDone) break;
        }
        if (st.pDone && st.cDone) break;
      }
      draw();
      if (st.cDone && !st.pDone) q('[data-v]').className = 'verdict v-warn', q('[data-v]').innerHTML = 'Kolizija je nađena nakon ' + fmt(st.ca) + ' pokušaja; ulaz za zadani sažetak još se traži.';
      if (st.pDone && st.cDone) {
        running = false;
        var tb = q('[data-h]'); if (tb.querySelector('.muted')) tb.innerHTML = '';
        tb.insertAdjacentHTML('beforeend', '<tr><td>' + st.n + '</td><td>' + fmt(st.pa) + '</td><td>' + fmt(st.ca) + '</td><td>' + fmt(st.pa / st.ca) + ' : 1</td></tr>');
        while (tb.children.length > 4) tb.removeChild(tb.firstChild);
        q('[data-v]').className = 'verdict v-good';
        q('[data-v]').innerHTML = 'Pogađanje ulaza: ' + fmt(st.pa) + ' pokušaja; kolizija: ' + fmt(st.ca) + '. U prosjeku oba trebaju oko 2<sup>' + st.n + '</sup> usporedbi, ali k-ti ulaz kolizije uspoređuje se s k − 1 prethodnih, pa je pokušaja samo oko 2<sup>' + (st.n / 2) + '</sup>.';
        return;
      }
      requestAnimationFrame(step);
    }
    range.addEventListener('input', function () { running = false; setup(); });
    q('[data-run]').addEventListener('click', function () { running = false; setup(); running = true; requestAnimationFrame(step); });
    q('[data-stop]').addEventListener('click', function () { running = false; });
    setup();
  }

  /* ---------- 3. Editable hash-linked blocks ---------- */
  var ORIG = [[5, '50 iz Y na X'], [6, '20 iz X na Y'], [7, '30 iz F na X'], [8, '10 iz Y na F']], GEN = H('blok 4');
  function blockHash(n, prev, data) { return H('blok ' + n + '\nprethodni: ' + prev + '\n' + data); }
  function wChain(root) {
    var blocks, remembered;
    function hashOf(b) { return blockHash(b.n, b.prev, b.data); }
    function reset() {
      blocks = []; var prev = GEN;
      ORIG.forEach(function (o) { var b = { n: o[0], data: o[1], orig: o[1], prev: prev }; b.prev = prev; prev = hashOf(b); blocks.push(b); });
      remembered = hashOf(blocks[blocks.length - 1]);
    }
    root.innerHTML =
      '<div class="cl-chain"><div class="blocks"></div>' +
      '<div class="row" style="margin-top:12px"><span class="muted">Izmijenite iznos u bilo kojem bloku.</span><span style="flex:1"></span>' +
      '<button class="atk" data-fix>Napadač: preračunaj veze do vrha</button><button data-reset>Vrati izvorno</button></div>' +
      '<div class="bottom"><div class="card" data-links></div>' +
      '<div class="card"><b>D pamti vrh</b><div data-head style="margin-top:6px"></div></div></div>' +
      '<div class="verdict v-idle" style="margin-top:12px" data-v></div></div>';
    var box = root.querySelector('.blocks');
    function render() {
      box.innerHTML = '';
      blocks.forEach(function (b, i) {
        if (i) {
          var ok = b.prev === hashOf(blocks[i - 1]);
          var l = document.createElement('div'); l.className = 'link';
          l.innerHTML = '<svg viewBox="0 0 40 22"><path d="M38 11H6M13 4L5 11l8 7" fill="none" stroke="' + (ok ? C.green : C.red) + '" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="' + (ok ? 'ok' : 'bad') + '">' + (ok ? '✓' : '✗') + '</span>';
          box.appendChild(l);
        }
        var d = document.createElement('div');
        d.className = 'blk' + (b.data !== b.orig ? ' tamper' : '');
        d.innerHTML = '<h4>Blok ' + b.n + (b.data !== b.orig ? '<span style="color:' + C.amber + ';font-size:15px">izmijenjen</span>' : '') + '</h4>' +
          '<div class="bd"><div class="muted">prethodni:</div><div>' + dig(b.prev) + '</div><input type="text" value="' + esc(b.data) + '"></div>' +
          '<div class="ft">h<sub>' + b.n + '</sub> = ' + dig(hashOf(b)) + '</div>';
        d.querySelector('input').addEventListener('input', function (ev) {
          b.data = ev.target.value; refresh(d, b); status();
        });
        box.appendChild(d);
      });
      status();
    }
    function refresh(d, b) {
      // Update digests in place so the input keeps focus while typing.
      d.className = 'blk' + (b.data !== b.orig ? ' tamper' : '');
      d.querySelector('.ft').innerHTML = 'h<sub>' + b.n + '</sub> = ' + dig(hashOf(b));
      var h4 = d.querySelector('h4');
      h4.innerHTML = 'Blok ' + b.n + (b.data !== b.orig ? '<span style="color:' + C.amber + ';font-size:15px">izmijenjen</span>' : '');
      var links = box.querySelectorAll('.link');
      blocks.forEach(function (x, i) {
        if (!i) return;
        var ok = x.prev === hashOf(blocks[i - 1]);
        links[i - 1].innerHTML = '<svg viewBox="0 0 40 22"><path d="M38 11H6M13 4L5 11l8 7" fill="none" stroke="' + (ok ? C.green : C.red) + '" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="' + (ok ? 'ok' : 'bad') + '">' + (ok ? '✓' : '✗') + '</span>';
      });
    }
    function status() {
      var broken = 0;
      blocks.forEach(function (x, i) { if (i && x.prev !== hashOf(blocks[i - 1])) broken++; });
      var head = hashOf(blocks[blocks.length - 1]);
      root.querySelector('[data-links]').innerHTML = '<b>Veze</b><div style="margin-top:6px">' +
        (broken ? '<span class="bad">' + broken + ' od 3 ne vrijede ✗</span>: blok pokazuje na sažetak koji više ne postoji' : '<span class="ok">sve 3 vrijede ✓</span>') + '</div>';
      var same = head === remembered;
      root.querySelector('[data-head]').innerHTML =
        'zapamćeno ' + dig(remembered) + '<br>trenutno ' + dig(head) + ' ' + (same ? '<span class="ok">isto ✓</span>' : '<span class="bad">različito ✗</span>');
      var v = root.querySelector('[data-v]'), changed = blocks.some(function (x) { return x.data !== x.orig; });
      if (!changed && !broken) { v.className = 'verdict v-idle'; v.textContent = 'Izvorna povijest: sve veze vrijede, vrh je onaj koji D pamti.'; }
      else if (broken) { v.className = 'verdict v-bad'; v.textContent = 'Izmjena je vidljiva: prekinuta veza otkriva izmijenjeni blok.'; }
      else { v.className = 'verdict v-warn'; v.textContent = 'Veze su popravljene, ali vrh se promijenio: D izmjenu ipak vidi.'; }
    }
    root.querySelector('[data-fix]').addEventListener('click', function () {
      for (var i = 1; i < blocks.length; i++) blocks[i].prev = hashOf(blocks[i - 1]);
      render();
    });
    root.querySelector('[data-reset]').addEventListener('click', function () { reset(); render(); });
    reset(); render();
  }

  /* ---------- 4. Merkle tree and membership proof ---------- */
  function wMerkle(root) {
    // Block 9; the first four are tx3-tx6 from the slides.
    var FIRST = 3, TX = ['20 iz X na Y', '10 iz Y na F', '5 iz X na F', '15 iz Y na X', '25 iz X na F', '40 iz F na Y', '10 iz F na X', '12 iz Y na X'];
    var txs, levels, knownRoot, sel = 2;
    function build() {
      levels = [txs.map(function (t, i) { return H('tx' + (i + FIRST) + ': ' + t); })];
      while (levels[levels.length - 1].length > 1) {
        var lv = levels[levels.length - 1], up = [];
        for (var i = 0; i < lv.length; i += 2) up.push(HPair(lv[i], lv[i + 1]));
        levels.push(up);
      }
    }
    function reset() { txs = TX.slice(); build(); knownRoot = levels[3][0]; }
    root.innerHTML = '<div class="cl-mk"><div><svg viewBox="0 0 1000 400"></svg>' +
      '<div class="row" style="margin-top:8px"><span class="muted">Kliknite transakciju.</span><span style="flex:1"></span>' +
      '<button class="atk" data-edit>Napadač: izmijeni odabranu</button><button data-reset>Vrati izvorno</button></div></div>' +
      '<div style="display:flex;flex-direction:column;gap:10px"><div class="card" data-proof></div>' +
      '<div class="card"><div class="cap">Veličina dokaza</div><input type="range" min="2" max="24" value="10" data-k>' +
      '<div data-size style="font-size:17px"></div></div></div></div>' +
      '<div class="verdict v-idle" style="margin-top:10px" data-v></div>';
    var svg = root.querySelector('svg');
    function pos(level, i) { var count = 8 >> level, w = 1000 / count; return [w * i + w / 2, 300 - level * 92]; }
    function render() {
      var proof = {}, path = {}, idx = sel;
      for (var l = 0; l < 3; l++) { proof[l + ':' + (idx ^ 1)] = true; path[l + ':' + idx] = true; idx >>= 1; }
      path['3:0'] = true;
      var s = '';
      for (var lv = 0; lv < 3; lv++) for (var i = 0; i < levels[lv].length; i++) {
        var a = pos(lv, i), b = pos(lv + 1, i >> 1);
        var on = path[lv + ':' + i];
        s += '<line x1="' + a[0] + '" y1="' + (a[1] - 20) + '" x2="' + b[0] + '" y2="' + (b[1] + 20) + '" stroke="' + (on ? C.amber : '#b9c8d3') + '" stroke-width="' + (on ? 3.5 : 2) + '"/>';
      }
      for (lv = 0; lv < 4; lv++) for (i = 0; i < levels[lv].length; i++) {
        var p = pos(lv, i), key = lv + ':' + i, hx = levels[lv][i];
        var fill = '#f3f8fb', stroke = '#c6dbe8';
        if (proof[key]) { fill = '#e3f3e9'; stroke = C.green; }
        if (path[key]) { fill = '#fdf0dc'; stroke = C.amber; }
        var w = lv === 3 ? 210 : 116;
        s += '<rect x="' + (p[0] - w / 2) + '" y="' + (p[1] - 20) + '" width="' + w + '" height="40" rx="20" fill="' + fill + '" stroke="' + stroke + '" stroke-width="2"/>' +
          '<circle cx="' + (p[0] - w / 2 + 17) + '" cy="' + p[1] + '" r="6" fill="' + colourOf(hx) + '"/>' +
          '<text x="' + (p[0] + 8) + '" y="' + (p[1] + 6) + '" text-anchor="middle" font-family="Menlo,monospace" font-size="19" fill="' + C.ink + '">' + (lv === 3 ? 'korijen ' : '') + hx.slice(0, 6) + '</text>';
      }
      for (i = 0; i < 8; i++) {
        var q = pos(0, i), on2 = i === sel, changed = txs[i] !== TX[i];
        s += '<g class="tx" data-i="' + i + '"><line x1="' + q[0] + '" y1="' + (q[1] + 20) + '" x2="' + q[0] + '" y2="' + (q[1] + 40) + '" stroke="#b9c8d3" stroke-width="2"/>' +
          '<rect x="' + (q[0] - 60) + '" y="' + (q[1] + 40) + '" width="120" height="54" rx="10" fill="' + (changed ? '#fbeaec' : on2 ? '#fff6ea' : '#fff') + '" stroke="' + (changed ? C.red : on2 ? C.amber : '#c6dbe8') + '" stroke-width="' + (on2 ? 2.5 : 1.5) + '"/>' +
          '<text x="' + q[0] + '" y="' + (q[1] + 62) + '" text-anchor="middle" font-size="19" font-weight="700" fill="#8a5a1c" font-family="Source Sans 3,Arial">tx' + (i + FIRST) + '</text>' +
          '<text x="' + q[0] + '" y="' + (q[1] + 84) + '" text-anchor="middle" font-size="16" fill="' + C.ink + '" font-family="Source Sans 3,Arial">' + esc(txs[i]) + '</text></g>';
      }
      svg.innerHTML = s;
      Array.prototype.forEach.call(svg.querySelectorAll('.tx'), function (g) {
        g.addEventListener('click', function () { sel = +g.getAttribute('data-i'); render(); });
      });
      // Proof panel: the client recomputes the path from tx and the three sibling digests.
      var list = '', id = sel;
      for (l = 0; l < 3; l++) { list += '<div>' + dig(levels[l][id ^ 1]) + '</div>'; id >>= 1; }
      var ok = levels[3][0] === knownRoot;
      root.querySelector('[data-proof]').innerHTML = '<div class="cap">Dokaz za tx' + (sel + FIRST) + '</div>' +
        '<div style="margin:4px 0 2px">' + (ok ? '' : '') + '3 sažetka susjeda (<i class="sw" style="background:' + C.green + '"></i> zeleno):</div>' + list +
        '<div style="margin-top:6px">poznati korijen: ' + dig(knownRoot) + '</div>' +
        '<div>izračunani korijen: ' + dig(levels[3][0]) + ' ' + (ok ? '<span class="ok">✓</span>' : '<span class="bad">✗</span>') + '</div>';
      var v = root.querySelector('[data-v]');
      if (ok) { v.className = 'verdict v-good'; v.textContent = 'Klijent iz tx' + (sel + FIRST) + ' i 3 sažetka izračuna narančasti put; dobiveni korijen jednak je poznatom.'; }
      else { v.className = 'verdict v-bad'; v.textContent = 'Izmijenjena transakcija daje drukčiji put i drukčiji korijen: dokaz ne prolazi.'; }
      size();
    }
    function size() {
      var k = +root.querySelector('[data-k]').value, n = Math.pow(2, k);
      root.querySelector('[data-size]').innerHTML = 'n = ' + fmt(n) + ' transakcija<br>dokaz: <b>' + k + ' sažetaka</b> · 32 B = ' + fmt(32 * k) + ' B' +
        '<br><span class="muted">bez stabla: svih ' + fmt(n) + ' transakcija</span>';
    }
    root.querySelector('[data-k]').addEventListener('input', size);
    root.querySelector('[data-edit]').addEventListener('click', function () {
      txs[sel] = txs[sel] === TX[sel] ? txs[sel].replace(/^(\d+)/, function (m) { return String(+m * 10); }) : TX[sel];
      build(); render();
    });
    root.querySelector('[data-reset]').addEventListener('click', function () { reset(); render(); });
    reset(); render();
  }

  /* ---------- 5. Signatures and attacks ---------- */
  function wSig(root) {
    var subtle = window.crypto && window.crypto.subtle;
    root.innerHTML = '<div class="cl-sig"><div style="display:flex;flex-direction:column;gap:10px">' +
      '<div class="card keys"><div class="cap">Popis članova (javni ključevi)</div><div data-keys class="muted">generiram ključeve…</div></div>' +
      '<div class="acts">' +
      '<button class="go" data-a="sign">D potpiše „DA za tx1 · S7 · krug 3”</button>' +
      '<button class="atk" data-a="alter">Napadač zamijeni tx1 s tx2, potpis isti</button>' +
      '<button class="atk" data-a="forge">A potpiše svojim ključem „od D”</button>' +
      '<button class="atk" data-a="replay">Napadač ponovi staru poruku u krugu 5</button>' +
      '<button class="atk" data-a="equiv">D potpiše i „DA za tx2” u istom krugu</button>' +
      '<button data-a="clear">Isprazni</button></div></div>' +
      '<div><div class="row" style="margin-bottom:6px"><b>B prima glasove</b><span class="muted" data-cur></span><span class="muted" style="margin-left:auto" data-alg></span></div>' +
      '<div class="inbox" data-inbox><div class="verdict v-idle">Počnite s „D potpiše”.</div></div></div></div>';
    if (!subtle) { root.querySelector('[data-keys]').textContent = 'Preglednik ne nudi WebCrypto (stranica nije otvorena preko https ili localhost).'; return; }
    var alg, keys = {}, pubs = {}, round = 3, first = null, accepted = [];
    function algo() {
      return subtle.generateKey({ name: 'Ed25519' }, true, ['sign', 'verify']).then(function (k) { alg = { gen: { name: 'Ed25519' }, use: { name: 'Ed25519' }, label: 'Ed25519' }; return k; })
        .catch(function () { alg = { gen: { name: 'ECDSA', namedCurve: 'P-256' }, use: { name: 'ECDSA', hash: 'SHA-256' }, label: 'ECDSA P-256' }; return subtle.generateKey(alg.gen, true, ['sign', 'verify']); });
    }
    function gen(name) {
      var p = name === 'A' ? algo() : subtle.generateKey(alg.gen, true, ['sign', 'verify']);
      return p.then(function (k) { keys[name] = k; return subtle.exportKey('raw', k.publicKey); }).then(function (raw) { pubs[name] = hexOf(new Uint8Array(raw)); });
    }
    gen('A').then(function () { return Promise.all(['B', 'C', 'D'].map(gen)); }).then(function () {
      root.querySelector('[data-keys]').innerHTML = ['A', 'B', 'C', 'D'].map(function (n) { return '<div><b>' + n + '</b>' + dig(H(pubs[n])) + '</div>'; }).join('') +
        '<div class="muted" style="font-size:15px">prikazan je sažetak javnog ključa</div>';
      root.querySelector('[data-alg]').textContent = alg.label + ', WebCrypto';
      curr();
    });
    function curr() { root.querySelector('[data-cur]').textContent = '· trenutni krug: ' + round; }
    function sign(who, text) { return subtle.sign(alg.use, keys[who].privateKey, enc.encode(text)).then(function (s) { return new Uint8Array(s); }); }
    function deliver(m) {
      // B always verifies with the key from the membership list, never with a key the sender attaches.
      return subtle.verify(alg.use, keys[m.from].publicKey, m.sig, enc.encode(m.text)).then(function (ok) {
        // No toggle (lecturer, 2026-12-02): the replay button shows both outcomes, so m.check is false only there.
        var r = +m.text.match(/krug (\d+)/)[1], checkRound = m.check !== false;
        var rOk = r === round, lines = [], cls = 'acc', verdict;
        lines.push('potpis provjeren s pk<sub>' + m.from + '</sub> s popisa: ' + (ok ? '<span class="ok">✓</span>' : '<span class="bad">✗</span>'));
        lines.push('krug ' + r + (checkRound ? (rOk ? ' = trenutni <span class="ok">✓</span>' : ' ≠ trenutni ' + round + ' <span class="bad">✗</span>') : ' <span class="muted">(ne provjerava se)</span>'));
        var clash = accepted.filter(function (a) { return a.from === m.from && a.round === r && a.text !== m.text; })[0];
        if (!ok) { cls = 'rej'; verdict = '<span class="bad">odbačeno: potpis ne odgovara</span>'; }
        else if (checkRound && !rOk) { cls = 'rej'; verdict = '<span class="bad">odbačeno: poruka je iz drugog kruga</span>'; }
        else if (clash) { cls = 'eq'; verdict = '<span style="color:' + C.amber + ';font-weight:700">dokaz dvoličnosti: dva potpisana glasa od ' + m.from + ' za krug ' + r + '</span>'; }
        else if (accepted.some(function (a) { return a.text === m.text && a.sigHex === hexOf(m.sig); })) { cls = 'rej'; verdict = '<span class="bad">prihvaćeno opet: ista poruka broji se dvaput</span>'; }
        else { verdict = '<span class="ok">prihvaćeno</span>'; }
        if (ok && (!checkRound || rOk)) accepted.push({ from: m.from, round: r, text: m.text, sigHex: hexOf(m.sig) });
        var box = root.querySelector('[data-inbox]');
        if (box.querySelector('.verdict')) box.innerHTML = '';
        var d = document.createElement('div'); d.className = 'msg ' + cls;
        d.innerHTML = '<div class="row"><span class="t">' + sub(esc(m.text)) + '</span><span class="muted" style="margin-left:auto">od: ' + m.from + ' · σ ' + dig(hexOf(m.sig)) + '</span></div>' +
          '<div class="muted">' + sub(m.note) + '</div><div>' + lines.join(' · ') + '</div><div>' + verdict + '</div>';
        box.appendChild(d); box.scrollTop = box.scrollHeight;
      });
    }
    var T1 = 'DA za tx1 · S7 · krug 3', T2 = 'DA za tx2 · S7 · krug 3';
    var acts = {
      sign: function () { return sign('D', T1).then(function (s) { first = { from: 'D', text: T1, sig: s }; return deliver({ from: 'D', text: T1, sig: s, note: 'D potpisuje svojim privatnim ključem sk_D' }); }); },
      alter: function () { if (!first) return acts.sign(); return deliver({ from: 'D', text: T2, sig: first.sig, note: 'tekst izmijenjen nakon potpisivanja' }); },
      forge: function () { return sign('A', T2).then(function (s) { return deliver({ from: 'D', text: T2, sig: s, note: 'A nema sk_D, pa potpisuje s sk_A i tvrdi da je poruka od D' }); }); },
      replay: function () {
        var go = function () {
          round = 5; curr();
          return deliver({ from: 'D', text: first.text, sig: first.sig, check: false, note: 'ista poruka i isti potpis iz kruga 3, poslani ponovno; B ne provjerava krug' })
            .then(function () { return deliver({ from: 'D', text: first.text, sig: first.sig, note: 'ista poruka; B provjerava da glas navodi trenutni krug' }); });
        };
        return first ? go() : acts.sign().then(go);
      },
      equiv: function () {
        // Two contradictory votes from D for the current round, whatever round B is in.
        var t1 = 'DA za tx1 · S7 · krug ' + round, t2 = 'DA za tx2 · S7 · krug ' + round;
        var has = accepted.some(function (a) { return a.from === 'D' && a.round === round; });
        var pre = has ? Promise.resolve() : sign('D', t1).then(function (s) { return deliver({ from: 'D', text: t1, sig: s, note: 'D potpisuje glas za krug ' + round }); });
        return pre.then(function () { return sign('D', t2); }).then(function (s) { return deliver({ from: 'D', text: t2, sig: s, note: 'D sam potpisuje drugi, proturječan glas za isti krug' }); });
      },
      clear: function () { first = null; accepted = []; round = 3; curr(); root.querySelector('[data-inbox]').innerHTML = '<div class="verdict v-idle">Počnite s „D potpiše”.</div>'; }
    };
    Array.prototype.forEach.call(root.querySelectorAll('[data-a]'), function (b) {
      b.addEventListener('click', function () { if (alg && keys.D) acts[b.getAttribute('data-a')](); });
    });
  }

  /* ---------- 6. Two valid branches and a quorum ---------- */
  function wFork(root) {
    // Each member decides from the votes it has seen itself (lecturer check, 2026-11-27):
    //  step 1: each member provisionally takes the block it received first;
    //  step 2: known members, quorum 3 of 4; every member sees the same four votes;
    //  step 3: no membership list; the attacker creates 5 keys and sends each member 5 extra votes for the block that member
    //          already voted for, so different members see a "quorum" for different blocks.
    var B8a = { id: 'a', by: 'B', tx: 'tx1: 80 iz F na X', pay: 80 }, B8b = { id: 'b', by: 'C', tx: 'tx2: 60 iz F na Y', pay: 60 };
    var h7 = ORIG.slice(0, 3).reduce(function (prev, o) { return blockHash(o[0], prev, o[1]); }, GEN), Q = 3, FAKE = 5, M = ['A', 'B', 'C', 'D'];
    [B8a, B8b].forEach(function (b) { b.hash = blockHash('8' + b.id, h7, b.tx); });
    var first, phase;
    function reset() { first = { A: 'a', B: 'a', C: 'b', D: 'b' }; phase = 0; }
    root.innerHTML = '<div class="cl-fork"><div class="props">' +
      ['a', 'b'].map(function (k) {
        var b = k === 'a' ? B8a : B8b;
        return '<div class="card"><div class="row"><span class="tag t' + k + '">8' + k + '</span><b>predložio ' + b.by + '</b><span class="muted" style="margin-left:auto">h = ' + dig(b.hash) + '</span></div>' +
          '<div style="margin-top:4px">' + sub(b.tx) + ' · prethodni ' + dig(h7) + ' <span class="ok">✓</span> · potpis ' + b.by + ' <span class="ok">✓</span></div></div>';
      }).join('') + '</div>' +
      '<div class="mem"></div>' +
      '<div class="row" style="margin-top:10px"><button class="go" data-s="1">1. Dostavi oba bloka</button><button class="go" data-s="2">2. Poznati članovi: kvorum 3 od 4</button>' +
      '<button class="atk" data-s="3">3. Otvorena mreža: napadač stvori ključeve</button><button data-s="0">Vrati</button></div>' +
      '<div class="muted" style="font-size:18px;margin-top:4px">Klik na člana mijenja koji je blok prvi primio i za koji glasa.</div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-v></div></div>';
    var mem = root.querySelector('.mem');
    function honest() { var v = { a: 0, b: 0 }; M.forEach(function (m) { v[first[m]]++; }); return v; }
    function seen(m) { var v = honest(); if (phase === 3) v[first[m]] += FAKE; return v; }
    function decision(m) {
      if (phase === 1) return first[m];
      if (phase < 2) return null;
      var v = seen(m);
      if (v.a >= Q && v.b >= Q) return 'both';
      return v.a >= Q ? 'a' : v.b >= Q ? 'b' : null;
    }
    function render() {
      mem.innerHTML = M.map(function (m) {
        var k = decision(m), b = k === 'a' ? B8a : k === 'b' ? B8b : null, v = seen(m), body;
        var head = phase === 1 ? 'prvi primio 8' + first[m] : phase >= 2 ? 'glasa za 8' + first[m] : '';
        var votes = phase >= 2 ? '<div style="font-size:18px">vidi glasove: 8a <b>' + v.a + '</b> · 8b <b>' + v.b + '</b>' +
          (phase === 3 ? ' <span class="bad">(+' + FAKE + ' lažnih)</span>' : '') + '</div>' : '';
        if (b) body = '<div>' + (phase === 1 ? 'vrh' : 'odluka') + ': <span class="tag t' + k + '">8' + k + '</span> ' + dig(b.hash) + '</div>' +
          '<div>fond: 100 − ' + b.pay + ' = <b>' + (100 - b.pay) + '</b></div>' + votes;
        else if (k === 'both') body = '<div class="bad">vidi kvorum za obje grane</div>' + votes;
        else body = '<div class="muted">vrh: blok 7 ' + dig(h7) + '</div><div>' + (phase >= 2 ? '<span style="color:#9a5c0c;font-weight:700">nema kvoruma: čeka novi krug</span>' : 'fond: 100') + '</div>' + votes;
        return '<div class="m ' + (b ? k : '') + '" data-m="' + m + '"><h4>' + m + '<span class="muted" style="font-size:17px;font-weight:400">' + head + '</span></h4>' + body + '</div>';
      }).join('');
      Array.prototype.forEach.call(mem.querySelectorAll('.m'), function (d) {
        d.addEventListener('click', function () { var m = d.getAttribute('data-m'); first[m] = first[m] === 'a' ? 'b' : 'a'; if (!phase) phase = 1; render(); });
      });
      var el = root.querySelector('[data-v]'), h = honest(), dec = M.map(decision);
      var got = function (x) { var l = M.filter(function (m, i) { return dec[i] === x; }); return l.length < 2 ? l.join('') + (l.length ? ' odlučuje' : '') : l.slice(0, -1).join(', ') + ' i ' + l[l.length - 1] + ' odlučuju'; };
      if (!phase) { el.className = 'verdict v-idle'; el.textContent = 'Sva četiri člana imaju istu povijest do bloka 7. B i C istodobno predlažu blok 8.'; }
      else if (phase === 1) {
        var split = M.some(function (m) { return first[m] !== first.A; });
        el.className = split ? 'verdict v-bad' : 'verdict v-good';
        el.textContent = split ? 'Replike se razlikuju, a svaka provjera prolazi: sažeci i potpisi ne mogu reći koja je grana prava.' : 'Svi su prvo primili isti blok; drugi bi i dalje bio jednako valjan.';
      } else if (phase === 2) {
        var w = dec[0];
        if (w === 'a' || w === 'b') { el.className = 'verdict v-good'; el.textContent = 'Glasovi 8a ' + h.a + ', 8b ' + h.b + '. Svi vide iste glasove; kvorum 3 od 4 bira 8' + w + '. Dva kvoruma ne mogu nastati (predavanje 02).'; }
        else { el.className = 'verdict v-warn'; el.textContent = 'Glasovi 8a ' + h.a + ', 8b ' + h.b + '. Nijedan blok nema kvorum: čeka se novi krug, ali ne nastaju dvije odluke.'; }
      } else {
        var A = got('a'), Bs = got('b');
        if (A && Bs) { el.className = 'verdict v-bad'; el.textContent = 'Napadač svakom članu pošalje ' + FAKE + ' lažnih glasova za blok za koji taj član glasa. ' + A + ' 8a, ' + Bs + ' 8b: bez popisa članova kvorum ne sprječava dvije odluke (predavanje 04).'; }
        else if (h.a && h.b) {
          var both = M.filter(function (m, i) { return dec[i] === 'both'; });
          el.className = 'verdict v-bad'; el.textContent = both.join(', ') + ' vidi kvorum za obje grane, a ostali samo za 8' + (A ? 'a' : 'b') + ': bez popisa članova kvorum više ne određuje jednu odluku (predavanje 04).';
        }
        else { el.className = 'verdict v-warn'; el.textContent = 'Svi glasaju za isti blok, pa lažni glasovi ne razdvajaju članove. Klikom razdvojite članove (npr. 2 : 2).'; }
      }
    }
    Array.prototype.forEach.call(root.querySelectorAll('[data-s]'), function (b) {
      b.addEventListener('click', function () {
        var s = +b.getAttribute('data-s');
        if (s === 0) reset(); else phase = s;
        render();
      });
    });
    reset(); render();
  }

  var WIDGETS = { hash: wHash, birthday: wBirthday, chain: wChain, merkle: wMerkle, sig: wSig, fork: wFork };
  function init() {
    injectCss();
    Array.prototype.forEach.call(document.querySelectorAll('.cl[data-w]'), function (el) {
      if (el.__clDone) return; el.__clDone = true;
      var f = WIDGETS[el.getAttribute('data-w')];
      if (f) f(el);
    });
  }
  window.__cryptoLabSha256 = function (s) { return H(s); };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
