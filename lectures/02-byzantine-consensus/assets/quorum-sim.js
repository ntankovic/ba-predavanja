/* Scenario buttons avoid letters, which clash with member names A, B, C (lecturer, 2026-11-25).
 * Quorum overlap simulation for lecture 02 (lecturer request, 2026-11-11).
 * Embedded as <div class="qs"></div> on a slide after "Uz padove: n ≥ 2f + 1".
 * Members may crash (f) or lie (b, lecturer 2026-11-25). A crashed member stops replying. A liar answers every
 * proposer "nothing accepted yet" and accepts whatever it is asked, so it can vote for both values.
 * Quorum q = n − f − b (a liar may also stay silent); safety needs two quorums to share b + 1 members,
 * i.e. n ≥ 2f + 3b + 1. Liars here only deny and double-vote; inventing values needs certificates (PBFT), out of scope.
 *
 * Two proposers run one after the other: P1 proposes value 1, then P2 proposes 0.
 * Each proposer sends a request to every member and waits for the first q replies;
 * those q members form its quorum. The order of replies decides which quorum forms.
 * Simplified two-phase protocol, kept consistent (receipt, acceptance and confirmation are separate steps):
 *   - phase 1: the proposer asks every member what it has already accepted (a query, not a vote); the first q replies form its quorum;
 *   - with the rule on, a member reports its accepted value; if any member of the quorum reports one,
 *     the proposer must continue with that value instead of its own;
 *   - phase 2: the proposer asks its quorum to accept the chosen value; it then confirms (final decision).
 * With the rule off, members overwrite their value, so an overlapping member carries no information:
 * overlap alone does not make a protocol safe.
 * The scenarios run sequentially; concurrent proposers need round numbers (Paxos) and are out of scope.
 */
