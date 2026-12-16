"""Original editable BA 07 illustrations, exported to SVG and vector PDF.

Helpers copied from BA 03 (2026-11-27) so the lectures share one visual grammar.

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
    return re.sub(r'(?<![\w-])([hru])(\d+)(?![\w\d])', sub, svg)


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



TEAL, TEAL_BG = '#2f8577', '#e4f4f1'


def utxo(cx, cy, name, amount, owner, w=230, h=56, spent=False, new=False):
    """An unspent output: teal pill 'u1 · 100 · F'; spent outputs are grey and struck through."""
    fill, stroke, ink = ('#f1f3f5', '#c9d1d8', MUTED) if spent else ('#d9f0eb', TEAL, TEAL) if new else (TEAL_BG, '#8cc7bc', TEAL)
    s = (f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{h / 2}" fill="{fill}" stroke="{stroke}" stroke-width="{2.2 if new else 1.6}" filter="url(#soft)"/>'
         + text(cx, cy + 8, f'{name} · {amount} · {owner}', 22, ink, 700))
    if spent:
        s += f'<path d="M{cx - w / 2 + 18},{cy} H{cx + w / 2 - 18}" stroke="{MUTED}" stroke-width="2.4"/>'
    return s


def label(x, y, value, size=19, colour=MUTED, weight=700, anchor='start'):
    return text(x, y, value, size, colour, weight).replace('text-anchor="middle"', f'text-anchor="{anchor}"')


def mini_block(x, y, w, title, sub='', tone='', h=96):
    return card(x, y, w, h, title, [sub] if sub else [], tone, title_size=21, line_size=19, band=40)


CARD_TONES['acct'] = ('#ffffff', '#b5a0d4', '#f0ebfa', '#594079')
CARD_TONES['tx'] = ('#fffaf2', '#e2bf86', '#fcecd2', '#8a5a1c')
SLATE = '#3d5568'


def kv(x, y, w, k, v, size=20, vcol=INK, kcol=MUTED, mono_v=False):
    """Key on the left, value right-aligned: one field of a record."""
    s = label(x, y, k, size, kcol, 400)
    if mono_v:
        return s + mono(x + w, y, v, size - 1, vcol, 600, 'end')
    return s + label(x + w, y, v, size, vcol, 700, 'end')


def record(x, y, w, title, fields, tone='', size=20, step=34, band=46, h=None):
    h = h or band + 18 + len(fields) * step
    s = card(x, y, w, h, title, [], tone, title_size=22, band=band)
    for i, (k, v) in enumerate(fields):
        s += kv(x + 18, y + band + 32 + i * step, w - 36, k, v, size)
    return s


def tag(cx, cy, value, colour=INK, size=19, w=None, fill='#ffffff'):
    w = w or len(value) * size * .56 + 26
    return (f'<rect x="{cx - w / 2}" y="{cy - size * .9}" width="{w}" height="{size * 1.7}" rx="{size * .85}" fill="{fill}" stroke="{colour}" stroke-width="1.6"/>'
            + text(cx, cy + size * .35, value, size, colour, 700))


CARD_TONES['acct'] = ('#ffffff', '#b5a0d4', '#f0ebfa', '#594079')
CARD_TONES['tx'] = ('#fffaf2', '#e2bf86', '#fcecd2', '#8a5a1c')
SLATE = '#3d5568'


def kv(x, y, w, k, v, size=20, vcol=INK, kcol=MUTED, mono_v=False):
    """Key on the left, value right-aligned: one field of a record."""
    s = label(x, y, k, size, kcol, 400)
    if mono_v:
        return s + mono(x + w, y, v, size - 1, vcol, 600, 'end')
    return s + label(x + w, y, v, size, vcol, 700, 'end')


def record(x, y, w, title, fields, tone='', size=20, step=34, band=46, h=None):
    h = h or band + 18 + len(fields) * step
    s = card(x, y, w, h, title, [], tone, title_size=22, band=band)
    for i, (k, v) in enumerate(fields):
        s += kv(x + 18, y + band + 32 + i * step, w - 36, k, v, size)
    return s


def tag(cx, cy, value, colour=INK, size=19, w=None, fill='#ffffff'):
    w = w or len(value) * size * .56 + 26
    return (f'<rect x="{cx - w / 2}" y="{cy - size * .9}" width="{w}" height="{size * 1.7}" rx="{size * .85}" fill="{fill}" stroke="{colour}" stroke-width="1.6"/>'
            + text(cx, cy + size * .35, value, size, colour, 700))




@fig
def recap_0506():
    s = panel(20, 10, 320, 230, 'Predavanje 05', '', BLUE, 21)
    s += text(180, 100, 'pseudokod ugovora', 20, INK, 700) + text(180, 140, 'instrukcije EVM-a', 20, INK) + text(180, 180, 'gas, izvješće', 20, MUTED, 600)
    s += panel(360, 10, 320, 230, 'Predavanje 06', '', GREEN, 21)
    s += text(520, 100, 'predlagatelj bira', 20, INK, 700) + text(520, 140, 'redoslijed transakcija', 20, INK) + text(520, 180, 'finalnost nakon ~13 min', 20, MUTED, 600)
    s += panel(700, 10, 320, 230, 'Predavanje 07', '', VIOLET, 21)
    s += text(860, 100, 'stvarni jezik: Solidity', 20, INK, 700) + text(860, 140, 'prevođenje, postavljanje', 20, INK) + text(860, 180, 'pozivi iz alata', 20, MUTED, 600)
    return 255, s, ''


@fig
def toolchain():
    steps = [('Registar.sol', 'izvorni kod', 'plain'), ('kompajler solc', 'provjera i prevođenje', 'note'),
             ('bajtni kod + ABI', 'za EVM i za alate', 'plain'), ('tx stvaranja', 'polje to je prazno', 'note'), ('adresa ugovora', 'kod je sada na lancu', 'good')]
    s = ''
    for i, (t, sub_, tone) in enumerate(steps):
        x = 112 + i * 204
        s += pill(x, 60, 190, t, tone, 18, 58) + text(x, 120, sub_, 17, MUTED, 600)
        if i < 4:
            s += arrow(x + 96, 60, x + 108, 60, color=MUTED)
    s += label(20, 185, 'ABI (Application Binary Interface) opisuje funkcije i događaje: alati iz njega znaju kako kodirati poziv', 19, MUTED, 600)
    return 205, s, ''


@fig
def anatomy():
    items = ['Varijable stanja|trajno u pohrani ugovora: saldo, radovi',
             'Događaji|zapisi u izvješću transakcije za vanjske alate',
             'Greške|imenovani razlozi poništavanja s podacima',
             'Modifikatori|zajednička provjera prije tijela funkcije',
             'Funkcije|provjeravaju pravila i mijenjaju ili čitaju stanje']
    return 12 + len(items) * 100 + 4, rows(items, title_x=200, sub_x=650), ''


@fig
def types():
    f = [('uint256 (cijeli broj ≥ 0)', '0'), ('bool', 'false'), ('address (20 bajtova)', '0x0000…0000'), ('bytes32 (npr. sažetak)', '0x00…00'), ('string', '"" (prazan)')]
    s = record(20, 10, 600, 'TIP  →  ZADANA VRIJEDNOST', f, '', 21, 42)
    s += panel(660, 10, 360, 266, 'Nema „undefined”', '', AMBER, 21)
    s += text(840, 110, 'svaka varijabla', 20, INK, 700) + text(840, 145, 'ima vrijednost', 20, INK, 700)
    s += text(840, 195, 'neupisano = sve nule', 20, MUTED, 600)
    return 290, s, ''


@fig
def call_vs_tx():
    s = panel(20, 10, 490, 300, 'Poziv za čitanje (view)', '', BLUE, 21)
    for i, t in enumerate(('izvršava ga jedan čvor', 'nije potpisan, ne ide u blok', 'korisnik ne plaća gas', 'stanje se ne mijenja', 'odgovor odmah')):
        s += text(265, 100 + i * 40, t, 20, INK, 700 if i == 3 else 400)
    s += panel(530, 10, 490, 300, 'Transakcija', '', AMBER, 21)
    for i, t in enumerate(('izvršavaju je svi čvorovi', 'potpisana, ulazi u blok', 'plaća se gas', 'stanje se mijenja', 'rezultat u izvješću')):
        s += text(775, 100 + i * 40, t, 20, INK, 700 if i == 3 else 400)
    return 325, s, ''


@fig
def revert_flow():
    s = pill(110, 60, 190, 'poziv isplati', 'plain', 19, 56)
    s += arrow(208, 60, 262, 60, color=MUTED)
    s += pill(380, 60, 220, 'require: iznos ≤ saldo', 'note', 19, 56)
    s += arrow(492, 40, 560, 0 + 20, color=GREEN) + arrow(492, 80, 560, 140, color=RED)
    s += pill(770, 20, 410, 'da: promjene pohrane, događaj', 'good', 19, 52)
    s += pill(770, 140, 410, 'ne: REVERT, sve promjene poništene', 'bad', 19, 52)
    s += label(20, 215, 'poništavanje vraća stanje poziva, ali iskorišteni gas se plaća (predavanje 05)', 19, MUTED, 600)
    return 265, f'<g transform="translate(0,30)">{s}</g>', ''


@fig
def registry_problem():
    s = ''
    for i, (n, sub_) in enumerate((('A', 'muzej'), ('B', 'galerija'), ('C', 'umjetnička udruga'))):
        s += node(20 + i * 345, 20, 315, 100, f'Organizacija {n}', sub_)
    s += pill(520, 175, 1000, 'tko je prvi zapisao koji rad i tko ga sada drži?', 'plain', 22, 56)
    s += pill(520, 250, 1000, 'bez upravitelja registra kojemu moraju vjerovati sve tri organizacije', 'note', 20, 50)
    return 285, s, ''


@fig
def proves():
    s = panel(20, 10, 490, 290, 'Lanac dokazuje', '', GREEN, 21)
    for i, t in enumerate(('adresa A zapisala je sažetak H', 'u bloku određenog vremena', 'nitko nije zapisao H prije', 'tko je danas zapisani vlasnik')):
        s += text(265, 105 + i * 44, t, 20, INK)
    s += panel(530, 10, 490, 290, 'Lanac ne dokazuje', '', RED, 21)
    for i, t in enumerate(('da je A autor rada', 'da je naziv istinit', 'da datoteka i dalje postoji', 'tko stoji iza adrese A')):
        s += text(775, 105 + i * 44, t, 20, INK)
    return 315, s, ''


@fig
def struct_rad():
    f = [('vlasnik', 'address'), ('sazetak', 'bytes32'), ('naziv', 'string'), ('vrijeme', 'uint256')]
    s = record(20, 10, 470, 'struct Rad', f, 'acct', 22, 44)
    f2 = [('vlasnik', '0xA1… (A)'), ('sazetak', '0xde4d…bf40'), ('naziv', '„Plakat izložbe”'), ('vrijeme', '1 796 810 400')]
    s += record(550, 10, 470, 'radovi[1]', f2, '', 21, 44)
    s += arrow(498, 120, 542, 120, color=MUTED)
    s += label(20, 275, 'struct je vlastiti tip: polja se čitaju i pišu kao radovi[1].vlasnik', 19, MUTED, 600)
    return 295, s, ''


@fig
def mapping():
    s = label(20, 30, 'mapping(uint256 => Rad) radovi', 21, INK, 700)
    for i, (k, v, tone) in enumerate((('1', 'A · Plakat izložbe', ''), ('2', 'B · Katalog 2026.', ''), ('7', 'nikad upisano: 0x0…0 · "" · 0', 'note'))):
        y = 60 + i * 78
        s += tag(80, y + 28, f'ključ {k}', BLUE, 20, 130)
        s += arrow(150, y + 28, 200, y + 28, color=MUTED)
        s += card(210, y, 540, 58, v, [], tone, 20, 20, 58)
    s += panel(780, 50, 240, 230, 'Nema', '', AMBER, 20)
    s += text(900, 135, 'popisa ključeva', 19, INK) + text(900, 170, 'duljine', 19, INK) + text(900, 205, 'petlje po svima', 19, INK)
    s += label(20, 310, 'zato pamtimo brojRadova i idPoSazetku: što trebamo pronaći, moramo sami zapisati', 19, MUTED, 600)
    return 325, s, ''


@fig
def data_locations():
    s = panel(20, 10, 320, 250, 'storage', '', BLUE, 22)
    s += text(180, 100, 'pohrana ugovora', 20, INK, 700) + text(180, 140, 'traje između transakcija', 19, INK) + text(180, 180, 'skupa za pisanje', 19, MUTED, 600)
    s += panel(360, 10, 320, 250, 'memory', '', VIOLET, 22)
    s += text(520, 100, 'privremena memorija', 20, INK, 700) + text(520, 140, 'traje do kraja poziva', 19, INK) + text(520, 180, 'može se mijenjati', 19, MUTED, 600)
    s += panel(700, 10, 320, 250, 'calldata', '', AMBER, 22)
    s += text(860, 100, 'podaci poziva', 20, INK, 700) + text(860, 140, 'argumenti funkcije', 19, INK) + text(860, 180, 'samo za čitanje', 19, MUTED, 600)
    return 275, s, ''


@fig
def copy_vs_ref():
    s = record(370, 10, 300, 'pohrana: radovi[1]', [('naziv', '„Plakat”')], '', 20, 40, h=110)
    s += record(20, 190, 320, 'Rad memory kopija', [('naziv', '„Novo ime”')], 'note', 20, 40, h=110)
    s += record(700, 190, 320, 'Rad storage rad', [('naziv', '→ pohrana')], 'good', 20, 40, h=110)
    s += arrow(400, 125, 230, 182, color=MUTED) + label(130, 160, 'kopira se', 18, MUTED, 600)
    s += arrow(830, 182, 640, 125, color=GREEN) + label(790, 160, 'pokazuje na isto', 18, GREEN, 700)
    s += label(20, 340, 'kopija.naziv = …: pohrana ostaje „Plakat”;  rad.naziv = …: pohrana postaje „Novo ime”', 19, INK, 700)
    return 355, s, ''


@fig
def modifier_flow():
    s = pill(110, 60, 190, 'prenesi(1, B)', 'plain', 19, 56)
    s += arrow(208, 60, 262, 60, color=MUTED)
    s += pill(400, 60, 260, 'samoVlasnik(1): provjera', 'note', 19, 56)
    s += arrow(533, 40, 600, 20, color=GREEN) + arrow(533, 80, 600, 140, color=RED)
    s += pill(800, 20, 400, '_ : tijelo funkcije prenesi', 'good', 19, 52)
    s += pill(800, 140, 400, 'revert NisiVlasnik(1, pozivatelj)', 'bad', 19, 52)
    s += label(20, 215, 'znak _ označava mjesto na koje se umeće tijelo funkcije', 19, MUTED, 600)
    return 265, f'<g transform="translate(0,30)">{s}</g>', ''


@fig
def visibility():
    items = ['public|svatko izvana i iznutra; za varijable automatski getter',
             'external|samo izvana: transakcije i drugi ugovori',
             'internal|ovaj ugovor i ugovori koji ga nasljeđuju',
             'private|samo ovaj ugovor; podaci su ipak vidljivi svima na lancu']
    return 12 + len(items) * 100 + 4, rows(items, title_x=170, sub_x=620), ''


@fig
def inheritance():
    s = card(370, 10, 300, 90, 'IRegistar', ['sučelje: što se smije pozvati'], 'acct', 21, 18, 44)
    s += card(370, 160, 300, 90, 'Registar', ['implementacija i stanje'], '', 21, 18, 44)
    s += card(370, 310, 300, 90, 'LokacijePodataka', ['pokazni ugovor'], 'note', 21, 18, 44)
    s += arrow(520, 155, 520, 106, color=VIOLET) + label(535, 138, 'is IRegistar', 18, VIOLET, 700)
    s += arrow(520, 305, 520, 256, color=MUTED) + label(535, 288, 'is Registar', 18, MUTED, 700)
    s += panel(720, 120, 300, 180, 'Drugi ugovor', '', BLUE, 20)
    s += text(870, 205, 'IRegistar(adresa)', 18, INK, 700) + text(870, 240, '.vlasnikRada(1)', 18, INK)
    s += arrow(714, 210, 678, 210, color=BLUE)
    s += panel(20, 120, 300, 180, 'Sučelje ne smije', '', AMBER, 20)
    s += text(170, 200, 'implementirati funkcije', 18, INK) + text(170, 232, 'imati stanje', 18, INK) + text(170, 264, 'imati konstruktor', 18, INK)
    return 415, s, ''


@fig
def remix_flow():
    steps = [('1', 'napiši .sol'), ('2', 'prevedi'), ('3', 'Remix VM'), ('4', 'postavi'), ('5', 'pozovi'), ('6', 'terminal')]
    s = ''
    for i, (n, t) in enumerate(steps):
        x = 95 + i * 170
        s += pill(x, 55, 158, f'{n}  {t}', 'good' if i == 3 else 'plain', 19, 56)
        if i < 5:
            s += arrow(x + 80, 55, x + 90, 55, color=MUTED)
    s += pill(270, 150, 480, 'Transact: transakcija, troši gas', 'note', 19, 50)
    s += pill(780, 150, 460, 'Call: čitanje (view), bez transakcije', 'plain', 19, 50)
    s += label(20, 222, 'točka uz ime funkcije: narančasta za Transact, plava za Call; oba su gumba plava', 19, INK, 600)
    s += label(20, 256, 'korak 4: u popisu Contract odaberite Registar, ne IRegistar', 19, INK, 600)
    s += label(20, 290, 'Remix VM: blockchain u pregledniku s testnim računima po 100 ETH; ništa ne ide na pravu mrežu', 19, MUTED, 600)
    return 310, s, ''


@fig
def deploy_chain():
    s = record(20, 10, 480, 'tx stvaranja', [('od', 'A'), ('to', '(prazno)'), ('data', 'bajtni kod'), ('rezultat', 'adresa 0x5F…')], 'tx', 20, 38)
    s += record(540, 10, 480, 'tx registriraj', [('od', 'A'), ('to', '0x5F… (Registar)'), ('data', 'registriraj(H, „Plakat”)'), ('rezultat', 'status 1, id 1')], 'tx', 20, 38)
    s += arrow(508, 110, 532, 110, color=MUTED)
    s += label(20, 245, 'i postavljanje i svaki poziv koji mijenja stanje obične su transakcije iz predavanja 05', 19, MUTED, 600)
    return 265, s, ''


@fig
def event_log():
    f = [('adresa', '0x5F… (Registar)'), ('tema 0', 'sažetak potpisa događaja'), ('tema 1 (indexed)', 'id = 1'), ('tema 2 (indexed)', 'vlasnik = A'), ('podaci', 'sazetak H')]
    s = record(20, 10, 620, 'Zapis: Registriran(1, A, H)', f, 'note', 20, 40)
    s += panel(680, 10, 340, 270, 'Tko čita zapis', '', BLUE, 21)
    s += text(850, 110, 'sučelje i indeksi (09, 11)', 19, INK, 700) + text(850, 150, 'filtriranje po temama', 19, INK)
    s += text(850, 205, 'ugovori ga ne mogu čitati', 19, RED, 700)
    return 295, s, ''


@fig
def counter():
    items = ['„private = tajno”|svi podaci na lancu su javni',
             '„Registar = autorstvo”|bilježi tko je prvi zapisao sažetak i kada',
             '„view = besplatna tx”|nije transakcija: ne ide u blok']
    return 12 + len(items) * 100 + 4, rows(items, title_x=235, sub_x=700), ''


@fig
def recap():
    items = ['Struktura|stanje, događaji, greške, modifikatori, funkcije',
             'Podaci|struct i mapping; zadane vrijednosti; storage i memory',
             'Pravila|require i modifikatori; neuspjeh poništava promjene',
             'Put|kompajler, ABI, transakcija stvaranja, pozivi u Remixu']
    return 12 + len(items) * 100 + 4, rows(items, title_x=180, sub_x=640), ''


@fig
def next_question():
    s = pill(520, 50, 1000, 'Kako znamo da je ugovor ispravan prije nego što ga postavimo?', 'plain', 24, 72)
    s += text(520, 142, 'kod na adresi se ne mijenja; pogreška ostaje javna i iskoristiva', 23, INK)
    s += text(520, 190, 'predavanje 08: Dizajn i sigurnost pametnih ugovora', 23, BLUE, 700)
    return 215, s, ''


if __name__ == '__main__':
    for name, fn in FIG.items():
        height, body, caption = fn()
        export(name, height, body, caption)
    print('Exported', len(FIG), 'SVG/PDF pairs')
