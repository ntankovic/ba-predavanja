/* Interactive simulations for lecture 05.
 * Embedded as <div class="cl" data-w="state|evm|block|fee"></div>.
 * SHA-256 and the shared look are copied from lecture 04 (bitcoin-lab.js). The state digest is SHA-256 of the
 * whole simulated state; Ethereum itself uses a Merkle Patricia trie with Keccak-256 (Yellow Paper, §4.1).
 * Gas: EIP-2929 (cold/warm access), EIP-2200 (SSTORE), EIP-1559 (base fee), ethereum/execution-specs vm/gas.py.
 */
(function () {
  'use strict';
  if (typeof window !== 'undefined') { if (window.__ethereumLab) return; window.__ethereumLab = true; }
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
  function dig(hex) { return '<span class="cl-dig"><i style="background:' + colourOf(hex) + '"></i>' + short(hex) + '</span>'; }
  function fmt(n) { return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' '); }
  function sub(s) { return s.replace(/\b(tx)(\d+)\b/g, '$1<sub>$2</sub>'); }
  // Amounts are kept in gwei (1 ETH = 10^9 gwei) so arithmetic stays exact.
  var GWEI = 1e9;
  function eth(g) { var s = (g / GWEI).toFixed(6).replace(/0+$/, '').replace(/\.$/, ''); return s.replace('.', ',') + ' ETH'; }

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
    /* evm */
    '.cl-evm{display:grid;grid-template-columns:600px 1fr 220px;gap:10px}' +
    '.cl-evm .prog{font-family:Menlo,Consolas,monospace;font-size:14px;line-height:1.38;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:repeat(18,auto);grid-auto-flow:column;column-gap:12px}' +
    '.cl-evm .prog div{padding:0 6px;border-radius:5px;white-space:nowrap;display:flex;justify-content:space-between}' +
    '.cl-evm .prog div.cur{background:' + C.blue + ';color:#fff}.cl-evm .prog div.done{color:' + C.muted + '}' +
    '.cl-evm .prog div i{font-style:normal;opacity:.75}' +
    '.cl-evm .stack div{font-family:Menlo,Consolas,monospace;font-size:16px;padding:3px 10px;margin:3px 0;border-radius:7px;background:#fff;border:1.5px solid #c6dbe8}' +
    '.cl-evm .stack div:first-child{border-color:' + C.blue + '}' +
    '.cl-evm .gasbar{height:16px;border-radius:8px;background:#e8eef2;overflow:hidden;margin:4px 0}' +
    '.cl-evm .gasbar b{display:block;height:100%;background:' + C.amber + '}' +
    '.cl .kv{display:flex;justify-content:space-between;font-size:18px;margin:2px 0}' +
    /* block */
    '.cl-blk{display:grid;grid-template-columns:1fr 1fr 300px;gap:12px}' +
    '.cl .rc{font-size:19px}.cl .rc .kv{font-size:19px}' +
    '.cl .st1{color:' + C.green + ';font-weight:700}.cl .st0{color:' + C.red + ';font-weight:700}' +
    /* base fee */
    '.cl-fee svg{width:100%;height:auto;background:#fff;border:1px solid ' + C.line + ';border-radius:12px}' +
    '.cl input[type=range]{width:200px}' +
    '';

  function injectCss() {
    if (document.getElementById('el-css')) return;
    var st = document.createElement('style'); st.id = 'el-css'; st.textContent = CSS; document.head.appendChild(st);
  }
  function el(root, s) { return root.querySelector(s); }

  /* ---------- gas constants (EIP-2929, EIP-2200, EIP-1559; execution-specs gas.py) ---------- */
  var G = { tx: 21000, cdNonZero: 16, cdZero: 4, verylow: 3, base: 2, high: 10, jumpdest: 1, coldSload: 2100, warm: 100,
            sset: 20000, sreset: 2900, log: 375, logTopic: 375, logByte: 8, mem: 3 };
  // Calldata of isplati(primatelj, iznos): 4-byte selector, 32-byte address word (12 zero bytes), 32-byte amount (31 zero bytes).
  function calldataGas(iznos) {
    var nz = 4 + 20 + (iznos > 255 ? 2 : 1), z = 68 - nz;
    return nz * G.cdNonZero + z * G.cdZero;
  }

  /* The contract function isplati(primatelj, iznos) as EVM instructions.
   * Simplified: no function dispatch, and the storage key of primljeno[primatelj] is the address itself
   * (Solidity would hash it with KECCAK256). Gas follows the real schedule for each opcode. */
  var ODBIJ = 32;
  var PROG = [
    ['PUSH1', '0x24', 'položaj iznosa'], ['CALLDATALOAD', '', 'iznos'], ['PUSH1', '0x00', 'ključ: saldo'], ['SLOAD', '', 'saldo'],
    ['DUP1', '', 'kopija salda'], ['DUP3', '', 'kopija iznosa'], ['GT', '', 'iznos > saldo?'], ['PUSH1', 'odbij', 'cilj skoka'], ['JUMPI', '', 'ako da: odbij'],
    ['SUB', '', 'saldo − iznos'], ['PUSH1', '0x00', 'ključ: saldo'], ['SSTORE', '', 'zapiši novi saldo'],
    ['PUSH1', '0x04', 'položaj primatelja'], ['CALLDATALOAD', '', 'primatelj'], ['DUP1', '', 'kopija'], ['SLOAD', '', 'primljeno'],
    ['PUSH1', '0x24', ''], ['CALLDATALOAD', '', 'iznos'], ['ADD', '', 'primljeno + iznos'], ['SWAP1', '', 'ključ na vrh'], ['SSTORE', '', 'zapiši primljeno'],
    ['PUSH1', '0x24', ''], ['CALLDATALOAD', '', 'iznos'], ['PUSH1', '0x00', ''], ['MSTORE', '', 'iznos u memoriju'],
    ['PUSH1', '0x04', ''], ['CALLDATALOAD', '', 'tema: primatelj'], ['PUSH32', 'Isplata', 'tema: vrsta'],
    ['PUSH1', '0x20', 'duljina 32 B'], ['PUSH1', '0x00', 'položaj 0'], ['LOG2', '', 'događaj Isplata'], ['STOP', '', 'uspjeh'],
    ['JUMPDEST', '', 'odbij:'], ['PUSH1', '0x00', ''], ['PUSH1', '0x00', ''], ['REVERT', '', 'poništi']
  ];

  // One EVM run. storage: {saldo, X, Y}; returns a stepper whose state is inspectable after each step.
  function Run(storage, primatelj, iznos, gasLimit) {
    var r = { pc: 0, stack: [], mem: null, warm: {}, orig: JSON.parse(JSON.stringify(storage)), store: JSON.parse(JSON.stringify(storage)),
              logs: [], intrinsic: G.tx + calldataGas(iznos), status: null, why: '', last: '' };
    r.gasLimit = gasLimit; r.gas = gasLimit - r.intrinsic; r.used = r.intrinsic;
    if (r.gas < 0) { r.status = 'invalid'; r.why = 'ograničenje gasa manje je od osnovnog troška'; return r; }
    function key(k) { return k === 0 ? 'saldo' : k; }
    function cd(off) { return off === 0x04 ? primatelj : iznos; }
    function cost(op) {
      if (op === 'SLOAD') { var k = key(r.stack[r.stack.length - 1]); return r.warm[k] ? G.warm : G.coldSload; }
      if (op === 'SSTORE') {
        var k2 = key(r.stack[r.stack.length - 1]), v = r.stack[r.stack.length - 2], cur = r.store[k2] || 0, o = r.orig[k2] || 0;
        var c = (r.warm[k2] ? 0 : G.coldSload) + (v === cur || o !== cur ? G.warm : o === 0 ? G.sset : G.sreset);
        return c;
      }
      if (op === 'JUMPI') return G.high;
      if (op === 'JUMPDEST') return G.jumpdest;
      if (op === 'MSTORE') return G.verylow + (r.mem === null ? G.mem : 0);
      if (op === 'LOG2') return G.log + 2 * G.logTopic + 32 * G.logByte;
      if (op === 'STOP' || op === 'REVERT') return 0;
      return G.verylow;
    }
    r.step = function () {
      if (r.status) return;
      var ins = PROG[r.pc], op = ins[0], c = cost(op);
      if (op === 'SSTORE' && r.gas <= 2300) c = Infinity; // EIP-2200 sentry
      if (c > r.gas) { r.status = 'oog'; r.why = op + ' traži ' + fmt(c === Infinity ? 2301 : c) + ' gasa, a preostalo je ' + fmt(r.gas); r.used = r.gasLimit; r.store = JSON.parse(JSON.stringify(r.orig)); r.logs = []; r.last = op; return; }
      r.gas -= c; r.used += c; r.last = op + ' · ' + fmt(c) + ' gasa';
      var s = r.stack, a, b, next = r.pc + 1;
      switch (op) {
        case 'PUSH1': s.push(ins[1] === 'odbij' ? 'odbij' : parseInt(ins[1], 16)); break;
        case 'PUSH32': s.push('Isplata'); break;
        case 'CALLDATALOAD': s.push(cd(s.pop())); break;
        case 'SLOAD': a = key(s.pop()); r.warm[a] = true; s.push(r.store[a] || 0); break;
        case 'SSTORE': a = key(s.pop()); b = s.pop(); r.warm[a] = true; r.store[a] = b; break;
        case 'DUP1': s.push(s[s.length - 1]); break;
        case 'DUP3': s.push(s[s.length - 3]); break;
        case 'SWAP1': a = s.pop(); b = s.pop(); s.push(a); s.push(b); break;
        case 'GT': a = s.pop(); b = s.pop(); s.push(a > b ? 1 : 0); break;
        case 'SUB': a = s.pop(); b = s.pop(); s.push(a - b); break;
        case 'ADD': a = s.pop(); b = s.pop(); s.push(a + b); break;
        case 'JUMPI': a = s.pop(); b = s.pop(); if (b) next = ODBIJ; break;
        case 'MSTORE': a = s.pop(); b = s.pop(); r.mem = b; break;
        case 'LOG2': s.pop(); s.pop(); a = s.pop(); b = s.pop(); r.logs.push({ t1: a, t2: b, data: r.mem }); break;
        case 'JUMPDEST': break;
        case 'STOP': r.status = 'ok'; break;
        case 'REVERT': s.pop(); s.pop(); r.status = 'revert'; r.why = 'iznos je veći od salda'; r.store = JSON.parse(JSON.stringify(r.orig)); r.logs = []; break;
      }
      r.pc = next;
    };
    r.finish = function () { var n = 0; while (!r.status && n++ < 200) r.step(); return r; };
    return r;
  }
  function word(v) { return typeof v === 'number' ? String(v) : v; }

  /* ---------- 1. World state, nonce and APPLY(S, tx) ---------- */
  function wState(root) {
    var PRICE = 10, FEE = G.tx * PRICE; // 10 gwei per gas for a plain transfer: 21 000 gas
    var S, last, applied, changed;
    function reset() {
      S = { A: { nonce: 0, bal: 1 * GWEI }, B: { nonce: 0, bal: 0.5 * GWEI },
            'Budžet': { nonce: 1, bal: 0, code: H('kod ugovora Budžet'), store: { saldo: 100, X: 0, Y: 0 } } };
      last = null; applied = []; changed = {};
    }
    root.innerHTML = '<div style="display:grid;grid-template-columns:1fr 360px;gap:14px">' +
      '<div class="card"><div class="cap">Svjetsko stanje</div><table class="t"><thead><tr><th>adresa</th><th>nonce</th><th>saldo</th><th>kod</th><th>pohrana</th></tr></thead><tbody data-s></tbody></table>' +
      '<div class="kv" style="margin-top:8px"><span class="muted">sažetak stanja</span><span data-root></span></div></div>' +
      '<div class="card"><div class="cap">Nova transakcija (prijenos ETH)</div>' +
      '<div class="row" style="margin:6px 0"><label>od <select data-from><option>A</option><option>B</option></select></label><label>za <select data-to><option>B</option><option>A</option><option>Budžet</option></select></label></div>' +
      '<div class="row" style="margin:6px 0"><label>vrijednost <select data-val><option value="0.1">0,1 ETH</option><option value="0.3">0,3 ETH</option><option value="2">2 ETH</option></select></label><label>nonce <input type="number" min="0" value="0" data-nonce></label></div>' +
      '<div class="muted" style="font-size:16px">naknada: 21 000 gasa × 10 gwei = 0,00021 ETH</div>' +
      '<div class="row" style="margin-top:8px"><button class="go" data-a="send">Potpiši i pošalji</button><button class="atk" data-a="replay">Ponovi zadnju</button><button data-a="reset">Vrati</button></div>' +
      '<div class="muted" style="font-size:16px;margin-top:8px" data-log></div></div></div>' +
      '<div class="verdict v-idle" style="margin-top:10px" data-v></div>';
    function sync() { el(root, '[data-nonce]').value = S[el(root, '[data-from]').value].nonce; }
    function apply(tx) {
      var s = S[tx.from];
      if (tx.nonce !== s.nonce) return 'nonce ' + tx.nonce + ' ne odgovara stanju (račun ' + tx.from + ' očekuje ' + s.nonce + ')' + (tx.nonce < s.nonce ? ': transakcija je već izvršena' : '');
      if (tx.from === tx.to) return 'pošiljatelj i primatelj su isti račun (u simulaciji zabranjeno)';
      if (s.bal < tx.value + FEE) return 'saldo ' + eth(s.bal) + ' nije dovoljan za vrijednost i naknadu';
      changed = {};
      s.nonce++; s.bal -= tx.value + FEE; S[tx.to].bal += tx.value;
      changed[tx.from + 'nonce'] = changed[tx.from + 'bal'] = changed[tx.to + 'bal'] = true;
      return null;
    }
    function submit(tx) {
      var before = root_();
      var err = apply(tx), v = el(root, '[data-v]');
      if (err) { v.className = 'verdict v-bad'; v.innerHTML = 'APPLY(S, tx) → GREŠKA: ' + err + '. Stanje se ne mijenja.'; changed = {}; }
      else {
        applied.push(tx); last = tx;
        v.className = 'verdict v-good';
        v.innerHTML = 'APPLY(S, tx) → S′: ' + tx.from + ' šalje ' + eth(tx.value) + ' računu ' + tx.to + ', nonce računa ' + tx.from + ' raste na ' + S[tx.from].nonce + '. Sažetak stanja ' + short(before) + ' → ' + short(root_()) + '.';
      }
      render(); if (!err) sync();
    }
    function root_() { return H(JSON.stringify(S)); }
    function render() {
      el(root, '[data-s]').innerHTML = Object.keys(S).map(function (k) {
        var a = S[k], c = function (f) { return changed[k + f] ? ' class="chg"' : ''; };
        return '<tr><td><span class="acc">' + k + '</span></td><td' + c('nonce') + '>' + a.nonce + '</td><td' + c('bal') + '>' + eth(a.bal) + '</td><td>' + (a.code ? dig(a.code) : '<span class="muted">—</span>') + '</td><td>' +
          (a.store ? Object.keys(a.store).map(function (x) { return x + ': ' + a.store[x]; }).join(', ') : '<span class="muted">—</span>') + '</td></tr>';
      }).join('');
      el(root, '[data-root]').innerHTML = dig(root_());
      el(root, '[data-log]').innerHTML = applied.length ? 'izvršeno: ' + applied.map(function (t) { return t.from + '→' + t.to + ' (nonce ' + t.nonce + ')'; }).join(', ') : 'još nema izvršenih transakcija';
      if (!applied.length && !el(root, '[data-v]').textContent) { var v = el(root, '[data-v]'); v.className = 'verdict v-idle'; v.textContent = 'Pošaljite prijenos, zatim ponovite istu potpisanu transakciju ili promijenite nonce.'; }
    }
    root.addEventListener('click', function (e) {
      var a = e.target.getAttribute && e.target.getAttribute('data-a'); if (!a) return;
      if (a === 'reset') { reset(); el(root, '[data-v]').textContent = ''; render(); sync(); }
      if (a === 'send') submit({ from: el(root, '[data-from]').value, to: el(root, '[data-to]').value, value: Math.round(+el(root, '[data-val]').value * GWEI), nonce: +el(root, '[data-nonce]').value });
      if (a === 'replay') {
        if (!last) { var v = el(root, '[data-v]'); v.className = 'verdict v-idle'; v.textContent = 'Još nema transakcije koju bi napadač mogao ponoviti.'; return; }
        submit(last);
      }
    });
    el(root, '[data-from]').addEventListener('change', sync);
    reset(); render(); sync();
  }

  /* ---------- 2. EVM step by step: isplati(primatelj, iznos) ---------- */
  function wEvm(root) {
    root.innerHTML = '<div class="row" style="margin-bottom:8px">' +
      '<label>saldo prije <select data-s><option value="100">100</option><option value="20">20</option></select></label>' +
      '<label>poziv: isplati(<select data-p><option>X</option><option>Y</option></select>, <select data-i><option>80</option><option>60</option><option>20</option></select>)</label>' +
      '<label>ograničenje gasa <select data-g><option value="60000">60 000</option><option value="40000">40 000</option><option value="30000">30 000</option></select></label>' +
      '<span style="flex:1"></span><button data-a="step">Korak</button><button class="go" data-a="run">Izvrši do kraja</button><button data-a="reset">Vrati</button></div>' +
      '<div class="cl-evm"><div class="card prog" data-prog></div>' +
      '<div><div class="card"><div class="cap">Stog (vrh gore)</div><div class="stack" data-stack></div></div>' +
      '<div class="card" style="margin-top:10px"><div class="cap">Pohrana ugovora</div><div data-store></div><div class="cap" style="margin-top:8px">Memorija · događaji</div><div data-mem></div></div></div>' +
      '<div class="card"><div class="cap">Gas</div><div class="kv"><span>ograničenje</span><b data-gl></b></div><div class="kv"><span>osnovni trošak</span><b data-gi></b></div>' +
      '<div class="kv"><span>izvršavanje</span><b data-ge></b></div><div class="gasbar"><b data-gb></b></div><div class="kv"><span>preostalo</span><b data-gr></b></div>' +
      '<div class="muted" style="font-size:16px;margin-top:6px" data-last></div></div></div>' +
      '<div class="verdict v-idle" style="margin-top:10px" data-v></div>';
    var r;
    function reset() {
      r = Run({ saldo: +el(root, '[data-s]').value, X: 0, Y: 0 }, el(root, '[data-p]').value, +el(root, '[data-i]').value, +el(root, '[data-g]').value);
      render();
    }
    function render() {
      el(root, '[data-prog]').innerHTML = PROG.map(function (ins, i) {
        return '<div class="' + (i === r.pc && !r.status ? 'cur' : i < r.pc ? 'done' : '') + '"><span>' + ins[0] + (ins[1] ? ' ' + ins[1] : '') + '</span><i>' + ins[2] + '</i></div>';
      }).join('');
      var st = r.stack.slice().reverse();
      el(root, '[data-stack]').innerHTML = st.length ? st.map(function (v) { return '<div>' + word(v) + '</div>'; }).join('') : '<span class="muted">prazan</span>';
      el(root, '[data-store]').innerHTML = ['saldo', 'X', 'Y'].map(function (k) {
        var ch = (r.store[k] || 0) !== (r.orig[k] || 0);
        return '<div class="kv"><span>' + (k === 'saldo' ? 'saldo' : 'primljeno[' + k + ']') + (r.warm[k] ? ' <span class="muted" style="font-size:14px">(topao)</span>' : '') + '</span><b' + (ch ? ' class="chg"' : '') + '>' + (r.store[k] || 0) + '</b></div>';
      }).join('');
      el(root, '[data-mem]').innerHTML = (r.mem === null ? '<span class="muted">memorija prazna</span>' : 'memorija[0] = ' + r.mem) + '<br>' +
        (r.logs.length ? r.logs.map(function (l) { return '<b>Isplata</b>(' + l.t2 + ', ' + l.data + ')'; }).join('') : '<span class="muted">nema događaja</span>');
      var exec = r.used - r.intrinsic;
      el(root, '[data-gl]').textContent = fmt(r.gasLimit); el(root, '[data-gi]').textContent = fmt(Math.min(r.intrinsic, r.gasLimit));
      el(root, '[data-ge]').textContent = fmt(exec); el(root, '[data-gr]').textContent = fmt(r.gasLimit - r.used);
      el(root, '[data-gb]').style.width = (100 * r.used / r.gasLimit) + '%';
      el(root, '[data-last]').textContent = r.last ? 'zadnja: ' + r.last : 'osnovni trošak: 21 000 + podaci poziva ' + fmt(r.intrinsic - G.tx);
      var v = el(root, '[data-v]');
      if (r.status === 'ok') { v.className = 'verdict v-good'; v.textContent = 'Uspjeh (status 1): utrošeno ' + fmt(r.used) + ' gasa; neiskorištenih ' + fmt(r.gasLimit - r.used) + ' ne plaća se. Promjene pohrane i događaj ostaju.'; }
      else if (r.status === 'revert') { v.className = 'verdict v-bad'; v.textContent = 'REVERT (status 0): ' + r.why + '. Pohrana se vraća na prethodne vrijednosti; plaća se ' + fmt(r.used) + ' utrošenog gasa, ostatak se vraća.'; }
      else if (r.status === 'oog') { v.className = 'verdict v-bad'; v.textContent = 'Nestanak gasa (status 0): ' + r.why + '. Pohrana se vraća, a plaća se cijelo ograničenje: ' + fmt(r.gasLimit) + ' gasa.'; }
      else if (r.status === 'invalid') { v.className = 'verdict v-bad'; v.textContent = 'Transakcija je nevaljana: ' + r.why + '.'; }
      else { v.className = 'verdict v-idle'; v.textContent = 'Izvršavajte instrukciju po instrukciju i pratite stog, pohranu i gas.'; }
    }
    root.addEventListener('click', function (e) {
      var a = e.target.getAttribute && e.target.getAttribute('data-a'); if (!a) return;
      if (a === 'reset') reset();
      if (a === 'step') { r.step(); render(); }
      if (a === 'run') { r.finish(); render(); }
    });
    ['[data-s]', '[data-p]', '[data-i]', '[data-g]'].forEach(function (k) { el(root, k).addEventListener('change', reset); });
    reset();
  }

  /* ---------- 3. A block with two payouts: order, receipts, fees ---------- */
  function wBlock(root) {
    var BASE = 10, TIP = 1; // gwei per gas
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><span>redoslijed u bloku:</span><button data-a="o12" class="on">tx<sub>1</sub>, tx<sub>2</sub></button><button data-a="o21">tx<sub>2</sub>, tx<sub>1</sub></button>' +
      '<label style="margin-left:14px">ograničenje gasa za tx<sub>1</sub> <select data-g1><option value="60000">60 000</option><option value="40000">40 000</option></select></label>' +
      '<span class="muted" style="font-size:16px;margin-left:10px">osnovna naknada 10 gwei, prioritet 1 gwei</span></div>' +
      '<div class="cl-blk"><div class="card rc" data-r0></div><div class="card rc" data-r1></div><div class="card"><div class="cap">Stanje nakon bloka</div><div data-after></div></div></div>' +
      '<div class="verdict v-idle" style="margin-top:10px" data-v></div>';
    var order = ['tx1', 'tx2'];
    var TX = { tx1: { id: 'tx1', from: 'A', p: 'X', i: 80 }, tx2: { id: 'tx2', from: 'B', p: 'Y', i: 60 } };
    function run() {
      TX.tx1.g = +el(root, '[data-g1]').value; TX.tx2.g = 60000;
      var store = { saldo: 100, X: 0, Y: 0 }, acc = { A: { nonce: 0, bal: 0 }, B: { nonce: 0, bal: 0 } }, burned = 0, tips = 0, cum = 0, out = [];
      order.forEach(function (id, n) {
        var t = TX[id], r = Run(store, t.p, t.i, t.g).finish();
        store = r.store; cum += r.used;
        acc[t.from].nonce++; acc[t.from].bal -= r.used * (BASE + TIP); burned += r.used * BASE; tips += r.used * TIP;
        out.push({ t: t, r: r, cum: cum });
      });
      out.forEach(function (o, n) {
        var r = o.r, t = o.t;
        el(root, '[data-r' + n + ']').innerHTML = '<div class="cap">' + (n + 1) + '. ' + sub(t.id) + ' · ' + t.from + ' poziva isplati(' + t.p + ', ' + t.i + ')</div>' +
          '<div class="kv"><span>status</span><span class="st' + (r.status === 'ok' ? 1 : 0) + '">' + (r.status === 'ok' ? '1 (uspjeh)' : r.status === 'revert' ? '0 (REVERT)' : '0 (nestanak gasa)') + '</span></div>' +
          '<div class="kv"><span>ograničenje / utrošeno</span><b>' + fmt(t.g) + ' / ' + fmt(r.used) + '</b></div>' +
          '<div class="kv"><span>kumulativno u bloku</span><b>' + fmt(o.cum) + '</b></div>' +
          '<div class="kv"><span>naknada (11 gwei/gas)</span><b>' + eth(r.used * (BASE + TIP)) + '</b></div>' +
          '<div class="kv"><span>događaji</span><b>' + (r.logs.length ? 'Isplata(' + r.logs[0].t2 + ', ' + r.logs[0].data + ')' : '—') + '</b></div>' +
          '<div class="kv"><span>nonce ' + t.from + '</span><b>0 → 1</b></div>';
      });
      el(root, '[data-after]').innerHTML = '<div class="kv"><span>saldo</span><b class="chg">' + store.saldo + '</b></div><div class="kv"><span>primljeno[X]</span><b>' + store.X + '</b></div><div class="kv"><span>primljeno[Y]</span><b>' + store.Y + '</b></div>' +
        '<div class="kv" style="margin-top:6px"><span>spaljeno</span><b>' + eth(burned) + '</b></div><div class="kv"><span>predlagatelju</span><b>' + eth(tips) + '</b></div>';
      var ok = out.filter(function (o) { return o.r.status === 'ok'; }).map(function (o) { return sub(o.t.id); });
      var v = el(root, '[data-v]');
      v.className = 'verdict ' + (ok.length ? 'v-good' : 'v-warn');
      v.innerHTML = (ok.length ? 'Uspjela je ' + ok.join(', ') + '; ' : 'Nijedna isplata nije uspjela; ') + 'obje transakcije su u bloku, obje povećavaju nonce i obje plaćaju utrošeni gas. Ishod određuje redoslijed, a redoslijed određuje blok.';
    }
    root.addEventListener('click', function (e) {
      var btn = e.target.closest && e.target.closest('[data-a]'), a = btn && btn.getAttribute('data-a'); if (!a) return;
      order = a === 'o12' ? ['tx1', 'tx2'] : ['tx2', 'tx1'];
      el(root, '[data-a=o12]').className = a === 'o12' ? 'on' : ''; el(root, '[data-a=o21]').className = a === 'o21' ? 'on' : '';
      run();
    });
    el(root, '[data-g1]').addEventListener('change', run);
    run();
  }

  /* ---------- 4. EIP-1559 base fee: at most ±12.5 % per block ---------- */
  function wFee(root) {
    root.innerHTML = '<div class="cl-fee"><div class="row" style="margin-bottom:8px"><label>iskorištenost bloka <input type="range" min="0" max="100" value="50" data-u> <b data-uv></b></label>' +
      '<span class="muted" style="font-size:16px">cilj = 50 % ograničenja</span><span style="flex:1"></span>' +
      '<button data-a="one">Sljedeći blok</button><button class="go" data-a="ten">10 blokova</button><button data-a="reset">Vrati</button></div>' +
      '<svg viewBox="0 0 1000 300" data-svg></svg>' +
      '<div class="row" style="margin-top:8px;gap:24px"><span>osnovna naknada: <b data-bf></b></span><span>promjena: <b data-d></b></span><span>spaljeno ukupno: <b data-burn></b></span></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-v></div></div>';
    var LIMIT = 30e6, hist, burned;
    function reset() { hist = [{ bf: 10, u: 0.5 }]; burned = 0; render(); }
    function next() {
      var u = +el(root, '[data-u]').value / 100, last = hist[hist.length - 1];
      var bf = last.bf * (1 + (u - 0.5) / 0.5 / 8);
      burned += u * LIMIT * last.bf;
      hist.push({ bf: bf, u: u });
      if (hist.length > 41) hist.shift();
    }
    function render() {
      el(root, '[data-uv]').textContent = el(root, '[data-u]').value + ' %';
      var max = Math.max.apply(null, hist.map(function (h) { return h.bf; }).concat([20])), s = '';
      s += '<line x1="50" y1="260" x2="980" y2="260" stroke="#b3c4d0"/>';
      for (var g = 0; g <= 4; g++) { var gy = 260 - g * 55; s += '<line x1="50" y1="' + gy + '" x2="980" y2="' + gy + '" stroke="#edf2f5"/><text x="44" y="' + (gy + 5) + '" text-anchor="end" font-size="14" fill="#5d7282">' + (max * g / 4).toFixed(1).replace('.', ',') + '</text>'; }
      var pts = hist.map(function (h, i) { return [60 + i * 22.5, 260 - 220 * h.bf / max]; });
      hist.forEach(function (h, i) { if (!i) return; var x = 60 + i * 22.5; s += '<rect x="' + (x - 7) + '" y="' + (260 - 50 * h.u) + '" width="14" height="' + (50 * h.u) + '" fill="' + (h.u > 0.5 ? '#f3c58a' : '#bcd9ea') + '"/>'; });
      s += '<polyline fill="none" stroke="#1585b4" stroke-width="3" points="' + pts.map(function (p) { return p.join(','); }).join(' ') + '"/>';
      pts.forEach(function (p) { s += '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="4" fill="#1585b4"/>'; });
      s += '<text x="60" y="22" font-size="15" fill="#5d7282">osnovna naknada (gwei po jedinici gasa) · stupci: iskorištenost bloka</text>';
      el(root, '[data-svg]').innerHTML = s;
      var cur = hist[hist.length - 1], prev = hist[hist.length - 2];
      el(root, '[data-bf]').textContent = cur.bf.toFixed(2).replace('.', ',') + ' gwei';
      el(root, '[data-d]').textContent = prev ? ((cur.bf / prev.bf - 1) * 100).toFixed(1).replace('.', ',') + ' %' : '—';
      el(root, '[data-burn]').textContent = eth(burned);
      var v = el(root, '[data-v]'), u = +el(root, '[data-u]').value;
      v.className = 'verdict ' + (u > 50 ? 'v-warn' : u < 50 ? 'v-good' : 'v-idle');
      v.textContent = u > 50 ? 'Blokovi su iznad cilja: osnovna naknada raste, najviše 12,5 % po bloku, dok potražnja ne padne.' : u < 50 ? 'Blokovi su ispod cilja: osnovna naknada pada, najviše 12,5 % po bloku.' : 'Blokovi su točno na cilju: osnovna naknada se ne mijenja.';
    }
    root.addEventListener('click', function (e) {
      var a = e.target.getAttribute && e.target.getAttribute('data-a'); if (!a) return;
      if (a === 'reset') reset();
      if (a === 'one') { next(); render(); }
      if (a === 'ten') { for (var i = 0; i < 10; i++) next(); render(); }
    });
    el(root, '[data-u]').addEventListener('input', render);
    reset();
  }

  var WIDGETS = { state: wState, evm: wEvm, block: wBlock, fee: wFee };
  function init() {
    injectCss();
    Array.prototype.forEach.call(document.querySelectorAll('.cl[data-w]'), function (e) {
      if (e.__elDone) return; e.__elDone = true;
      var f = WIDGETS[e.getAttribute('data-w')];
      if (f) f(e);
    });
  }
  if (typeof window !== "undefined") window.__ethereumLabRun = Run; else module.exports = { Run: Run, PROG: PROG };
  if (typeof document !== 'undefined') { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init(); }
})();
