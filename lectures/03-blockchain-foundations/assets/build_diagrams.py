"""Original editable BA 03 illustrations, exported to SVG and vector PDF.

Helpers copied from BA 02 (2026-11-26) so both lectures share one visual grammar.

Visual grammar carried over from BA 01 (lecturer, 2026-10-27): cards are nodes
only (organizations, replicas, identities); pills are steps, options or
messages; coloured rows list concepts. Red marks a member that deviates from
the protocol, grey a stopped member. State versions become chips (version_chips).
"""
from pathlib import Path
import sys, subprocess
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from diagram_style import box, text, arrow, markers, state_box, cut, BLUE, RED, INK
from version_chips import chips
import textwrap


def panel(x, y, w, h, label, body, color=BLUE, size=23):
    lines = textwrap.wrap(body, width=max(12, int((w - 40) / (size * .5))), break_long_words=False)
    band = 62
    tint = {BLUE: '#e6f1f8', RED: '#fbe6e8', '#28674b': '#e2f2e9', '#b38337': '#fbefdc'}.get(color, '#eef3f6')
    r = (f'<g filter="url(#soft)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="#ffffff" stroke="#d3e0e8" stroke-width="1.4"/></g>'
         f'<path d="M{x},{y + band} V{y + 16} A16,16 0 0 1 {x + 16},{y} H{x + w - 16} A16,16 0 0 1 {x + w},{y + 16} V{y + band} Z" fill="{tint}"/>'
         f'<rect x="{x}" y="{y + band - 4}" width="{w}" height="4" fill="{color}"/>')
    r += text(x + w / 2, y + band / 2 + 9, label, 25, color, 700)
    top = y + band + (h - band - len(lines) * (size + 9)) / 2
    for i, l in enumerate(lines):
        r += text(x + w / 2, top + size * .85 + i * (size + 9), l, size, INK)
    return r

P = Path(__file__).parent
MUTED, GREEN, AMBER = '#6b7f8e', '#28674b', '#b38337'
ROW_COLOURS = [BLUE, '#7770a5', AMBER, GREEN]


def node(x, y, w, h, label, sub='', state=''):
    """A participant card; state is '', 'bad' (deviates) or 'down' (stopped)."""
    s = box(x, y, w, h, label, sub)
    if state == 'bad':
        s = s.replace('fill="#f8fbfd" stroke="#c6dbe8"', 'fill="#fdf1f2" stroke="#e3a9ae"').replace(f'fill="{BLUE}"/>', f'fill="{RED}"/>')
        s = s.replace(f'fill="{INK}">', f'fill="{RED}">', 1)
    elif state == 'down':
        s = s.replace('fill="#f8fbfd" stroke="#c6dbe8"', 'fill="#f1f3f5" stroke="#c9d1d8" stroke-dasharray="6 5"').replace(f'fill="{BLUE}"/>', 'fill="#a4b0ba"/>')
        s = s.replace(f'fill="{INK}">', f'fill="{MUTED}">', 1)
    return s


SHADOW = '<filter id="soft" x="-10%" y="-10%" width="120%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#24445c" flood-opacity=".10"/></filter>'


