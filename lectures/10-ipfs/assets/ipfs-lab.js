/* Interactive simulations for lecture 10.
 * Embedded as <div class="cl" data-w="cid|dag|pin"></div>; shared look copied from lecture 09 (web3-lab.js).
 * cid: CIDv1 (raw, sha2-256, base32) computed in the browser; equals kubo 0.43.2 `ipfs add --cid-version=1`.
 * dag: the same text split into 16-byte chunks; chunk and root CIDs (dag-pb + UnixFS) are computed and equal
 *      kubo 0.43.2 `ipfs add --cid-version=1 --chunker=size-16` (checked 2026-12-16).
 * pin: teaching model of availability (pins, garbage collection, nodes going offline); no real network.
 */
(function () {
  'use strict';
  if (window.__ipLab) return;
  window.__ipLab = true;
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
    if (document.getElementById('ip-css')) return;
    var st = document.createElement('style'); st.id = 'ip-css';
    st.textContent = CSS +
      '.cl input[type=text]{font:inherit;font-size:19px;padding:4px 8px;border:1.5px solid #b8cad6;border-radius:8px;background:#fff;color:' + C.ink + '}' +
      '.cl .blk{border:1.5px solid #9fcdb1;background:#e9f5ee;border-radius:10px;padding:5px 8px;text-align:center;font-size:16px;line-height:1.35}' +
      '.cl .blk.new{border-color:#ebcf9f;background:#fff6ea}.cl .blk b{display:block;font-size:17px;white-space:pre}';
    document.head.appendChild(st);
  }
  function el(root, s) { return root.querySelector(s); }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;'); }

  /* ---------- SHA-256 (sinkrono, za CID u pregledniku) ---------- */
  var K = [0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
  function sha256(bytes) {
    var H = [0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];
    var l = bytes.length, n = ((l + 9 + 63) >> 6) << 6, m = new Uint8Array(n), W = new Array(64), i, j;
    m.set(bytes); m[l] = 0x80; var bits = l * 8;
    for (i = 0; i < 4; i++) m[n - 1 - i] = (bits >>> (8 * i)) & 255;
    m[n - 5] = Math.floor(bits / 4294967296) & 255;
    function r(x, k) { return (x >>> k) | (x << (32 - k)); }
    for (j = 0; j < n; j += 64) {
      for (i = 0; i < 16; i++) W[i] = (m[j + 4 * i] << 24) | (m[j + 4 * i + 1] << 16) | (m[j + 4 * i + 2] << 8) | m[j + 4 * i + 3];
      for (i = 16; i < 64; i++) {
        var s0 = r(W[i - 15], 7) ^ r(W[i - 15], 18) ^ (W[i - 15] >>> 3), s1 = r(W[i - 2], 17) ^ r(W[i - 2], 19) ^ (W[i - 2] >>> 10);
        W[i] = (W[i - 16] + s0 + W[i - 7] + s1) | 0;
      }
      var a = H[0], b = H[1], c = H[2], d = H[3], e = H[4], f = H[5], g = H[6], h = H[7];
      for (i = 0; i < 64; i++) {
        var t1 = (h + (r(e, 6) ^ r(e, 11) ^ r(e, 25)) + ((e & f) ^ (~e & g)) + K[i] + W[i]) | 0;
        var t2 = ((r(a, 2) ^ r(a, 13) ^ r(a, 22)) + ((a & b) ^ (a & c) ^ (b & c))) | 0;
        h = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
      }
      H[0] = (H[0] + a) | 0; H[1] = (H[1] + b) | 0; H[2] = (H[2] + c) | 0; H[3] = (H[3] + d) | 0;
      H[4] = (H[4] + e) | 0; H[5] = (H[5] + f) | 0; H[6] = (H[6] + g) | 0; H[7] = (H[7] + h) | 0;
    }
    var out = new Uint8Array(32);
    for (i = 0; i < 8; i++) { out[4 * i] = H[i] >>> 24; out[4 * i + 1] = (H[i] >>> 16) & 255; out[4 * i + 2] = (H[i] >>> 8) & 255; out[4 * i + 3] = H[i] & 255; }
    return out;
  }
  function hex(b) { return Array.prototype.map.call(b, function (x) { return ('0' + x.toString(16)).slice(-2); }).join(''); }
  function base32(b) {
    var A = 'abcdefghijklmnopqrstuvwxyz234567', out = '', bits = 0, v = 0;
    for (var i = 0; i < b.length; i++) { v = (v << 8) | b[i]; bits += 8; while (bits >= 5) { out += A[(v >>> (bits - 5)) & 31]; bits -= 5; } }
    if (bits > 0) out += A[(v << (5 - bits)) & 31];
    return out;
  }
  function cidRaw(bytes) {
    var d = sha256(bytes), c = new Uint8Array(36); c.set([0x01, 0x55, 0x12, 0x20]); c.set(d, 4);
    return { digest: hex(d), cid: 'b' + base32(c) };
  }

  /* ---------- 1. CID u pregledniku ---------- */
  function wCid(root) {
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><label>sadržaj <input type="text" data-t value="Plakat izložbe" style="width:520px"></label>' +
      '<button data-a="keep">Zapamti CID</button><button data-a="reset">Vrati</button></div>' +
      '<div class="card"><div class="cap" style="text-transform:none;font-size:17px;letter-spacing:0">CIDv1 = b + base32(01 · 55 · 12 · 20 · sha256(sadržaj))</div>' +
      '<div class="kv"><span class="muted">bajtova (UTF-8)</span><span class="mono" data-n></span></div>' +
      '<div class="kv"><span class="muted">sha256</span><span class="mono" data-d style="font-size:16px"></span></div>' +
      '<div class="kv"><span class="muted">CID</span><span class="mono" data-c style="font-size:17px;font-weight:700"></span></div>' +
      '<div class="kv"><span class="muted">zapamćeni CID</span><span class="mono" data-k style="font-size:17px"></span></div></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    var kept = null, KUBO = 'bafkreihhx22mruzrih7vxcg3lxkqua6xpgjuehxbk2n5n5qxgqo4atcmme';
    function render() {
      var t = el(root, '[data-t]').value, b = new TextEncoder().encode(t), r = cidRaw(b);
      el(root, '[data-n]').textContent = b.length;
      el(root, '[data-d]').textContent = r.digest;
      el(root, '[data-c]').textContent = r.cid;
      el(root, '[data-k]').textContent = kept || '—';
      var o = el(root, '[data-out]'), msg, cls;
      if (kept && kept !== r.cid) {
        var diff = 0; for (var i = 0; i < r.cid.length; i++) if (r.cid[i] !== kept[i]) diff++;
        msg = 'Drugi sadržaj, drugi CID: razlikuje se ' + diff + ' od ' + r.cid.length + ' znakova. Prefiks bafkrei je isti jer su verzija, kodek i vrsta sažetka isti.'; cls = 'v-warn';
      } else if (kept) { msg = 'Isti sadržaj daje isti CID, na bilo kojem računalu.'; cls = 'v-good'; }
      else if (r.cid === KUBO) { msg = 'Isti CID daje i kubo: ipfs add --cid-version=1 za datoteku s istim bajtovima.'; cls = 'v-good'; }
      else { msg = 'Kliknite „Zapamti CID”, pa promijenite jedan znak.'; cls = 'v-idle'; }
      o.className = 'verdict ' + cls; o.textContent = msg;
    }
    el(root, '[data-t]').addEventListener('input', render);
    root.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('[data-a]'); if (!a) return;
      if (a.getAttribute('data-a') === 'keep') kept = cidRaw(new TextEncoder().encode(el(root, '[data-t]').value)).cid;
      else { kept = null; el(root, '[data-t]').value = 'Plakat izložbe'; }
      render();
    });
    render();
  }

  /* ---------- 2. Komadi, korijen i dijeljenje blokova ---------- */
  var CHUNK = 16;
  function varint(n) { var o = []; while (n > 127) { o.push((n & 127) | 128); n = Math.floor(n / 128); } o.push(n); return o; }
  function cidBytes(codec, bytes) { return [0x01, codec, 0x12, 0x20].concat(Array.from(sha256(new Uint8Array(bytes)))); }
  /* Returns { leaves: [{ bytes, cid }], root: cid }; a single chunk has no separate root, as in kubo. */
  function dag(bytes) {
    var parts = [], i;
    for (i = 0; i < bytes.length || !i; i += CHUNK) parts.push(Array.from(bytes.slice(i, i + CHUNK)));
    var ids = parts.map(function (p) { return cidBytes(0x55, p); });
    var leaves = parts.map(function (p, k) { return { bytes: p, cid: 'b' + base32(ids[k]) }; });
    if (parts.length === 1) return { leaves: leaves, root: leaves[0].cid };
    var node = [], unixfs = [0x08, 0x02, 0x18].concat(varint(bytes.length));
    parts.forEach(function (p, k) {
      var link = [0x0a, ids[k].length].concat(ids[k], [0x12, 0x00, 0x18], varint(p.length));
      node = node.concat([0x12], varint(link.length), link);
      unixfs = unixfs.concat([0x20], varint(p.length));
    });
    node = node.concat([0x0a], varint(unixfs.length), unixfs);
    return { leaves: leaves, root: 'b' + base32(cidBytes(0x70, node)) };
  }
  function short(cid) { return cid.slice(0, 8) + '…' + cid.slice(-5); }

  function wDag(root) {
    var START = 'Plakat za izložbu studentskih radova, Pula, prosinac 2026.';
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><input type="text" data-t maxlength="90" aria-label="sadržaj datoteke" style="width:640px">' +
      '<button class="go" data-a="add">Dodaj na čvor</button><button data-a="reset">Vrati</button></div>' +
      '<div class="card"><div class="cap">korijen: CID datoteke</div><div data-root></div>' +
      '<div class="cap" style="margin-top:8px">komadi od 16 bajtova</div><div data-tree style="display:grid;grid-template-columns:repeat(4,1fr);gap:8px"></div></div>' +
      '<div class="row" style="margin-top:8px"><span><span class="blk" style="padding:1px 8px">zeleno</span> blok je već na čvoru</span><span><span class="blk new" style="padding:1px 8px">narančasto</span> novi blok</span>' +
      '<span style="margin-left:auto">blokova na čvoru: <b data-st></b></span></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    var store, input = el(root, '[data-t]'), done;
    function current() {
      var d = dag(new TextEncoder().encode(input.value)), seen = {}, all = d.leaves.map(function (l) { return l.cid; });
      if (d.leaves.length > 1) all.push(d.root);
      d.blocks = all.filter(function (c) { return seen[c] ? false : (seen[c] = true); });
      d.fresh = d.blocks.filter(function (c) { return !store[c]; });
      return d;
    }
    function put(d) { d.blocks.forEach(function (c) { store[c] = true; }); }
    function render() {
      var d = current(), dec = new TextDecoder();
      el(root, '[data-root]').innerHTML = '<div class="blk mono' + (store[d.root] ? '' : ' new') + '">' + d.root + '</div>';
      el(root, '[data-tree]').innerHTML = d.leaves.map(function (l, i) {
        return '<div class="blk' + (store[l.cid] ? '' : ' new') + '"><b>' + (esc(dec.decode(new Uint8Array(l.bytes))) || '(prazno)') + '</b><span class="mono">' + short(l.cid) + '</span></div>';
      }).join('');
      el(root, '[data-st]').textContent = Object.keys(store).length;
      var o = el(root, '[data-out]'), msg, cls;
      if (done !== null) {
        msg = done ? 'Dodano. Novih blokova: ' + done + '; zajedničkih s prijašnjim sadržajem: ' + (d.blocks.length - done) + '.' : 'Isti sadržaj ima iste CID-ove: čvor nije spremio nijedan novi blok.'; cls = 'v-good';
      } else if (!d.fresh.length) { msg = 'Ovaj je sadržaj već na čvoru (blokova: ' + d.blocks.length + '). Promijenite tekst.'; cls = 'v-idle'; }
      else { msg = 'Sadržaj ima ' + d.blocks.length + (d.blocks.length === 1 ? ' blok' : d.blocks.length < 5 ? ' bloka' : ' blokova') + '; novih: ' + d.fresh.length + (d.leaves.length > 1 ? ' (uključujući korijen)' : '') + '.'; cls = 'v-warn'; }
      o.className = 'verdict ' + cls; o.textContent = msg;
    }
    function reset() { store = {}; input.value = START; put(current()); done = null; render(); }
    input.addEventListener('input', function () { done = null; render(); });
    root.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('[data-a]'); if (!a) return;
      if (a.getAttribute('data-a') === 'reset') return reset();
      var d = current(); done = d.fresh.length; put(d); render();
    });
    reset();
  }

  /* ---------- 3. Dostupnost: pin, čišćenje pohrane, isključeni čvorovi ---------- */
  function wPin(root) {
    var N = [{ k: 'm', name: 'Čvor muzeja' }, { k: 'p', name: 'Pružatelj pinninga' }, { k: 'v', name: 'Čvor posjetitelja' }];
    root.innerHTML = '<div class="row" data-nodes style="margin-bottom:8px"></div>' +
      '<div class="row" style="margin-bottom:8px"><button class="go" data-a="open">Posjetitelj otvara plakat</button><button data-a="gc">Pokreni čišćenje na uključenim čvorovima</button>' +
      '<button data-a="reset">Vrati</button></div>' +
      '<div class="card"><div class="cap">CID plakata</div><span class="mono" style="font-size:17px">bafybeidxzzpimttqc24wbhcu4c6dfkwiq6z7ull26usfmhkjc7mx6lnoxi</span>' +
      '<div style="margin-top:6px">Novi čvor sada može dohvatiti plakat: <span data-av></span></div></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    var st, msg, cls;
    function say(m, c) { msg = m; cls = c; }
    function nameOf(k) { return N.filter(function (n) { return n.k === k; })[0].name; }
    function sources(except) { return ['m', 'p', 'v'].filter(function (k) { return k !== except && st[k].on && st[k].has; }); }
    function list(ks) { return ks.map(nameOf).join(', '); }
    function reset() {
      st = { m: { on: true, pin: true, has: true }, p: { on: true, pin: false, has: false }, v: { on: true, pin: false, has: false } };
      say('Muzej je dodao plakat naredbom ipfs add, koja ujedno postavlja pin.', 'v-idle'); render();
    }
    function render() {
      el(root, '[data-nodes]').innerHTML = N.map(function (n) {
        var s = st[n.k];
        return '<div class="card" style="flex:1;min-width:250px;' + (s.on ? '' : 'background:#eceff1;color:' + C.muted) + '"><div class="cap">' + n.name + '</div>' +
          '<label><input type="checkbox" data-on="' + n.k + '"' + (s.on ? ' checked' : '') + '> uključen</label> &nbsp; ' +
          '<label><input type="checkbox" data-pin="' + n.k + '"' + (s.pin ? ' checked' : '') + (s.on ? '' : ' disabled') + '> pin</label>' +
          '<div style="margin-top:4px">' + (s.has ? (s.pin ? '<span class="ok">ima blokove, zaštićeni pinom</span>' : '<span style="color:#9a5c0c;font-weight:700">ima blokove, bez pina</span>') : '<span class="muted">nema blokove</span>') + '</div></div>';
      }).join('');
      var src = sources();
      el(root, '[data-av]').innerHTML = src.length ? '<span class="ok">da</span> (' + list(src) + ')' : '<span class="bad">ne</span>';
      var o = el(root, '[data-out]'); o.className = 'verdict ' + cls; o.textContent = msg;
    }
    root.addEventListener('change', function (e) {
      var t = e.target, k = t.getAttribute('data-on'), q = t.getAttribute('data-pin');
      if (k) { st[k].on = t.checked; say(nameOf(k) + (t.checked ? ' je ponovno uključen.' : ' je isključen: njegovi blokovi trenutačno nisu dostupni drugima.'), 'v-idle'); }
      if (q && !t.checked) { st[q].pin = false; say('Pin je uklonjen. Blokovi ostaju na čvoru do sljedećeg čišćenja pohrane.', 'v-warn'); }
      if (q && t.checked) {
        var src = sources(q);
        if (st[q].has) { st[q].pin = true; say('Pin je postavljen na blokove koje čvor već ima.', 'v-good'); }
        else if (src.length) { st[q].has = st[q].pin = true; say('Čvor je dohvatio blokove (izvor: ' + list(src) + ') i postavio pin.', 'v-good'); }
        else say('Pin nije postavljen: nijedan uključen čvor nema blokove koje bi trebalo dohvatiti.', 'v-bad');
      }
      render();
    });
    root.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('[data-a]'); if (!a) return; a = a.getAttribute('data-a');
      if (a === 'reset') return reset();
      if (a === 'open') {
        var src = sources('v');
        if (!st.v.on) say('Čvor posjetitelja je isključen.', 'v-idle');
        else if (st.v.has) say('Posjetitelj već ima blokove na svojem čvoru; mreža nije potrebna.', 'v-good');
        else if (src.length) { st.v.has = true; say('Dohvaćeno (izvor: ' + list(src) + ') i provjereno prema CID-u. Blokovi ostaju i na čvoru posjetitelja, ali bez pina.', 'v-good'); }
        else say('Nijedan uključen čvor nema blokove: plakat nije dostupan, iako je CID i dalje ispravan.', 'v-bad');
      }
      if (a === 'gc') {
        var gone = N.filter(function (n) { var s = st[n.k]; return s.on && s.has && !s.pin; });
        gone.forEach(function (n) { st[n.k].has = false; });
        if (gone.length) say('Obrisani su blokovi bez pina (' + gone.map(function (n) { return n.name; }).join(', ') + ').', 'v-warn');
        else say('Nema blokova bez pina na uključenim čvorovima: ništa nije obrisano.', 'v-idle');
      }
      render();
    });
    reset();
  }

  var WIDGETS = { cid: wCid, dag: wDag, pin: wPin };
  function init() {
    injectCss();
    Array.prototype.forEach.call(document.querySelectorAll('.cl[data-w]'), function (e) {
      if (e.__ipDone) return; e.__ipDone = true;
      var f = WIDGETS[e.getAttribute('data-w')];
      if (f) f(e);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