(function () {
  'use strict';
  var NAMES = 'ABCDEFGHIJK';
  var C = { ink: '#20384d', muted: '#5d7282', q1: '#1585b4', q2: '#d17a12', both: '#2f7a4f', red: '#b23a48',
            grey: '#a7b3bc', plain: '#8fb6cd', paper: '#f8fbfd', line: '#d5e1e8' };
  var T_MSG = 900;
  var STATE_LABEL = { ok: 'radi', start: 'pao', after1: 'pada nakon P₁', liar: 'laže' };

  var PRESETS = {
    // Smallest n that still shows each effect (lecturer, 2026-11-25).
    A: { n: 2, f: 1, b: 0, order1: 'AB', order2: 'BA', lock: true, crash: {},
         note: 'Bez preklapanja: n = 2, f = 1, pa q = 1. Kvorum 1 = {A}, kvorum 2 = {B}.' },
    B: { n: 3, f: 1, b: 0, order1: 'ABC', order2: 'BCA', lock: true, crash: {},
         note: 'S preklapanjem: n = 3, f = 1, pa q = 2. Kvorum 1 = {A, B}, kvorum 2 = {B, C}.' },
    C: { n: 3, f: 0, b: 1, order1: 'ABC', order2: 'ACB', lock: true, crash: {}, liar: { 0: true },
         note: 'Lažljivac uz n = 3: b = 1, pa q = 2. Kvorumi {A, B} i {A, C} dijele samo lažljivca A.' },
    D: { n: 4, f: 0, b: 1, order1: 'ABCD', order2: 'ACDB', lock: true, crash: {}, liar: { 0: true },
         note: 'Lažljivac uz n = 4: b = 1, pa q = 3. Kvorumi {A, B, C} i {A, C, D} dijele A i poštenog C.' }
  };
  var HINTS = {
    start: 'Kvorum je skup članova od kojih je pristiglo dovoljno odgovora.',
    order: 'Ne znamo unaprijed koji će članovi prvi odgovoriti.',
    two: 'Zato analiziramo bilo koja dva moguća kvoruma.',
    keep: 'Član pamti prihvaćenu vrijednost i javlja je; preklapanje osigurava da je novi predlagatelj čuje.',
    agree: 'Dogovor znači da ispravni članovi ne smiju donijeti proturječne konačne odluke.',
    norule: 'Zajednički član postoji, ali bez pravila čuvanja prihvaćene vrijednosti ne prenosi ništa.',
    liar: 'Presjek postoji, ali u njemu su samo lažljivci: treba presjek od barem b + 1 člana.'
  };

  var CSS = '' +
    '.qs{display:grid;grid-template-columns:600px 1fr;gap:10px 16px;font-family:"Source Sans 3","Source Sans Pro",Arial,sans-serif;color:' + C.ink + ';text-align:left;font-size:15px;line-height:1.25;margin-top:-10px}' +
    '.qs svg{width:600px;height:318px;background:#fff;border:1px solid ' + C.line + ';border-radius:10px}' +
    '.qs-left{display:flex;flex-direction:column;gap:6px}' +
    '.qs-log{height:150px;overflow:auto;border:1px solid ' + C.line + ';border-radius:10px;padding:5px 10px;font-size:13.5px;background:#fbfcfd;margin:0}' +
    '.qs-log li{margin:1px 0 1px 18px}.qs-log li.now{font-weight:700}.qs-log li.bad{color:' + C.red + '}.qs-log li.good{color:' + C.both + '}' +
    '.qs-panel{display:flex;flex-direction:column;gap:6px}' +
    '.qs-row{display:flex;flex-wrap:wrap;gap:5px 10px;align-items:center}' +
    '.qs button{font:inherit;font-size:13.5px;padding:3px 9px;border:1px solid #b8cad6;border-radius:8px;background:#fff;color:' + C.ink + ';cursor:pointer}' +
    '.qs button.on{background:#eef6fa;border-color:' + C.q1 + ';font-weight:700}' +
    '.qs button.qs-chip{padding:2px 7px;font-size:13px}' +
    '.qs button.q1{background:#e6f2f8;border-color:' + C.q1 + ';color:' + C.q1 + ';font-weight:700}' +
    '.qs button.q2{background:#fbf0e2;border-color:' + C.q2 + ';color:' + C.q2 + ';font-weight:700}' +
    '.qs button.st-start,.qs button.st-after1{background:#eef1f3;border-style:dashed;color:' + C.muted + '}' +
    '.qs button.st-liar{background:#fbeaec;border-color:' + C.red + ';color:' + C.red + ';font-weight:700}' +
    '.qs button.go{background:' + C.q1 + ';border-color:' + C.q1 + ';color:#fff;font-weight:700}' +
    '.qs label{display:flex;gap:5px;align-items:center;font-size:14px}' +
    '.qs input[type=range]{width:78px}' +
    '.qs-box{border:1px solid ' + C.line + ';border-radius:10px;padding:5px 10px;background:#fbfcfd;font-size:14px}' +
    '.qs-box div{margin:1px 0}.qs-f{font-family:"STIX Two Math","Cambria Math","Times New Roman",serif;font-style:italic;color:#4a3a78}' +
    '.qs-ok{color:' + C.both + ';font-weight:700}.qs-bad{color:' + C.red + ';font-weight:700}' +
    '.qs-verdict{font-weight:700;padding:5px 10px;border-radius:9px;font-size:14.5px}' +
    '.qs-v-good{background:#e8f4ec;color:' + C.both + '}.qs-v-bad{background:#fbeaec;color:' + C.red + '}.qs-v-wait{background:#fbf1e2;color:#a06512}.qs-v-idle{background:#f1f5f8;color:' + C.muted + '}' +
    '.qs-hint{font-style:italic;color:' + C.muted + ';font-size:14px;min-height:36px}' +
    '.qs-cap{font-size:12.5px;color:' + C.muted + '}' +
    '.qs button:disabled{opacity:.4;cursor:default}' +
    '.qs-prog{display:flex;align-items:center;gap:8px}' +
    '.qs-bar{flex:1;display:flex;gap:2px;height:12px}' +
    '.qs-seg{flex:1;border-radius:3px;background:#e3ebf0;cursor:pointer}' +
    '.qs-seg.done{background:#9cc4da}.qs-seg.done.bad{background:#e3a3ab}.qs-seg.done.good{background:#9fcdb0}' +
    '.qs-seg.now{background:' + C.q1 + '}.qs-seg.now.bad{background:' + C.red + '}.qs-seg.now.good{background:' + C.both + '}' +
    '.qs-step{font-size:13px;color:' + C.muted + ';min-width:74px;text-align:right}';

  var SVGNS = 'http://www.w3.org/2000/svg';
  function el(tag, attrs, text) {
    var e = document.createElementNS(SVGNS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function h(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }
  function set(xs) { return '{' + xs.map(function (i) { return NAMES[i]; }).join(', ') + '}'; }
  function list(xs) { xs = xs.map(function (i) { return NAMES[i]; }); return xs.length < 2 ? xs.join('') : xs.slice(0, -1).join(', ') + ' i ' + xs[xs.length - 1]; }
  function stop(x) { ['keydown', 'keyup', 'click', 'mousedown', 'pointerdown', 'touchstart', 'wheel'].forEach(function (ev) { x.addEventListener(ev, function (e) { e.stopPropagation(); }); }); }

  /* ---------- Engine: a list of events with a state snapshot after each ---------- */

  function simulate(cfg) {
    var n = cfg.n, q = cfg.q, events = [];
    var st = { acc: [], q1: [], q2: [], got1: 0, got2: 0, dec1: null, dec2: null, p2val: 0, down: [], liar: [] };
    for (var i = 0; i < n; i++) { st.acc.push(null); st.down.push(cfg.crash[i] === 'start'); st.liar.push(!!cfg.liar[i]); }
    function snap() { return JSON.parse(JSON.stringify(st)); }
    function push(text, msgs, hint, cls) { events.push({ text: text, msgs: msgs || [], hint: hint, cls: cls || '', s: snap() }); }
    var order1 = cfg.order1.filter(function (i) { return i < n; }), order2 = cfg.order2.filter(function (i) { return i < n; });

    push('Početak: n = ' + n + ', q = ' + q + '. P₁ će predložiti 1, a zatim P₂ predložiti 0.', [], HINTS.start);

    // One proposer: phase 1 asks every member what it has accepted and waits for the first q replies
    // (that is its quorum); phase 2 asks that quorum to accept the chosen value; then it confirms.
    function run(key, own, order, quorum, gotKey, label) {
      var req = [], i;
      // Phase 1 is a query, not a vote: the message shows "?" in the proposer's colour (lecturer, 2026-12-01).
      for (i = 0; i < n; i++) req.push({ from: key, to: i, v: '?', kind: 'ask', lost: st.down[i] });
      push('1. faza (upit): ' + label + (key === 'P2' ? ' (novi krug)' : '') + ' želi predložiti ' + own + ' i pita sve članove: „Što si već prihvatio?”', req, key === 'P1' ? HINTS.order : HINTS.two);
      var rs = order.filter(function (i) { return !st.down[i]; }).slice(0, q), seen = null, seenBy = [];
      rs.forEach(function (i) {
        quorum.push(i); st[gotKey]++;
        var has = cfg.lock && !st.liar[i] ? st.acc[i] : null, lied = st.liar[i] && st.acc[i] !== null;
        if (has !== null) { seen = has; seenBy.push(i); }
        push(label + ' prima izvještaj od ' + NAMES[i] + ': ' + (has !== null ? '„već sam prihvatio ' + has + '”' : '„još ništa nisam prihvatio”' + (lied ? ' (laže: prihvatio je ' + st.acc[i] + ')' : '')) +
             ' (' + st[gotKey] + '/' + q + ').', [{ from: i, to: key, v: has === null ? '–' : has, kind: has !== null ? 'lock' : 'rep' }],
             has !== null ? HINTS.keep : HINTS.order);
      });
      var slow = order.filter(function (i) { return !st.down[i] && rs.indexOf(i) < 0; });
      if (rs.length === q && slow.length)
        push(list(slow) + (slow.length > 1 ? ' rade, ali odgovaraju' : ' radi, ali odgovara') + ' kasnije; ' + label + (slow.length > 1 ? ' ih' : ' ga') + ' ne čeka jer već ima ' + q + ' izvještaja.', [], HINTS.order);
      if (rs.length < q) {
        push(label + ' ima samo ' + rs.length + ' od ' + q + ' potrebnih odgovora i čeka. Bez kvoruma nema odluke (napredovanje).', [], HINTS.start, 'bad');
        return null;
      }
      var v = seen !== null ? seen : own;
      // Rule and outcome are stated separately (lecturer, 2026-12-02): "P2 continues with 1" is the outcome, not the rule.
      var RULE = 'Pravilo: predlagatelj predlaže prijavljenu vrijednost, a svoju samo ako nitko u kvorumu ništa nije prijavio. ';
      if (seen !== null) push(RULE + 'Ovdje je ' + list(seenBy) + ' prijavio ' + seen + ' (ne zna je li ' + seen + ' već odlučena), pa ' + label + ' predlaže ' + seen + ', a ne svoj ' + own + '.', [], HINTS.keep);
      else push(RULE + 'Ovdje nitko u kvorumu ' + set(quorum) + ' nije ništa prijavio, pa ' + label + ' predlaže svoj ' + own + '.', [], HINTS.start);
      var acc = [], over = [];
      quorum.forEach(function (i) {
        if (st.acc[i] !== null && st.acc[i] !== v && !st.liar[i]) over.push(i);
        st.acc[i] = v; acc.push({ from: key, to: i, v: v, kind: 'req' });
      });
      push('2. faza (prihvaćanje): ' + label + ' traži od kvoruma ' + set(quorum) + ': „prihvati ' + v + '”. Članovi prihvaćaju ' + v +
           (over.length ? '; ' + list(over) + ' pritom prepisuje raniju vrijednost' : '') + '.', acc, over.length ? HINTS.norule : HINTS.start, over.length ? 'bad' : '');
      return v;
    }

    var v1 = run('P1', 1, order1, st.q1, 'got1', 'P₁');
    if (v1 !== null) { st.dec1 = v1; push('Kvorum 1 = ' + set(st.q1) + ' je prihvatio ' + v1 + ': P₁ konačno potvrđuje ' + v1 + '.', [], HINTS.start, 'good'); }
    var late = [], i;
    for (i = 0; i < n; i++) if (cfg.crash[i] === 'after1') { st.down[i] = true; late.push(i); }
    if (late.length) push(list(late) + (late.length > 1 ? ' padaju' : ' pada') + ' nakon prvog kvoruma.', [], HINTS.two);
    var v2 = run('P2', 0, order2, st.q2, 'got2', 'P₂');
    if (v2 !== null) {
      st.dec2 = v2; st.p2val = v2;
      var conflict = st.dec1 !== null && st.dec1 !== v2;
      var shared = st.q1.filter(function (i) { return st.q2.indexOf(i) >= 0; });
      var honest = shared.filter(function (i) { return !st.liar[i]; });
      push('Kvorum 2 = ' + set(st.q2) + ': P₂ konačno potvrđuje ' + v2 + '.' +
           (conflict ? (!shared.length ? ' Kvorumi nemaju zajedničkog člana: proturječne odluke 1 i 0.'
                        : !honest.length ? ' Presjek ' + set(shared) + ' čine samo lažljivci, koji niječu da su prihvatili 1: proturječne odluke 1 i 0.'
                        : ' Zajednički član ' + list(honest) + ' postojao je, ali bez pravila nije prenio prvu odluku: proturječne odluke 1 i 0.')
                     : (st.dec1 !== null ? ' Ista odluka kao u kvorumu 1: dogovor je očuvan.' : '')),
           [], conflict ? (!shared.length ? HINTS.agree : !honest.length ? HINTS.liar : HINTS.norule) : HINTS.agree, conflict ? 'bad' : 'good');
    }
    return events;
  }

  /* ---------- View ---------- */

  function Sim(root) {
    this.root = root; this.k = 0; this.raf = null; this.playing = false;
    // data-mode="crash": crash model only, shown before liars are introduced; "byz": full model, after the
    // Byzantine generals (lecturer, 2026-11-26).
    this.crashOnly = root.getAttribute('data-mode') === 'crash';
    this.load(root.getAttribute('data-mode') === 'byz' ? 'C' : 'B');
    this.build();
    this.recompute();
  }

  Sim.prototype.load = function (key) {
    var p = PRESETS[key];
    this.mode = key;
    // q is never chosen separately: in the crash model it follows from n and f (lecturer, 2026-11-25).
    this.cfg = { n: p.n, f: p.f, b: p.b, q: p.n - p.f - p.b, lock: p.lock, crash: {}, liar: JSON.parse(JSON.stringify(p.liar || {})),
                 order1: p.order1.split('').map(function (c) { return NAMES.indexOf(c); }),
                 order2: p.order2.split('').map(function (c) { return NAMES.indexOf(c); }) };
    this.note = p.note;
  };

  Sim.prototype.build = function () {
    var self = this;
    if (!document.getElementById('qs-style')) {
      var s = document.createElement('style'); s.id = 'qs-style'; s.textContent = CSS; document.head.appendChild(s);
    }
    stop(this.root);
    var left = h('div', 'qs-left');
    this.svg = el('svg', { viewBox: '0 0 600 318', role: 'img', 'aria-label': 'Simulacija kvoruma' });
    left.appendChild(this.svg);
    this.log = h('ol', 'qs-log');
    left.appendChild(this.log);
    this.root.appendChild(left);

    var p = h('div', 'qs-panel');
    var modes = h('div', 'qs-row');
    this.modeBtns = {};
    [['A', 'Padovi bez preklapanja, n = 2'], ['B', 'Padovi s preklapanjem, n = 3'], ['C', 'Lažljivac, n = 3'], ['D', 'Lažljivac, n = 4']]
      .filter(function (m) { return !self.crashOnly || !PRESETS[m[0]].b; }).forEach(function (m) {
      var b = h('button', '', m[1]);
      b.onclick = function () { self.load(m[0]); self.renderControls(); self.recompute(); };
      self.modeBtns[m[0]] = b; modes.appendChild(b);
    });
    p.appendChild(modes);
    this.controls = h('div', 'qs-panel'); p.appendChild(this.controls);
    this.formulas = h('div', 'qs-box'); p.appendChild(this.formulas);
    this.verdict = h('div', 'qs-verdict'); p.appendChild(this.verdict);
    this.hint = h('div', 'qs-hint'); p.appendChild(this.hint);
    // Progress bar: one segment per step, click jumps to it; previous step (lecturer, 2026-12-01).
    var prog = h('div', 'qs-prog');
    this.bar = h('div', 'qs-bar'); this.stepLabel = h('span', 'qs-step');
    prog.appendChild(this.bar); prog.appendChild(this.stepLabel);
    p.appendChild(prog);
    var nav = h('div', 'qs-row'), nav2 = h('div', 'qs-row');
    var prev = this.prevBtn = h('button', '', '◀ Prethodni korak'), run = h('button', 'go', '▶ Pokreni simulaciju'),
        next = this.nextBtn = h('button', '', 'Sljedeći korak ▶'),
        rnd = h('button', '', 'Nasumični redoslijed odgovora'), reset = h('button', '', 'Resetiraj');
    prev.onclick = function () { self.stopPlay(); self.go(self.k - 1, false); };
    run.onclick = function () { self.play(); };
    next.onclick = function () { self.stopPlay(); self.go(self.k + 1, true); };
    rnd.onclick = function () { self.shuffle(); };
    reset.onclick = function () { self.stopPlay(); self.go(0, false); };
    [prev, run, next].forEach(function (b) { nav.appendChild(b); });
    [rnd, reset].forEach(function (b) { nav2.appendChild(b); });
    p.appendChild(nav); p.appendChild(nav2);
    this.root.appendChild(p);
    this.renderControls();
  };

  Sim.prototype.renderControls = function () {
    var self = this, c = this.cfg;
    Object.keys(this.modeBtns).forEach(function (k) { self.modeBtns[k].classList.toggle('on', self.mode === k); });
    this.controls.innerHTML = '';
    function slider(label, min, max, val, on) {
      var l = h('label'), span = h('span', '', label + ' = ' + val), r = document.createElement('input');
      r.type = 'range'; r.min = min; r.max = max; r.value = val;
      r.oninput = function () { span.textContent = label + ' = ' + r.value; on(+r.value); };
      l.appendChild(span); l.appendChild(r); return l;
    }
    function custom() { self.mode = 'own'; Object.keys(self.modeBtns).forEach(function (k) { self.modeBtns[k].classList.remove('on'); }); }
    var row = h('div', 'qs-row');
    row.appendChild(slider('n', 2, 11, c.n, function (v) {
      custom(); c.n = v; if (c.f + c.b > v - 1) { c.b = Math.min(c.b, v - 1); c.f = v - 1 - c.b; } c.q = v - c.f - c.b;
      self.fixOrders(); self.renderControls(); self.recompute();
    }));
    row.appendChild(slider('smije pasti f', 0, c.n - 1 - c.b, c.f, function (v) {
      custom(); c.f = v; c.q = c.n - v - c.b; self.renderControls(); self.recompute();
    }));
    if (!this.crashOnly) row.appendChild(slider('smije lagati b', 0, c.n - 1 - c.f, c.b, function (v) {
      custom(); c.b = v; c.q = c.n - c.f - v; self.renderControls(); self.recompute();
    }));
    row.appendChild(h('span', '', (this.crashOnly ? 'kvorum q = n − f = ' : 'kvorum q = n − f − b = ') + c.q));
    this.controls.appendChild(row);
    // The keep-and-report rule is always on, no checkbox (lecturer, 2026-11-26): a real protocol always has it.
    // One button per member, no tool modes (lecturer, 2026-11-25): what a click does is written on the button.
    [['order1', 'Prvi odgovaraju P₁:', 'q1'], ['order2', 'Prvi odgovaraju P₂:', 'q2']].forEach(function (r) {
      var row = h('div', 'qs-row'), inQ = self.quorumOf(r[0]);
      row.appendChild(h('span', 'qs-cap', r[1]));
      for (var i = 0; i < c.n; i++) (function (i) {
        var b = h('button', 'qs-chip' + (inQ.indexOf(i) >= 0 ? ' ' + r[2] : ''), NAMES[i]);
        b.onclick = function () { self.toggleQuorum(r[0], i); };
        row.appendChild(b);
      })(i);
      self.controls.appendChild(row);
    });
    var row3 = h('div', 'qs-row');
    row3.appendChild(h('span', 'qs-cap', 'Stanje (klik mijenja):'));
    for (var i = 0; i < c.n; i++) (function (i) {
      var st = self.stateOf(i), b = h('button', 'qs-chip st-' + st, NAMES[i] + ': ' + STATE_LABEL[st]);
      b.onclick = function () { self.cycleState(i); };
      row3.appendChild(b);
    })(i);
    this.controls.appendChild(row3);
  };

  Sim.prototype.fixOrders = function () {
    var n = this.cfg.n;
    ['order1', 'order2'].forEach(function (key) {
      var o = this.cfg[key].filter(function (i) { return i < n; });
      for (var i = 0; i < n; i++) if (o.indexOf(i) < 0) o.push(i);
      this.cfg[key] = o;
    }, this);
  };

  Sim.prototype.shuffle = function () {
    this.fixOrders();
    ['order1', 'order2'].forEach(function (key) {
      var o = this.cfg[key];
      for (var i = o.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = o[i]; o[i] = o[j]; o[j] = t; }
    }, this);
    this.mode = 'own'; this.renderControls(); this.recompute();
  };

  // Clicking a member: put it among the first responders of a quorum (or take it out), or cycle its crash state.
  // Member state cycle: works → crashed from the start → crashes after quorum 1 → lies → works.
  Sim.prototype.stateOf = function (i) {
    var c = this.cfg; return c.liar[i] ? 'liar' : c.crash[i] === 'start' ? 'start' : c.crash[i] === 'after1' ? 'after1' : 'ok';
  };
  Sim.prototype.cycleState = function (i) {
    var c = this.cfg, next = { ok: 'start', start: 'after1', after1: this.crashOnly ? 'ok' : 'liar', liar: 'ok' }[this.stateOf(i)];
    this.fixOrders(); this.mode = 'own';
    c.liar[i] = next === 'liar'; c.crash[i] = next === 'start' || next === 'after1' ? next : 'ok';
    this.renderControls(); this.recompute();
  };
  Sim.prototype.quorumOf = function (key) {
    var c = this.cfg; this.fixOrders();
    return c[key].filter(function (j) { return c.crash[j] !== 'start' && !(key === 'order2' && c.crash[j] === 'after1'); }).slice(0, c.q);
  };
  // Put a member among the first responders of a proposer, or take it out.
  Sim.prototype.toggleQuorum = function (key, i) {
    var c = this.cfg, inQ = this.quorumOf(key).indexOf(i) >= 0, o = c[key];
    this.mode = 'own'; o.splice(o.indexOf(i), 1);
    if (inQ) o.push(i); else o.unshift(i);
    this.renderControls(); this.recompute();
  };

  Sim.prototype.recompute = function () {
    this.stopPlay();
    this.fixOrders();
    this.events = simulate(this.cfg);
    this.showFormulas();
    this.go(0, false);
  };

  Sim.prototype.showFormulas = function () {
    var c = this.cfg, n = c.n, f = c.f, b = c.b, q = c.q, minI = Math.max(0, 2 * q - n);
    var f2 = n >= 2 * f + 3 * b + 1, ov = minI >= b + 1, down = 0, liars = 0;
    for (var i = 0; i < n; i++) { if (c.crash[i] === 'start' || c.crash[i] === 'after1') down++; if (c.liar[i]) liars++; }
    this.formulas.innerHTML = '';
    var self = this;
    function line(html) { var d = h('div'); d.innerHTML = html; self.formulas.appendChild(d); }
    function mark(ok) { return ok ? ' <span class="qs-ok">✓</span>' : ' <span class="qs-bad">✗</span>'; }
    if (this.crashOnly) {
      line('Kvorum <span class="qs-f">q = n − f</span> = ' + n + ' − ' + f + ' = <b>' + q + '</b>');
      line('Najmanji presjek <span class="qs-f">= max(0, 2q − n)</span> = max(0, ' + (2 * q) + ' − ' + n + ') = <b>' + minI + '</b>, treba ≥ 1' + mark(ov));
      line('Sigurnost: <span class="qs-f">n ≥ 2f + 1</span> → ' + n + ' ≥ ' + (2 * f + 1) + mark(f2));
      line('Stvarno: palo ' + down + ' ≤ <span class="qs-f">f</span>' + mark(down <= f));
    } else {
      line('Kvorum <span class="qs-f">q = n − f − b</span> = ' + n + ' − ' + f + ' − ' + b + ' = <b>' + q + '</b>');
      line('Najmanji presjek <span class="qs-f">= max(0, 2q − n)</span> = max(0, ' + (2 * q) + ' − ' + n + ') = <b>' + minI + '</b>, treba ≥ <span class="qs-f">b + 1</span> = ' + (b + 1) + mark(ov));
      line('Sigurnost: <span class="qs-f">n ≥ 2f + 3b + 1</span> → ' + n + ' ≥ ' + (2 * f + 3 * b + 1) + mark(f2));
      line('Stvarno: palo ' + down + ' ≤ <span class="qs-f">f</span>' + mark(down <= f) + ', laže ' + liars + ' ≤ <span class="qs-f">b</span>' + mark(liars <= b));
    }
    line('<span class="qs-cap">' + (PRESETS[this.mode] ? PRESETS[this.mode].note : 'Vlastita postavka.') + '</span>');
  };

  Sim.prototype.layout = function (n) {
    var pts = [], w = 540, r = Math.min(24, w / n / 2.5);
    for (var i = 0; i < n; i++) pts.push({ x: 30 + w * (i + 0.5) / n, y: 180, r: r });
    return pts;
  };
  var P = { P1: { x: 120, y: 48, v: 1, col: C.q1 }, P2: { x: 480, y: 48, v: 0, col: C.q2 } };

  Sim.prototype.draw = function (s) {
    var self = this, c = this.cfg, svg = this.svg;
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    var pts = this.pts = this.layout(c.n);
    // Proposers
    ['P1', 'P2'].forEach(function (key) {
      var pr = P[key], dec = key === 'P1' ? s.dec1 : s.dec2, got = key === 'P1' ? s.got1 : s.got2;
      var conflict = s.dec1 !== null && s.dec2 !== null && s.dec1 !== s.dec2;
      var g = el('g', { transform: 'translate(' + pr.x + ',' + pr.y + ')' });
      g.appendChild(el('rect', { x: -88, y: -26, width: 176, height: 52, rx: 12, fill: '#fff',
                                 stroke: pr.col, 'stroke-width': dec !== null ? 3.5 : 2 }));
      g.appendChild(el('text', { y: -6, 'text-anchor': 'middle', 'font-size': 15, 'font-weight': 700, fill: pr.col },
                       (key === 'P1' ? 'P₁' : 'P₂') + ' predlaže ' + pr.v + (key === 'P2' && s.p2val !== 0 ? ' → ' + s.p2val : '')));
      g.appendChild(el('text', { y: 14, 'text-anchor': 'middle', 'font-size': 13, fill: dec !== null ? (conflict ? C.red : C.both) : C.muted,
                                 'font-weight': dec !== null ? 700 : 400 },
                       dec !== null ? 'potvrđeno: ' + dec : 'odgovori: ' + got + ' / ' + c.q));
      svg.appendChild(g);
    });
    svg.appendChild(el('text', { x: 300, y: 52, 'text-anchor': 'middle', 'font-size': 12, fill: C.muted }, 'dva moguća tijeka'));
    // Members
    pts.forEach(function (pt, i) {
      var in1 = s.q1.indexOf(i) >= 0, in2 = s.q2.indexOf(i) >= 0, down = s.down[i], liar = s.liar[i];
      // Red only for a liar, grey only for a crashed member; a live member outside the quorum stays neutral (lecturer, 2026-11-25).
      var stroke = liar ? C.red : down ? C.grey : in1 && in2 ? C.both : in1 ? C.q1 : in2 ? C.q2 : C.plain;
      var g = el('g', { transform: 'translate(' + pt.x + ',' + pt.y + ')', style: 'cursor:pointer' });
      g.appendChild(el('circle', { r: pt.r, fill: liar ? '#fbeaec' : down ? '#eef1f3' : in1 && in2 ? '#e8f4ec' : C.paper, stroke: stroke,
                                   'stroke-width': in1 || in2 ? 3.5 : 2, 'stroke-dasharray': down ? '5 4' : '' }));
      g.appendChild(el('text', { y: 6, 'text-anchor': 'middle', 'font-size': Math.round(pt.r * 0.8), 'font-weight': 700, fill: liar ? C.red : down ? C.muted : C.ink }, NAMES[i]));
      var acc = s.acc[i];
      g.appendChild(el('text', { y: pt.r + 17, 'text-anchor': 'middle', 'font-size': 12.5, 'font-weight': acc !== null ? 700 : 400,
                                 fill: liar ? C.red : down ? C.muted : acc === 1 ? C.q1 : acc === 0 ? C.q2 : C.muted },
                       liar ? 'laže' : down ? 'pao' : acc === null ? '—' : 'prihv. ' + acc));
      if (in1) g.appendChild(el('rect', { x: -pt.r, y: pt.r + 25, width: 2 * pt.r, height: 5, rx: 2, fill: C.q1 }));
      if (in2) g.appendChild(el('rect', { x: -pt.r, y: pt.r + 33, width: 2 * pt.r, height: 5, rx: 2, fill: C.q2 }));
      g.addEventListener('click', function (e) { e.stopPropagation(); self.cycleState(i); });
      svg.appendChild(g);
    });
    // Legend
    var lg = el('g', { transform: 'translate(0,300)', 'font-size': 12, fill: C.muted });
    var crashOnly = this.crashOnly;
    [['kvorum 1', C.q1], ['kvorum 2', C.q2], ['u oba (presjek)', C.both], ['laže', C.red], ['pao', C.grey]].forEach(function (it, k) {
      if (crashOnly && it[1] === C.red) return;
      var x = 18 + [0, 92, 184, 306, crashOnly ? 306 : 392][k];
      lg.appendChild(el('circle', { cx: x, cy: -4, r: 6, fill: '#fff', stroke: it[1], 'stroke-width': 3, 'stroke-dasharray': it[1] === C.grey ? '3 2' : '' }));
      lg.appendChild(el('text', { x: x + 11, y: 0 }, it[0]));
    });
    svg.appendChild(lg);
    this.layer = el('g', {}); svg.appendChild(this.layer);
  };

  Sim.prototype.animate = function (msgs, done) {
    var self = this, pts = this.pts;
    if (!msgs.length) { done(); return; }
    var dots = msgs.map(function (m) {
      var a = typeof m.from === 'string' ? P[m.from] : pts[m.from], b = typeof m.to === 'string' ? P[m.to] : pts[m.to];
      var x1 = b.x, y1 = b.y;
      if (m.lost) { x1 = a.x + (b.x - a.x) * 0.7; y1 = a.y + (b.y - a.y) * 0.7; }
      var col = m.kind === 'ask' ? P[m.from].col : m.kind === 'lock' ? C.both : m.v === 1 ? C.q1 : m.v === 0 ? C.q2 : C.grey;
      var hollow = m.kind === 'req' || m.kind === 'ask';
      var node = el('g', {});
      node.appendChild(el('circle', { r: 10, fill: hollow ? '#fff' : col, stroke: col, 'stroke-width': 2.5 }));
      node.appendChild(el('text', { y: 4.5, 'text-anchor': 'middle', 'font-size': 12, 'font-weight': 700, fill: hollow ? col : '#fff' }, String(m.v)));
      self.layer.appendChild(node);
      return { x0: a.x, y0: a.y + (typeof m.from === 'string' ? 26 : 0), x1: x1, y1: y1 + (typeof m.to === 'string' ? 26 : 0), node: node, lost: m.lost };
    });
    var start = null;
    function frame(ts) {
      if (start === null) start = ts;
      var u = Math.min(1, (ts - start) / T_MSG), e = u < .5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
      dots.forEach(function (d) {
        d.node.setAttribute('transform', 'translate(' + (d.x0 + (d.x1 - d.x0) * e) + ',' + (d.y0 + (d.y1 - d.y0) * e) + ')');
      });
      if (u < 1) { self.raf = requestAnimationFrame(frame); return; }
      self.raf = null;
      dots.forEach(function (d) {
        d.node.remove();
        if (d.lost) {
          var xg = el('g', { transform: 'translate(' + d.x1 + ',' + d.y1 + ')', stroke: C.red, 'stroke-width': 3, 'stroke-linecap': 'round' });
          xg.appendChild(el('line', { x1: -5, y1: -5, x2: 5, y2: 5 })); xg.appendChild(el('line', { x1: -5, y1: 5, x2: 5, y2: -5 }));
          self.layer.appendChild(xg);
        }
      });
      done();
    }
    this.raf = requestAnimationFrame(frame);
  };

  Sim.prototype.go = function (k, animate) {
    var self = this;
    k = Math.max(0, Math.min(this.events.length - 1, k));
    if (this.raf) { cancelAnimationFrame(this.raf); this.raf = null; }
    var ev = this.events[k];
    this.k = k;
    this.showLog();
    this.showProgress();
    this.hint.textContent = ev.hint || '';
    function finish() { self.draw(ev.s); self.showVerdict(ev.s, k === self.events.length - 1); if (self.after) { var a = self.after; self.after = null; a(); } }
    if (animate && k > 0 && ev.msgs.length) {
      this.draw(this.events[k - 1].s);
      this.animate(ev.msgs, finish);
    } else finish();
  };

  Sim.prototype.play = function () {
    var self = this;
    this.stopPlay();
    this.playing = true;
    if (this.k >= this.events.length - 1) this.go(0, false);
    (function step() {
      if (!self.playing || self.k >= self.events.length - 1) { self.playing = false; return; }
      self.after = function () { self.timer = setTimeout(step, 450); };
      self.go(self.k + 1, true);
    })();
  };
  Sim.prototype.stopPlay = function () { this.playing = false; this.after = null; clearTimeout(this.timer); };

  Sim.prototype.showProgress = function () {
    var self = this, last = this.events.length - 1;
    this.bar.innerHTML = '';
    this.events.forEach(function (ev, i) {
      var seg = h('div', 'qs-seg' + (i < self.k ? ' done' : i === self.k ? ' now' : '') + (ev.cls ? ' ' + ev.cls : ''));
      seg.title = 'Korak ' + i + ': ' + ev.text;
      seg.onclick = function () { self.stopPlay(); self.go(i, false); };
      self.bar.appendChild(seg);
    });
    this.stepLabel.textContent = 'korak ' + this.k + ' / ' + last;
    this.prevBtn.disabled = this.k <= 0;
    this.nextBtn.disabled = this.k >= last;
  };

  Sim.prototype.showLog = function () {
    var self = this;
    this.log.innerHTML = '';
    this.events.slice(0, this.k + 1).forEach(function (ev, i) {
      var li = h('li', (i === self.k ? 'now ' : '') + ev.cls, ev.text); self.log.appendChild(li);
    });
    this.log.scrollTop = this.log.scrollHeight;
  };

  Sim.prototype.showVerdict = function (s, end) {
    var c = this.cfg, v = this.verdict, shared = s.q1.filter(function (i) { return s.q2.indexOf(i) >= 0; });
    var pair = s.q1.length && s.q2.length ? ' Ovaj par: ' + set(s.q1) + ' i ' + set(s.q2) + (shared.length ? ', presjek ' + set(shared) + '.' : ', bez presjeka.') : '';
    if (s.dec1 !== null && s.dec2 !== null && s.dec1 !== s.dec2) {
      v.className = 'qs-verdict qs-v-bad'; v.textContent = 'Sigurnost prekršena: potvrđeni su 1 i 0.' + pair;
    } else if (end && (s.dec1 === null || s.dec2 === null)) {
      v.className = 'qs-verdict qs-v-wait'; v.textContent = 'Nema proturječja, ali netko čeka: premalo živih članova za kvorum.' + pair;
    } else if (end) {
      var nl = 0; for (var j = 0; j < c.n; j++) if (c.liar[j]) nl++;
      var guaranteed = 2 * c.q - c.n >= c.b + 1 && c.lock && nl <= c.b;
      v.className = 'qs-verdict qs-v-good';
      v.textContent = 'Dogovor očuvan: potvrđeno je samo ' + s.dec1 + '.' + pair +
        (guaranteed ? (this.crashOnly ? ' Uz presjek ≥ 1 i pravilo vrijedi za bilo koja dva kvoruma.' : ' Uz presjek ≥ b + 1 i pravilo vrijedi za bilo koja dva kvoruma.') : ' Za ovaj redoslijed; nije zajamčeno za svaki.');
    } else {
      v.className = 'qs-verdict qs-v-idle'; v.textContent = pair.trim() || 'Ishod se prikazuje na kraju simulacije.';
    }
  };

  function init() {
    Array.prototype.forEach.call(document.querySelectorAll('.qs'), function (root) {
      if (!root.__qs) root.__qs = new Sim(root);
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