def pill(cx, cy, w, label, tone='plain', size=22, h=56):
    fill, stroke, ink = {'plain': ('#f3f8fb', '#c6dbe8', INK), 'bad': ('#fbeaec', '#e3a5ad', RED),
                         'good': ('#e9f5ee', '#9fcdb1', GREEN), 'note': ('#fff6ea', '#ebcf9f', '#8a5a1c'),
                         'down': ('#f1f3f5', '#c9d1d8', MUTED)}[tone]
    size, h = max(size, 19), max(h, 44)
    return (f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{h / 2}" fill="{fill}" stroke="{stroke}" stroke-width="1.6" filter="url(#soft)"/>'
            + text(cx, cy + size * .36, label, size, ink, 600))


def rows(items, y0=12, h=86, gap=14, title_x=235, sub_x=700, sub_size=22):
    """Concept rows: numbered colour badge, bold term on the left, explanation on the right."""
    s = ''
    for i, item in enumerate(items):
        title, sub = item.split('|', 1)
        y, c = y0 + i * (h + gap), ROW_COLOURS[i % 4]
        s += (f'<rect x="20" y="{y}" width="1000" height="{h}" rx="16" fill="#f6f9fb" stroke="#dfe8ee" filter="url(#soft)"/>'
              f'<rect x="20" y="{y}" width="10" height="{h}" rx="5" fill="{c}"/>')
        s += text(title_x - 10, y + h / 2 + 9, title, 26, c, 700) + text(sub_x, y + h / 2 + 8, sub, max(sub_size, 21))
    return s


def hx(value):
    import hashlib
    return hashlib.sha256(value.encode()).hexdigest()


def hx_pair(a, b):
    """Merkle node: SHA-256 over the 64 concatenated digest bytes, as in crypto-lab.js."""
    import hashlib
    return hashlib.sha256(bytes.fromhex(a + b)).hexdigest()


def hue_colour(h):
    """Same colour as the dot in crypto-lab.js: hsl(first two bytes mod 360, 58%, 46%)."""
    import colorsys
    r, g, b = colorsys.hls_to_rgb((int(h[:4], 16) % 360) / 360, .46, .58)
    return '#%02x%02x%02x' % (round(r * 255), round(g * 255), round(b * 255))


def digest(x, y, h, size=19, anchor='middle', weight=600, label=''):
    """A real digest shown short (abcdef…1234) with its colour dot; equal digests look equal."""
    shown = h[:6] + '…' + h[-4:]
    w = len(label + shown) * size * .6 + size * 1.1
    left = x - w / 2 if anchor == 'middle' else x
    s = f'<circle cx="{left + size * .38}" cy="{y - size * .34}" r="{size * .36}" fill="{hue_colour(h)}"/>'
    t = (f'<text x="{left + size * 1.0}" y="{y}" font-family="Menlo, monospace" font-size="{size}" font-weight="{weight}" fill="{INK}">'
         + (f'<tspan font-family="Arial, sans-serif" fill="{MUTED}">{label}</tspan>' if label else '') + f'{shown}</text>')
    return s + t


# The same toy chain as the simulation (crypto-lab.js): block = number, previous digest, record.
CHAIN_DATA = {5: '50 iz Y na X', 6: '20 iz X na Y', 7: '30 iz F na X', 8: '10 iz Y na F'}


def chain_hashes(data=None):
    data = {**CHAIN_DATA, **(data or {})}
    prev, out = hx('blok 4'), {4: hx('blok 4')}
    for n in sorted(data):
        out[n] = prev = hx(f'blok {n}\nprethodni: {prev}\n{data[n]}')
    return out


def dot(cx, cy, label, state='', r=34):
    fill, stroke, ink = {'': ('#f8fbfd', '#8fb6cd', INK), 'bad': ('#fbeaec', RED, RED),
                         'down': ('#f1f3f5', '#b5c0c8', MUTED), 'sybil': ('#fbeaec', RED, RED)}[state]
    dash = ' stroke-dasharray="5 4"' if state == 'down' else ''
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2.2"{dash}/>' + text(cx, cy + 8, label, 22, ink, 700)


def bracket(x1, x2, y, label, colour=BLUE, up=True, dashed=False):
    d = -14 if up else 14
    dash = ' stroke-dasharray="7 6"' if dashed else ''
    return (f'<path d="M{x1},{y - d} L{x1},{y} L{x2},{y} L{x2},{y - d}" fill="none" stroke="{colour}" stroke-width="2.6"{dash}/>'
            + text((x1 + x2) / 2, y + (-12 if up else 30), label, 19, colour, 600))


def side_arrow(x, y, x2, y2, label, colour=BLUE, side='l', gap=16):
    """Diagonal arrow whose label sits beside the shaft, never on it."""
    import math
    mx, my = (x + x2) / 2, (y + y2) / 2
    dx, dy = x2 - x, y2 - y
    d = math.hypot(dx, dy)
    nx, ny = (-dy / d, dx / d)
    if (side == 'l') != (nx < 0):
        nx, ny = -nx, -ny
    lx, ly = mx + nx * (gap + 8), my + ny * (gap + 8)
    t = text(lx, ly + 6, label, 18, colour, 600).replace('text-anchor="middle"', f'text-anchor="{"end" if side == "l" else "start"}"')
    t = t.replace('<text ', '<text paint-order="stroke" stroke="white" stroke-width="5" stroke-linejoin="round" ')
    return arrow(x, y, x2, y2, color=colour) + t


def line(x, y, x2, y2, colour='#9fb3c2', dash=True):
    return f'<path d="M{x},{y} L{x2},{y2}" stroke="{colour}" stroke-width="2" fill="none"' + (' stroke-dasharray="6 6"' if dash else '') + '/>'


def venn(left, mid, right, cap_l, cap_r, mid_state='good', top='', cap_cols=(INK, INK)):
    mc = RED if mid_state == 'bad' else GREEN
    s = (f'<ellipse cx="385" cy="150" rx="185" ry="105" fill="#e7f3fb" stroke="{BLUE}" stroke-width="2"/>'
         f'<ellipse cx="655" cy="150" rx="185" ry="105" fill="#fff2df" fill-opacity=".75" stroke="{AMBER}" stroke-width="2"/>')
    s += text(300, 158, left, 32, BLUE, 700) + text(520, 158, mid, 32, mc, 700) + text(740, 158, right, 32, AMBER, 700)
    s += text(265, 285, cap_l, 22, cap_cols[0]) + text(775, 285, cap_r, 22, cap_cols[1])
    if top:
        s += text(520, 30, top, 22, mc, 600)
    return s


def seq(lanes, msgs, ends, y0=100, step=44):
    """Message sequence: lanes = [(key, label, state)], msgs = (from, to, label, tone) or ('note', key, label)."""
    xs = {k: 130 + i * (780 / (len(lanes) - 1)) for i, (k, _, _) in enumerate(lanes)}
    s = ''
    for k, label, state in lanes:
        x = xs[k]
        fill, stroke, col = {'': ('#f8fbfd', '#c6dbe8', INK), 'bad': ('#fbeaec', '#e3a5ad', RED)}[state]
        s += f'<rect x="{x - 95}" y="10" width="190" height="54" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>' + text(x, 45, label, 20, col, 600)
        s += line(x, 64, x, y0 + step * len(msgs) - 10)
    y = y0
    for m in msgs:
        if m[0] == 'note':
            s += pill(min(xs[m[1]], 1040 - 135), y - 6, 260, m[2], 'note', 16, 34)
        else:
            a, b, label, tone = m
            x1, x2 = xs[a], xs[b]
            d = 1 if x2 > x1 else -1
            col = RED if tone == 'bad' else BLUE
            s += arrow(x1 + d * 6, y, x2 - d * 8, y, color=col) + text((x1 + x2) / 2 if abs(x2 - x1) < 300 else x1 + d * 150, y - 12, label, 17, col)
        y += step
    for k, (label, tone) in ends.items():
        s += pill(xs[k], y + 18, 220, label, tone, 18, 46)
    return s, y + 60


def export(name, height, body, caption=''):
    # No caption inside the figure (lecturer, 2026-11-27): slide prose and chapter captions carry the message;
    # the caption space is trimmed from the canvas.
    if caption:
        height -= 40
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="{height}" viewBox="0 0 1040 {height}">'
           + markers().replace('</defs>', SHADOW + '</defs>') + f'<rect width="1040" height="{height}" fill="white"/>' + body + '</svg>')
    path = P / f'{name}.hr.svg'
    path.write_text(subscripts(chips(svg)))
    subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', str(path.with_suffix('.pdf')), str(path)], check=True)


