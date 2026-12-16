/* Interactive simulations for lecture 06.
 * Embedded as <div class="cl" data-w="ghost|final|slash"></div>.
 * Shared look copied from lecture 05 (ethereum-lab.js). Teaching models, not the consensus specification:
 * equal-weight votes in the fork-choice widget, a two-epoch finalization rule, a simplified inactivity leak.
 * Rules: ethereum.org, "Gasper" and "Proof-of-stake" pages (2/3 of stake, finality after two epochs,
 * inactivity leak after four epochs, at least 1/3 of stake slashed to finalize conflicting checkpoints).
 */
(function () {
  'use strict';
  if (window.__posLab) return;
  window.__posLab = true;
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
    if (document.getElementById('pl-css')) return;
    var st = document.createElement('style'); st.id = 'pl-css';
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

  /* ---------- 1. LMD-GHOST: heaviest subtree versus longest chain ---------- */
  function wGhost(root) {
    var B = [{ id: '0', p: null, d: 0, y: 160 }, { id: '1', p: '0', d: 1, y: 160 }, { id: '2a', p: '1', d: 2, y: 55 }, { id: '3a', p: '2a', d: 3, y: 55 },
             { id: '4a', p: '3a', d: 4, y: 55 }, { id: '2b', p: '1', d: 2, y: 230 }, { id: '3b', p: '2b', d: 3, y: 190 }, { id: '3c', p: '2b', d: 3, y: 275 }];
    var START = { V1: '4a', V2: '4a', V3: '4a', V4: '3b', V5: '3b', V6: '3b', V7: '3c', V8: '3c', V9: '2b', V10: '2b' };
    var votes, sel = 'V1', rule = 'ghost';
    var by = {}; B.forEach(function (b) { by[b.id] = b; });
    function kids(id) { return B.filter(function (b) { return b.p === id; }); }
    function weight(id) { var w = 0; Object.keys(votes).forEach(function (v) { var x = votes[v]; while (x) { if (x === id) { w++; break; } x = by[x].p; } }); return w; }
    function depth(id) { var k = kids(id); return k.length ? 1 + Math.max.apply(null, k.map(function (c) { return depth(c.id); })) : 0; }
    function head(r) {
      var id = '0', path = ['0'];
      while (kids(id).length) {
        var ks = kids(id).slice().sort(function (a, b) { return r === 'ghost' ? (weight(b.id) - weight(a.id)) || (a.id < b.id ? -1 : 1) : (depth(b.id) - depth(a.id)) || (a.id < b.id ? -1 : 1); });
        id = ks[0].id; path.push(id);
      }
      return path;
    }
    root.innerHTML = '<div class="row" style="margin-bottom:6px"><span>pravilo:</span><button data-r="ghost" class="on">LMD-GHOST (najviše glasova)</button><button data-r="long">najdulja grana</button>' +
      '<span style="flex:1"></span><button data-a="reset">Vrati</button></div>' +
      '<svg viewBox="0 0 1000 320" data-svg></svg>' +
      '<div class="row" style="margin-top:8px"><span class="muted" style="font-size:17px">najnoviji glas validatora (odaberite validatora pa kliknite blok):</span><span data-v></span></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    function render() {
      var path = head(rule), on = {}; path.forEach(function (id) { on[id] = true; });
      var s = '';
      B.forEach(function (b) { if (!b.p) return; var a = by[b.p]; s += '<line x1="' + (70 + a.d * 200 + 55) + '" y1="' + a.y + '" x2="' + (70 + b.d * 200 - 55) + '" y2="' + b.y + '" stroke="' + (on[b.id] ? C.blue : '#b3c4d0') + '" stroke-width="' + (on[b.id] ? 4 : 2) + '"/>'; });
      B.forEach(function (b) {
        var x = 70 + b.d * 200, w = weight(b.id);
        s += '<g data-b="' + b.id + '" style="cursor:pointer"><rect x="' + (x - 55) + '" y="' + (b.y - 28) + '" width="110" height="56" rx="10" fill="' + (on[b.id] ? '#e7f3fb' : '#fff') + '" stroke="' + (on[b.id] ? C.blue : '#a9bdcb') + '" stroke-width="2"/>' +
          '<text x="' + x + '" y="' + (b.y - 4) + '" text-anchor="middle" font-size="19" font-weight="700" fill="' + C.ink + '">blok ' + b.id + '</text>' +
          '<text x="' + x + '" y="' + (b.y + 19) + '" text-anchor="middle" font-size="15" fill="' + C.muted + '">' + (b.id === '0' ? 'kontrolna točka' : 'podstablo ' + w) + '</text></g>';
      });
      el(root, '[data-svg]').innerHTML = s;
      el(root, '[data-v]').innerHTML = Object.keys(votes).map(function (v) { return '<span class="vchip' + (v === sel ? ' sel' : '') + '" data-val="' + v + '">' + v + '→' + votes[v] + '</span>'; }).join('');
      var g = head('ghost'), l = head('long'), o = el(root, '[data-out]');
      var hg = g[g.length - 1], hl = l[l.length - 1];
      o.className = 'verdict ' + (hg === hl ? 'v-good' : 'v-warn');
      o.textContent = 'LMD-GHOST bira vrh ' + hg + ' (na svakom grananju podstablo s više glasova); najdulja grana završava blokom ' + hl + '.' + (hg === hl ? ' Pravila se sada slažu.' : ' Pravila se ne slažu: dulja grana nema većinu glasova.');
    }
    function reset() { votes = JSON.parse(JSON.stringify(START)); render(); }
    root.addEventListener('click', function (e) {
      var t = e.target.closest ? e.target : null; if (!t) return;
      var b = t.closest('[data-b]'), v = t.closest('[data-val]'), r = t.closest('[data-r]'), a = t.closest('[data-a]');
      if (v) sel = v.getAttribute('data-val');
      if (b && b.getAttribute('data-b') !== '0') votes[sel] = b.getAttribute('data-b');
      if (r) { rule = r.getAttribute('data-r'); Array.prototype.forEach.call(root.querySelectorAll('[data-r]'), function (x) { x.className = x === r ? 'on' : ''; }); }
      if (a) { reset(); return; }
      render();
    });
    reset();
  }

  /* ---------- 2. Justification, finalization and the inactivity leak ---------- */
  function wFinal(root) {
    root.innerHTML = '<div class="row" style="margin-bottom:8px"><label>validatori na mreži <input type="range" min="0" max="100" value="80" data-p> <b data-pv></b></label>' +
      '<span style="flex:1"></span><button data-a="one">Sljedeća epoha</button><button class="go" data-a="five">5 epoha</button><button data-a="reset">Vrati</button></div>' +
      '<svg viewBox="0 0 1000 130" data-svg></svg>' +
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:8px"><div class="card"><div class="cap">Udio uloga koji glasa</div><div class="bar"><b data-on style="background:' + C.green + '"></b><i style="left:66.67%"></i><span data-ont></span></div>' +
      '<div class="muted" style="font-size:16px">crvena crta: 2/3 ukupnog uloga</div><div style="font-size:16px;font-weight:600;color:' + C.red + '">Ubrzano: curenje je ovdje 10 % po epohi. Na Ethereumu bi uz 60 % aktivnih trajalo oko dva tjedna.</div></div>' +
      '<div class="card"><div class="kv"><span>ulog na mreži</span><b data-son></b></div><div class="kv"><span>ulog izvan mreže</span><b data-soff></b></div><div class="kv"><span>epoha bez finalizacije</span><b data-nf></b></div></div></div>' +
      '<div class="verdict v-idle" style="margin-top:8px" data-out></div>';
    var E, on, off, since;
    function reset() { var p = +el(root, '[data-p]').value / 100; E = []; on = 32 * p; off = 32 * (1 - p); since = 0; render(); }
    function step() {
      var r = on / (on + off), e = { j: r >= 2 / 3, f: false, leak: since > 4, r: r };
      E.push(e);
      var prev = E[E.length - 2];
      if (prev && prev.j && e.j) { prev.f = true; since = 0; } else since++;
      // shortcut: the leak drains offline stake by 10 % per epoch; the real penalty grows quadratically with time
      if (since > 4) off *= 0.9;
    }
    function render() {
      el(root, '[data-pv]').textContent = el(root, '[data-p]').value + ' %';
      var s = '', from = Math.max(0, E.length - 14);
      for (var i = 0; i < 14; i++) {
        var e = E[from + i], x = 20 + i * 70;
        var fill = !e ? '#f6f9fb' : e.f ? '#e2f2e9' : e.j ? '#e7f3fb' : '#f1f3f5', st = !e ? '#dfe8ee' : e.f ? C.green : e.j ? C.blue : '#b5c0c8';
        s += '<rect x="' + x + '" y="20" width="60" height="70" rx="10" fill="' + fill + '" stroke="' + st + '" stroke-width="2"' + (e && !e.j ? ' stroke-dasharray="5 4"' : '') + '/>';
        if (e) s += '<text x="' + (x + 30) + '" y="50" text-anchor="middle" font-size="16" font-weight="700" fill="' + C.ink + '">e' + (from + i + 1) + '</text><text x="' + (x + 30) + '" y="74" text-anchor="middle" font-size="13" fill="' + st + '">' + (e.f ? 'final.' : e.j ? 'opravd.' : 'ne') + '</text>' + (e.leak ? '<text x="' + (x + 30) + '" y="112" text-anchor="middle" font-size="13" fill="' + C.red + '">curenje</text>' : '');
      }
      el(root, '[data-svg]').innerHTML = s;
      var r = on / (on + off);
      el(root, '[data-on]').style.width = (100 * r) + '%'; el(root, '[data-ont]').textContent = pc(r);
      el(root, '[data-son]').textContent = on.toFixed(1).replace('.', ',') + ' (jedinica)'; el(root, '[data-soff]').textContent = off.toFixed(1).replace('.', ',') + ' (jedinica)';
      el(root, '[data-nf]').textContent = since;
      var o = el(root, '[data-out]');
      if (!E.length) { o.className = 'verdict v-idle'; o.textContent = 'Svaka epoha ima kontrolnu točku. Odaberite udio validatora na mreži i pokrenite epohe.'; return; }
      var last = E[E.length - 1];
      if (last.j) { o.className = 'verdict v-good'; o.textContent = 'Glasa ' + pc(last.r) + ' uloga (barem 2/3): kontrolna točka je opravdana, a prethodna opravdana točka postaje finalizirana.'; }
      else if (since > 4) { o.className = 'verdict v-warn'; o.textContent = 'Već ' + since + ' epoha bez finalizacije: curenje neaktivnosti smanjuje ulog validatora izvan mreže dok aktivni ne dosegnu 2/3.'; }
      else { o.className = 'verdict v-bad'; o.textContent = 'Glasa samo ' + pc(last.r) + ' uloga: blokovi se i dalje predlažu, ali nijedna točka nije opravdana ni finalizirana.'; }
    }
    root.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('[data-a]'); if (!a) return; a = a.getAttribute('data-a');
      if (a === 'reset') { reset(); return; }
      for (var i = 0; i < (a === 'five' ? 5 : 1); i++) step();
      render();
    });
    el(root, '[data-p]').addEventListener('input', reset);
    reset();
  }

  /* ---------- 3. Two conflicting finalizations need at least 1/3 double voters ---------- */
  function wSlash(root) {
    root.innerHTML = '<div class="row" style="margin-bottom:10px"><label>nepošteni ulog <input type="range" min="0" max="50" value="20" data-b> <b data-bv></b></label>' +
      '<label style="margin-left:18px">pošteni ulog na grani L <input type="range" min="0" max="100" value="50" data-s> <b data-sv></b></label></div>' +
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px">' +
      '<div class="card"><div class="cap">Grana L: glasovi za kontrolnu točku</div><div class="bar"><b data-lb style="background:' + C.blue + '"></b><i style="left:66.67%"></i><span data-lt></span></div><div data-ls class="muted"></div></div>' +
      '<div class="card"><div class="cap">Grana D: glasovi za kontrolnu točku</div><div class="bar"><b data-rb style="background:' + C.violet + '"></b><i style="left:66.67%"></i><span data-rt></span></div><div data-rs class="muted"></div></div></div>' +
      '<div class="card" style="margin-top:10px"><div class="kv"><span>nepošteni validatori glasaju za obje grane (dvostruki glas)</span><b data-dv></b></div>' +
      '<div class="kv"><span>uvjet da se obje grane finaliziraju</span><b>nepošteni ≥ 1/3 ukupnog uloga</b></div></div>' +
      '<div class="verdict v-idle" style="margin-top:10px" data-out></div>';
    function render() {
      var b = +el(root, '[data-b]').value / 100, sh = +el(root, '[data-s]').value / 100, h = 1 - b, L = h * sh + b, R = h * (1 - sh) + b;
      el(root, '[data-bv]').textContent = pc(b); el(root, '[data-sv]').textContent = Math.round(sh * 100) + ' %';
      el(root, '[data-lb]').style.width = Math.min(100, 100 * L) + '%'; el(root, '[data-rb]').style.width = Math.min(100, 100 * R) + '%';
      el(root, '[data-lt]').textContent = pc(L); el(root, '[data-rt]').textContent = pc(R);
      var fl = L >= 2 / 3 - 1e-9, fr = R >= 2 / 3 - 1e-9;
      el(root, '[data-ls]').textContent = fl ? 'finalizirana' : 'nije finalizirana'; el(root, '[data-rs]').textContent = fr ? 'finalizirana' : 'nije finalizirana';
      el(root, '[data-dv]').textContent = b ? pc(b) + ' uloga' : 'nitko';
      var o = el(root, '[data-out]');
      if (fl && fr) { o.className = 'verdict v-bad'; o.textContent = 'Obje su grane finalizirane. To je moguće samo zato što ' + pc(b) + ' uloga glasa dvaput; ti glasovi su dokaz prekršaja, pa se taj ulog kažnjava (barem 1/3 ukupnog).'; }
      else if (fl || fr) { o.className = 'verdict v-good'; o.textContent = 'Finalizira se samo grana ' + (fl ? 'L' : 'D') + '. Druga grana ne može skupiti 2/3 jer bi trebala glasove koji su već dani prvoj.'; }
      else { o.className = 'verdict v-warn'; o.textContent = 'Nijedna grana nema 2/3: nema finalizacije, ali ni sukoba. Lanac čeka (napredovanje stoji, sigurnost je očuvana).'; }
    }
    ['[data-b]', '[data-s]'].forEach(function (k) { el(root, k).addEventListener('input', render); });
    render();
  }

  var WIDGETS = { ghost: wGhost, final: wFinal, slash: wSlash };
  function init() {
    injectCss();
    Array.prototype.forEach.call(document.querySelectorAll('.cl[data-w]'), function (e) {
      if (e.__plDone) return; e.__plDone = true;
      var f = WIDGETS[e.getAttribute('data-w')];
      if (f) f(e);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