def subscripts(svg):
    """Key, signature and digest names get a subscript index: skD, pkD, σD, h7, r8 (lecturer notation, 2026-11-26)."""
    import re
    sub = lambda m: f'{m.group(1)}<tspan baseline-shift="sub" font-size="72%">{m.group(2)}</tspan>'
    svg = re.sub(r'(?<![\w-])(sk|pk|σ)([A-D])(?![\w])', sub, svg)
    return re.sub(r'(?<![\w-])([hr])(\d+)(?![\w\d])', sub, svg)


FIG = {}


def fig(fn):
    FIG[fn.__name__.replace('_', '-')] = fn
    return fn

VIOLET = '#7770a5'


def mono(x, y, value, size=18, colour=INK, weight=400, anchor='middle'):
    """Digests and identifiers in a monospaced face."""
    return (f'<text x="{x}" y="{y}" font-family="Menlo, monospace" font-size="{size}" font-weight="{weight}" '
            f'fill="{colour}" text-anchor="{anchor}">{value}</text>')


CARD_TONES = {'': ('#ffffff', '#a9bdcb', '#e8f1f7', INK), 'note': ('#fffaf2', '#e2bf86', '#fcecd2', '#8a5a1c'),
              'good': ('#f6fbf8', '#9fcdb1', '#e1f2e8', GREEN), 'bad': ('#fffafa', '#e3a9ae', '#fbe4e7', RED)}


def card(x, y, w, h, title, lines, tone='', title_size=23, line_size=20, band=44):
    """A record or block: white card with a tinted title band (records are not nodes)."""
    fill, stroke, head, ink = CARD_TONES[tone]
    s = (f'<g filter="url(#soft)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/></g>'
         f'<path d="M{x + 1},{y + band} V{y + 14} A13,13 0 0 1 {x + 14},{y + 1} H{x + w - 14} A13,13 0 0 1 {x + w - 1},{y + 14} V{y + band} Z" fill="{head}"/>'
         f'<path d="M{x + 1},{y + band} H{x + w - 1}" stroke="{stroke}" stroke-width="1"/>')
    s += text(x + w / 2, y + band / 2 + title_size * .36, title, title_size, ink, 700)
    gap = (h - band - len(lines) * (line_size + 10)) / 2 if lines else 0
    for i, l in enumerate(lines):
        s += text(x + w / 2, y + band + gap + line_size * .9 + i * (line_size + 10), l, line_size, INK)
    return s


def block(x, y, w, n, data, prev, own, tone='', h=178, prev_tone=None):
    """A chain block with real digests: band 'Blok n', previous digest, record, own digest in a footer."""
    fill, stroke, head, ink = CARD_TONES[tone]
    s = card(x, y, w, h, f'Blok {n}', [], tone)
    s += text(x + 18, y + 74, 'prethodni', 18, MUTED, 600).replace('text-anchor="middle"', 'text-anchor="start"')
    s += digest(x + 18, y + 101, prev, 20, 'start')
    if prev_tone == 'bad':
        s += f'<rect x="{x + 10}" y="{y + 82}" width="{w - 20}" height="27" rx="6" fill="none" stroke="{RED}" stroke-width="2"/>'
    s += text(x + w / 2, y + 136, data, 23, ink if tone else INK, 700)
    s += f'<path d="M{x + 1},{y + h - 34} H{x + w - 1} V{y + h - 14} A13,13 0 0 1 {x + w - 14},{y + h - 1} H{x + 14} A13,13 0 0 1 {x + 1},{y + h - 14} Z" fill="#f4f7f9"/>'
    s += digest(x + w / 2, y + h - 10, own, 18, 'middle', 600, f'h{n} = ')
    return s


def chain(x0, y, blocks, w=300, gap=40, h=178, tones=None, cuts=(), bad_prev=()):
    """blocks = [(n, data, prev, own)] left to right; each block points back to its predecessor."""
    s = ''
    for i, (n, data, prev, own) in enumerate(blocks):
        x = x0 + i * (w + gap)
        s += block(x, y, w, n, data, prev, own, (tones or {}).get(i, ''), h, 'bad' if i in bad_prev else None)
        if i:
            ay = y + 95
            s += arrow(x - 2, ay, x - gap + 6, ay, color=MUTED)
            if i in cuts:
                s += cut(x - gap / 2, ay - 28, 13)
    return s


@fig
def recap_votes():
    s = node(30, 20, 260, 110, 'D', 'glasa') + node(750, 20, 260, 110, 'B', 'broji glasove')
    s += arrow(300, 75, 740, 75, color=BLUE) + text(520, 58, '„DA za tx1 · v7”', 24, BLUE, 700)
    s += pill(270, 200, 480, 'Je li poruka stvarno od D?', 'note', 23, 62)
    s += pill(770, 200, 480, 'Je li zapis kasnije promijenjen?', 'note', 23, 62)
    return 245, s, ''


@fig
def two_questions():
    s = panel(20, 10, 490, 230, 'Tko je poslao poruku?', 'digitalni potpis: svatko može provjeriti, samo vlasnik ključa može potpisati')
    s += panel(530, 10, 490, 230, 'Je li zapis mijenjan?', 'sažetak i povezani zapisi: svaka izmjena postaje vidljiva', AMBER)
    return 255, s, ''


@fig
def vote_state():
    # A vote is a pair (previous state, proposal); sending the state with every vote is the naive cost
    # (lecturer, 2026-12-02). Illustrative 1 TB state; tx1 is the real 17-byte string "tx1: 80 iz F na X".
    s = text(20, 34, 'glas „DA za tx1 · v7” = prethodno stanje + prijedlog', 23, INK, 700).replace('text-anchor="middle"', 'text-anchor="start"', 1)
    s += f'<rect x="20" y="56" width="960" height="78" rx="10" fill="#e6f1f8" stroke="{BLUE}" stroke-width="2"/>'
    s += text(500, 104, 'v7: cijelo prethodno stanje · 1 TB', 24, BLUE, 700)
    s += f'<rect x="984" y="56" width="5" height="78" fill="{AMBER}"/>'
    s += line(986, 140, 986, 168, AMBER, dash=False) + text(1005, 190, 'tx1 · 17 B', 20, AMBER, 700).replace('text-anchor="middle"', 'text-anchor="end"', 1)
    s += pill(255, 240, 470, '1 glas ≈ 1 TB: 2 h 13 min uz 1 Gbit/s', 'note', 22, 60)
    s += pill(770, 240, 520, 'n = 4, svatko svima: 12 glasova = 12 TB', 'bad', 22, 60)
    return 285, s, ''


@fig
def naive_compare():
    s = node(10, 20, 220, 120, 'B', 'v7 · 1 TB') + node(810, 20, 220, 120, 'D', 'v7 · 1 TB')
    s += arrow(240, 60, 800, 60, color=MUTED) + text(520, 44, 'pošalji cijelo stanje: 1 TB', 21, MUTED, 600)
    s += arrow(240, 106, 800, 106, color=GREEN) + text(520, 138, 'pošalji 32 bajta: otisak stanja', 21, GREEN, 700)
    s += pill(520, 215, 1000, 'isti otisak → isto stanje, ako nitko ne može pronaći dva različita stanja s istim otiskom', 'plain', 21, 60)
    return 255, s, ''


@fig
def hash_function():
    s = pill(180, 60, 330, 'tx1: 80 iz F na X', 'plain', 22, 60)
    s += pill(180, 175, 330, 'cijelo stanje v7, 1 TB', 'plain', 22, 60)
    s += f'<g filter="url(#soft)"><rect x="420" y="40" width="190" height="155" rx="18" fill="#f1f0f8" stroke="{VIOLET}" stroke-width="2.2"/></g>'
    s += text(515, 112, 'H', 44, VIOLET, 700) + text(515, 150, 'SHA-256', 20, VIOLET, 700)
    s += arrow(348, 60, 412, 90) + arrow(348, 175, 412, 145) + arrow(618, 90, 680, 60) + arrow(618, 145, 680, 175)
    s += digest(700, 68, hx('tx1: 80 iz F na X'), 22, 'start', 700) + text(700, 96, '32 bajta = 256 bitova', 19, MUTED).replace('text-anchor="middle"', 'text-anchor="start"')
    s += text(700, 183, 'drugi niz, 64 heks. znaka', 22, INK, 700).replace('text-anchor="middle"', 'text-anchor="start"') + text(700, 211, 'također 32 bajta', 19, MUTED).replace('text-anchor="middle"', 'text-anchor="start"')
    return 235, s, ''


@fig
def avalanche():
    s = ''
    for i, (pre, d, post, h) in enumerate([('tx1: ', '8', '0 iz F na X', 'f2588032383610c3020ceea8…'),
                                          ('tx1: ', '9', '0 iz F na X', '15a7e2911807451b62eaf207…')]):
        y = 60 + i * 95
        s += f'<text x="70" y="{y}" font-family="Menlo, monospace" font-size="21" fill="{INK}">{pre}<tspan fill="{AMBER}" font-weight="700">{d}</tspan>{post}</text>'
        s += arrow(390, y - 7, 450, y - 7, color=MUTED)
        s += mono(470, y, h, 21, INK, 700, 'start')
    s += text(520, 240, 'promijenjen jedan znak ulaza → 120 od 256 bitova sažetka drukčije', 19, INK, 600)
    return 300, s, 'SHA-256, prvih 24 od 64 heksadekadska znaka'


@fig
def hash_properties():
    items = ['Jednosmjernost|iz zadanog sažetka neizvedivo je pronaći ulaz', 'Otpornost na podmetanje|za zadani ulaz neizvedivo je pronaći drugi s istim sažetkom', 'Otpornost na kolizije|neizvedivo je pronaći bilo koja dva ulaza s istim sažetkom']
    return 12 + len(items) * 100 + 4, rows(items, title_x=225, sub_x=700), ''


@fig
def sha1_collision():
    s = panel(20, 10, 490, 230, 'SHA-1 (1995)', '2017: dvije različite PDF datoteke s istim sažetkom (Stevens et al.)', RED)
    s += panel(530, 10, 490, 230, 'SHA-256', 'kolizija nije poznata; za njezin bi pronalazak trebalo oko 2¹²⁸ pokušaja (NIST)', GREEN)
    return 255, s, ''


@fig
def hash_limits():
    s = panel(10, 10, 330, 270, 'Ne skriva pogodiv ulaz', 'iznos je 80 ili 60? izračunaj oba sažetka i usporedi', AMBER, 22)
    s += panel(355, 10, 330, 270, 'Ne kaže tko', 'isti sažetak može izračunati bilo tko', AMBER, 22)
    s += panel(700, 10, 330, 270, 'Ne određuje povijest', 'dvije različite povijesti imaju dva ispravna sažetka; koja je prihvaćena, sažetak ne kaže', AMBER, 22)
    return 295, s, ''


@fig
def naive_list():
    s = ''
    for i, (t, amt, tone) in enumerate([('zapis 6', '20 iz X na Y', ''), ('zapis 7', '50 iz F na X', 'note'), ('zapis 8', '10 iz Y na F', '')]):
        x = 20 + i * 340
        s += card(x, 10, 320, 110, t, [amt], tone, line_size=22)
        s += digest(x + 160, 158, hx(t + amt), 19)
        s += text(x + 160, 196, 'provjera ✓', 21, GREEN, 700)
    s += pill(520, 250, 1000, 'napadač promijeni zapis 7 (bilo je 30) i upiše njegov novi sažetak', 'note', 21, 56)
    return 290, s, ''


def block_lines(n, data):
    return [f'prethodni: h{n - 1}', data]


@fig
def hash_chain():
    h = chain_hashes()
    s = chain(30, 20, [(n, CHAIN_DATA[n], h[n - 1], h[n]) for n in (6, 7, 8)])
    s += text(520, 240, 'ista boja = isti sažetak', 21, MUTED, 600)
    return 255, s, ''


@fig
def tamper_steps():
    h, t = chain_hashes(), chain_hashes({7: '50 iz F na X'})
    label = lambda y, v: text(30, y, v, 19, MUTED, 700).replace('text-anchor="middle"', 'text-anchor="start"')
    s = label(28, 'prije')
    s += chain(30, 40, [(n, CHAIN_DATA[n], h[n - 1], h[n]) for n in (6, 7, 8)])
    s += label(262, 'nakon izmjene bloka 7')
    s += chain(30, 274, [(6, CHAIN_DATA[6], h[5], h[6]), (7, '50 iz F na X', h[6], t[7]), (8, CHAIN_DATA[8], h[7], h[8])],
               tones={1: 'note'}, cuts=(2,), bad_prev=(2,))
    s += text(710, 486, 'blok 8 i dalje nosi stari h7: veza ne vrijedi', 20, RED, 700)
    return 500, s, ''


@fig
def head_hash():
    h8 = chain_hashes()[8]
    s = node(30, 30, 300, 120, 'B', 'pamti vrh') + node(710, 30, 300, 120, 'D', 'pamti vrh')
    s += digest(180, 186, h8, 20) + digest(860, 186, h8, 20)
    s += arrow(340, 90, 700, 90, color=GREEN) + text(520, 74, 'usporedi 32 bajta', 21, GREEN, 700)
    s += pill(520, 262, 900, 'isti h8 → isti blok 8 → isti h7 u njemu → … → ista cijela povijest', 'good', 21, 58)
    return 310, s, ''


@fig
def tamper_evident():
    s = panel(20, 10, 490, 240, 'D pamti stari vrh h8', 'napadač ponudi novu povijest s vrhom h8′ ≠ h8: D odmah vidi izmjenu', GREEN)
    s += panel(530, 10, 490, 240, 'nitko ne pamti stari vrh', 'napadač preračuna blokove 7 i 8: nova povijest je ispravno povezana', RED)
    return 265, s, ''


def tree(highlight=None):
    """Four leaves tx3..tx6 with real digests; highlight = (proof_ids, computed_ids)."""
    proof, comp = highlight or ((), ())
    txt = {3: 'tx3: 20 iz X na Y', 4: 'tx4: 10 iz Y na F', 5: 'tx5: 5 iz X na F', 6: 'tx6: 15 iz Y na X'}
    d = {f'h{i}': hx(t) for i, t in txt.items()}
    d['h34'], d['h56'] = hx_pair(d['h3'], d['h4']), hx_pair(d['h5'], d['h6'])
    d['r'] = hx_pair(d['h34'], d['h56'])
    pos = {'h3': (140, 250), 'h4': (390, 250), 'h5': (650, 250), 'h6': (900, 250),
           'h34': (265, 145), 'h56': (775, 145), 'r': (520, 45)}
    label = {'h3': 'h3', 'h4': 'h4', 'h5': 'h5', 'h6': 'h6', 'h34': 'h34 = H(h3 ‖ h4)', 'h56': 'h56 = H(h5 ‖ h6)', 'r': 'korijen'}
    s = ''
    for a, b in (('h3', 'h34'), ('h4', 'h34'), ('h5', 'h56'), ('h6', 'h56'), ('h34', 'r'), ('h56', 'r')):
        (x1, y1), (x2, y2) = pos[a], pos[b]
        hot = a in comp and b in comp
        s += line(x1, y1 - 30, x2, y2 + 30, AMBER if hot else '#b3c4d0', False).replace('stroke-width="2"', f'stroke-width="{3.5 if hot else 2.2}"')
    for k, (x, y) in pos.items():
        tone = 'good' if k in proof else 'note' if k in comp else 'plain'
        w = 300 if k == 'r' else 250 if len(k) > 2 else 215
        fill, stroke = {'plain': ('#f3f8fb', '#b9d0df'), 'good': ('#e6f4ec', GREEN), 'note': ('#fff1dc', AMBER)}[tone]
        s += f'<rect x="{x - w / 2}" y="{y - 33}" width="{w}" height="68" rx="18" fill="{fill}" stroke="{stroke}" stroke-width="{2.2 if tone != "plain" else 1.5}" filter="url(#soft)"/>'
        s += text(x, y - 7, label[k], 21, INK, 700) + digest(x, y + 22, d[k], 18, 'middle', 400)
    for i in (3, 4, 5, 6):
        x = pos[f'h{i}'][0]
        s += line(x, 280, x, 304, '#b3c4d0', False)
        s += pill(x, 330, 200, txt[i], 'note' if f'h{i}' in comp else 'plain', 17, 46).replace(f'fill="{INK}"', 'fill="#8a5a1c"')
    return s


@fig
def many_tx():
    s = card(20, 10, 440, 270, 'Blok 9', ['tx3: 20 iz X na Y', 'tx4: 10 iz Y na F', 'tx5: 5 iz X na F', 'tx6: 15 iz Y na X', '… i još 1000 drugih'], line_size=22)
    s += node(720, 85, 300, 120, 'Klijent', 'je li tx5 u bloku 9?')
    s += arrow(710, 145, 470, 145, color=MUTED) + text(590, 128, 'preuzmi sve?', 21, MUTED, 700)
    return 295, s, ''


@fig
def merkle_tree():
    return 370, tree(), ''


@fig
def merkle_proof():
    return 370, tree((('h6', 'h34'), ('h5', 'h56', 'r'))), ''


@fig
def shared_secret():
    s = node(10, 15, 220, 110, 'D', 'zna ključ K') + node(810, 15, 220, 110, 'B', 'zna isti ključ K') + node(410, 165, 220, 110, 'C', 'treća strana')
    s += arrow(240, 70, 800, 70, color=BLUE) + text(520, 52, '„DA za tx1” + oznaka izračunata s K', 21, BLUE, 700)
    s += arrow(900, 133, 640, 215, color=RED)
    s += text(835, 232, '„DA za tx2” + ispravna oznaka', 21, RED, 700) + text(835, 262, 'B tvrdi da je poruka od D', 21, RED, 600)
    s += pill(520, 325, 1000, 'oznaku su mogli izraditi i D i B: C ne može znati tko je izradio poruku', 'note', 22, 58)
    return 360, s, ''


@fig
def keys():
    s = node(20, 20, 300, 120, 'D', 'čuva privatni ključ skD')
    s += card(720, 10, 300, 150, 'Popis članova', ['A: pkA   B: pkB', 'C: pkC   D: pkD'], line_size=22)
    s += pill(250, 230, 470, '1. potpiši(skD, poruka) → σ', 'plain', 22, 60)
    s += pill(790, 230, 470, '2. provjeri(pkD, poruka, σ) → da / ne', 'plain', 22, 60)
    s += arrow(488, 230, 552, 230)
    s += text(250, 292, 'samo D', 20, MUTED, 700) + text(790, 292, 'bilo tko s popisom', 20, MUTED, 700)
    return 310, s, ''


@fig
def signed_vote():
    s = card(20, 10, 480, 140, 'Poruka od D', ['„DA za tx1 · v7 · krug 3”', 'potpis σD'], 'good', line_size=22)
    s += card(540, 10, 480, 140, 'Ista poruka, izmijenjena', ['„DA za tx2 · v7 · krug 3”', 'isti potpis σD'], 'note', line_size=22)
    s += pill(260, 210, 440, 'B: provjeri(pkD, …) → da ✓', 'good', 22, 60)
    s += pill(780, 210, 440, 'B: provjeri(pkD, …) → ne ✗', 'bad', 22, 60)
    return 250, s, ''


@fig
def sig_guarantees():
    items = ['Izvor|poruku je potpisao vlasnik privatnog ključa skD', 'Cjelovitost|poruka nije mijenjana nakon potpisivanja', 'Neporecivost|D ne može poreći potpis pred trećom stranom']
    return 12 + len(items) * 100 + 4, rows(items, title_x=180, sub_x=640), ''


@fig
def sig_limits():
    s = panel(10, 10, 330, 300, 'Dvoličnost', 'A za isto stanje i isti krug potpiše i „DA za tx1” i „DA za tx2”: potpis to ne sprječava, ali dva potpisa dokazuju laž', RED, 21)
    s += panel(355, 10, 330, 300, 'Čiji je ključ?', 'potpis kaže „vlasnik pkD”; da je to organizacija D, kaže popis članova', AMBER, 21)
    s += panel(700, 10, 330, 300, 'Ukraden ključ', 'tko ima skD, potpisuje kao D; potpis to ne može otkriti', AMBER, 21)
    return 325, s, ''


@fig
def replay():
    s = card(20, 10, 450, 120, 'Krug 3', ['D potpiše „DA: 80 iz F na X”'], 'good', line_size=22)
    s += card(570, 10, 450, 120, 'Krug 5', ['napadač ponovno pošalje istu poruku'], 'note', line_size=22)
    s += arrow(480, 70, 560, 70, color=RED)
    s += pill(520, 190, 1000, 'potpis je i dalje ispravan → druga isplata od 80?', 'bad', 23, 60)
    s += pill(520, 268, 1000, 'popravak: poruka navodi stanje i krug, „DA za tx1 · v7 · krug 3”', 'good', 23, 60)
    return 310, s, ''


@fig
def tx_record():
    s = card(290, 10, 460, 300, 'TRANSAKCIJA tx1', ['iz: F', 'na: X', 'iznos: 80', 'osnova: v7', 'potpis: σB (predlaže B)'], 'note', line_size=23)
    return 325, s, ''


@fig
def block_structure():
    h = chain_hashes()
    s = f'<g filter="url(#soft)"><rect x="230" y="10" width="560" height="330" rx="18" fill="#ffffff" stroke="#a9bdcb" stroke-width="1.8"/></g>'
    s += text(510, 46, 'Blok 8', 25, INK, 700)
    s += f'<rect x="255" y="64" width="510" height="140" rx="12" fill="#f1f0f8" stroke="{VIOLET}" stroke-width="1.6"/>'
    s += text(510, 90, 'ZAGLAVLJE', 15, VIOLET, 700)
    s += text(510, 122, 'broj: 8', 20, INK)
    s += digest(510, 154, h[7], 19, 'middle', 400, 'prethodni h7: ')
    s += text(510, 186, 'korijen transakcija: r8', 20, INK)
    s += f'<rect x="255" y="218" width="510" height="102" rx="12" fill="#fff6ea" stroke="#ebcf9f" stroke-width="1.6"/>'
    s += text(510, 244, 'TIJELO', 15, '#8a5a1c', 700) + text(510, 284, 'tx1, … (lista transakcija)', 20, INK)
    s += text(830, 128, 'h8 = H(zaglavlje)', 21, VIOLET, 700).replace('text-anchor="middle"', 'text-anchor="start"') + arrow(822, 134, 772, 134, color=VIOLET)
    s += text(830, 260, 'r8 = Merkleov', 21, '#8a5a1c', 700).replace('text-anchor="middle"', 'text-anchor="start"')
    s += text(830, 286, 'korijen tijela', 21, '#8a5a1c', 700).replace('text-anchor="middle"', 'text-anchor="start"') + arrow(822, 268, 772, 268, color=AMBER)
    return 350, s, ''


@fig
def replicated_state():
    s = ''
    for i, k in enumerate('ABCD'):
        x = 15 + i * 255
        s += node(x, 10, 245, 110, k, 'replika')
        s += pill(x + 122, 160, 240, 'v7 + blok 8 → v8', 'plain', 21, 56)
    s += pill(520, 245, 1000, 'isto početno stanje, isti blokovi, isto pravilo → isto stanje', 'good', 23, 60)
    return 285, s, ''


@fig
def old_block_change():
    steps = [('1', 'promijenjena transakcija u bloku 7', 'note'), ('2', 'korijen r7 drukčiji → h7 drukčiji', 'note'),
             ('3', 'blok 8 sadrži stari h7 → veza ne vrijedi ✗', 'bad'), ('4', 'popravak bloka 8 mijenja h8 → vrh drukčiji ✗', 'bad'),
             ('5', 'potpisi i glasovi za stari blok 7 ne odgovaraju novom ✗', 'bad')]
    s = ''
    for i, (n, l, tone) in enumerate(steps):
        s += pill(520, 36 + i * 70, 960, f'{n}. {l}', tone, 23, 58)
    return 36 + 4 * 70 + 36, s, ''


@fig
def immutability():
    items = ['Otkriva|izmjenu vidi svatko tko pamti stari vrh', 'Ne sprječava|tko kontrolira sve kopije, može prepisati sve blokove', 'Uvjet|članovi se slažu koji je vrh važeći']
    return 12 + len(items) * 100 + 4, rows(items, title_x=170, sub_x=630), ''


@fig
def fork():
    h7 = chain_hashes()[7]
    a, b = hx(f'blok 8a\nprethodni: {h7}\ntx1: 80 iz F na X'), hx(f'blok 8b\nprethodni: {h7}\ntx2: 60 iz F na Y')
    s = card(30, 110, 250, 150, 'Blok 7', ['stanje v7', 'fond: 100'])
    s += digest(155, 290, h7, 17, 'middle', 400, 'h7 = ')
    for y, name, who, tx, hh in ((10, '8a', 'B', 'tx1: 80 iz F na X', a), (215, '8b', 'C', 'tx2: 60 iz F na Y', b)):
        s += card(420, y, 340, 160, f'Blok {name} (predložio {who})', [tx, 'prethodni h7 ✓ · potpis ✓'])
        s += digest(590, y + 190, hh, 16, 'middle', 400)
    s += arrow(412, 90, 288, 165, color=MUTED) + arrow(412, 290, 288, 210, color=MUTED)
    s += text(905, 180, '80 + 60 = 140', 26, RED, 700) + text(905, 214, 'iz fonda od 100', 20, RED, 600)
    return 420, s, ''


@fig
def choose_history():
    s = panel(20, 10, 490, 240, 'Poznati članovi', 'kvorum 2f + 1 potpisanih glasova bira jedan blok 8 (predavanje 02)', GREEN)
    s += panel(530, 10, 490, 240, 'Otvorena mreža', 'nema popisa javnih ključeva: tko tada bira? (predavanje 04)', AMBER)
    return 265, s, ''


@fig
def counter():
    items = ['„Nepromjenjiv”|stari vrh nitko ne pamti: preračunata povijest prolazi', '„Potpisano, dakle valjano”|C potpiše tx2 kad je u fondu samo 20; potpis ispravan', '„Sažetak skriva iznos”|80 ili 60: izračunaj oba i usporedi']
    return 12 + len(items) * 100 + 4, rows(items, title_x=210, sub_x=680, sub_size=21), ''


@fig
def recap():
    items = ['Sažetak|kratak otisak; izmjena ulaza postaje vidljiva', 'Povezani zapisi|sažetak vrha obvezuje cijelu povijest', 'Potpis|tko je poslao i da nije mijenjano, uz poznat pkD', 'Blockchain|replicirano stanje; povijest bira konsenzus']
    return 12 + len(items) * 100 + 4, rows(items, title_x=200, sub_x=650), ''


@fig
def next_question():
    s = pill(520, 50, 1000, 'Tko smije dodati sljedeći blok kad nema popisa članova?', 'plain', 26, 72)
    s += text(520, 142, 'glasanje po ključevima ne radi: ključeve može stvarati bilo tko (Sybil)', 23, INK)
    s += text(520, 190, 'predavanje 04: otvorena mreža bira povijest bez popisa članova', 23, BLUE, 700)
    return 215, s, ''


if __name__ == '__main__':
    for name, fn in FIG.items():
        height, body, caption = fn()
        export(name, height, body, caption)
    print('Exported', len(FIG), 'SVG/PDF pairs')
