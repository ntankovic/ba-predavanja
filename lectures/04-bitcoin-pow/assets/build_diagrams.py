"""Original editable BA 04 illustrations, exported to SVG and vector PDF.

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


@fig
def recap_sybil():
    s = mini_block(20, 110, 200, 'Blok 7', 'stanje v7')
    s += mini_block(330, 20, 200, 'Blok 8a', 'tx1') + mini_block(330, 200, 200, 'Blok 8b', 'tx2')
    s += arrow(322, 70, 228, 140, color=MUTED) + arrow(322, 250, 228, 180, color=MUTED)
    s += panel(590, 10, 430, 140, 'Poznati članovi', 'kvorum 3 od 4 bira jednu granu', GREEN, 21)
    s += panel(590, 165, 430, 150, 'Otvorena mreža', 'lažni ključevi: pošteni čvorovi odlučuju različito', RED, 21)
    return 325, s, ''


@fig
def network():
    pos = {'a': (140, 90), 'b': (380, 50), 'c': (640, 70), 'd': (880, 110), 'e': (260, 250), 'f': (520, 230), 'g': (790, 260)}
    s = ''
    for a, b in ('ab', 'bc', 'cd', 'ae', 'bf', 'cf', 'cg', 'dg', 'ef', 'fg'):
        (x1, y1), (x2, y2) = pos[a], pos[b]
        s += line(x1, y1, x2, y2, '#b3c4d0', False)
    roles = {'a': ('novčanik', BLUE), 'e': ('puni čvor', VIOLET), 'f': ('puni čvor', VIOLET), 'c': ('rudar', AMBER), 'g': ('rudar', AMBER),
             'b': ('puni čvor', VIOLET), 'd': ('novčanik', BLUE)}
    for k, (x, y) in pos.items():
        r, c = roles[k]
        s += f'<rect x="{x - 70}" y="{y - 26}" width="140" height="52" rx="26" fill="#ffffff" stroke="{c}" stroke-width="2.6" filter="url(#soft)"/>'
        s += text(x, y + 7, r, 19, c, 700)
    s += pill(520, 345, 980, 'nitko ne odobrava sudjelovanje; svatko može pokrenuti bilo koju ulogu', 'plain', 21, 54)
    return 385, s, ''


@fig
def accounts_vs_utxo():
    s = panel(20, 10, 440, 250, 'Model računa', '', MUTED, 21)
    for i, (k, v) in enumerate((('F', '100'), ('X', '0'), ('Y', '0'))):
        y = 108 + i * 48
        s += label(110, y, k, 24, INK) + label(370, y, v, 24, INK, 700, 'end')
        s += f'<path d="M90,{y + 14} H390" stroke="#e3eaef"/>'
    s += panel(580, 10, 440, 250, 'Bitcoin: UTXO skup', '', TEAL, 21)
    s += utxo(800, 125, 'u1', 100, 'F', 260)
    s += text(800, 205, 'saldo F = zbroj izlaza vlasnika F', 20, MUTED, 600)
    s += arrow(470, 135, 570, 135, color=MUTED)
    return 275, s, ''


@fig
def tx_anatomy():
    s = utxo(140, 140, 'u1', 100, 'F', 230)
    s += label(40, 200, 'ulaz: potpis F', 19, MUTED, 600)
    s += f'<g filter="url(#soft)"><rect x="330" y="40" width="300" height="200" rx="16" fill="#fff6ea" stroke="#e2bf86" stroke-width="1.8"/></g>'
    s += text(480, 80, 'TRANSAKCIJA tx1', 20, '#8a5a1c', 700) + text(480, 130, 'ulazi: 100', 22, INK) + text(480, 168, 'izlazi: 80 + 19 = 99', 22, INK)
    s += text(480, 212, 'naknada: 1 → rudaru', 22, AMBER, 700)
    s += arrow(258, 140, 322, 140, color=MUTED)
    s += arrow(638, 105, 735, 80, color=MUTED) + arrow(638, 175, 735, 200, color=MUTED)
    s += utxo(880, 80, 'u2', 80, 'X', 250, new=True) + utxo(880, 200, 'u3', 19, 'F', 250, new=True)
    s += label(1010, 248, 'kusur', 19, MUTED, 600, 'end')
    return 270, s, ''


@fig
def utxo_trace():
    s = label(40, 36, 'prije tx1', 20) + label(560, 36, 'poslije tx1', 20)
    s += f'<rect x="30" y="50" width="440" height="200" rx="16" fill="#f6f9fb" stroke="#dfe8ee"/>'
    s += f'<rect x="550" y="50" width="460" height="200" rx="16" fill="#f6f9fb" stroke="#dfe8ee"/>'
    s += utxo(250, 150, 'u1', 100, 'F', 260)
    s += utxo(780, 100, 'u1', 100, 'F', 260, spent=True) + utxo(680, 190, 'u2', 80, 'X', 200, new=True) + utxo(890, 190, 'u3', 19, 'F', 200, new=True)
    s += arrow(478, 150, 542, 150, color=AMBER) + text(510, 132, 'tx1', 20, AMBER, 700)
    s += text(520, 290, 'saldo F: 100 → 19 · saldo X: 0 → 80 · naknada 1', 21, INK, 600)
    return 310, s, ''


@fig
def double_spend():
    s = utxo(520, 50, 'u1', 100, 'F', 260)
    for x, t, outs in ((250, 'tx1', '80 za X · 19 za F'), (790, 'tx2', '60 za Y · 39 za F')):
        s += card(x - 220, 120, 440, 130, f'{t}: troši u1', [outs, 'potpis F ✓'], 'note', line_size=21)
        s += arrow(520 + (-60 if x < 520 else 60), 80, x, 114, color=AMBER)
    s += pill(520, 300, 980, 'svaka je zasebno valjana, ali ne obje: odlučuje redoslijed', 'bad', 22, 56)
    return 340, s, ''


@fig
def vote_cost():
    s = panel(20, 10, 490, 270, 'Glas po ključu', '', RED, 21)
    for i in range(12):
        s += f'<circle cx="{90 + (i % 6) * 70}" cy="{110 + (i // 6) * 64}" r="22" fill="#fbeaec" stroke="{RED}" stroke-width="2"/>'
    s += text(265, 255, '1 napadač → 1000 ključeva → 1000 glasova', 20, RED, 700)
    s += panel(530, 10, 490, 270, 'Glas po radu', '', GREEN, 21)
    s += f'<rect x="640" y="95" width="270" height="70" rx="12" fill="#e2f2e9" stroke="{GREEN}" stroke-width="2"/>' + text(775, 139, 'računalna snaga: 10 %', 22, GREEN, 700)
    s += text(775, 225, '1000 ključeva i dalje dijele 10 % glasova', 20, GREEN, 700)
    return 295, s, ''


@fig
def pow():
    rows_ = [('prethodni', '0000a3…91f2'), ('korijen', '7c1e…40aa'), ('vrijeme · težina', '…'), ('nonce', 'mijenja se')]
    s = f'<g filter="url(#soft)"><rect x="20" y="20" width="360" height="270" rx="16" fill="#fff" stroke="#a9bdcb" stroke-width="1.8"/></g>'
    s += text(200, 56, 'ZAGLAVLJE', 18, VIOLET, 700)
    for i, (k, v) in enumerate(rows_):
        y = 100 + i * 46
        s += label(44, y, k, 19, MUTED, 600) + label(356, y, v, 19, AMBER if k == 'nonce' else INK, 700, 'end')
    s += arrow(390, 155, 450, 155) + f'<rect x="458" y="115" width="110" height="80" rx="14" fill="#f1f0f8" stroke="{VIOLET}" stroke-width="2"/>' + text(513, 164, 'H', 34, VIOLET, 700)
    s += arrow(576, 155, 630, 155)
    tries = [('0', '8f3a…', False), ('1', '41c0…', False), ('2', 'd907…', False), ('52 917', '0000 3b…', True)]
    for i, (n, h, ok) in enumerate(tries):
        y = 50 + i * 62
        tone = 'good' if ok else 'plain'
        s += pill(825, y, 370, f'nonce {n}: {h} {"≤ cilj ✓" if ok else "> cilj"}', tone, 20, 50)
    s += text(825, 300, '…', 22, MUTED)
    return 315, s, ''


@fig
def asymmetry():
    s = panel(20, 10, 490, 230, 'Rudar', 'oko 2ⁿ pokušaja: mijenja nonce dok sažetak ne padne ispod cilja', AMBER, 22)
    s += panel(530, 10, 490, 230, 'Svaki čvor', 'jedan sažetak i jedna usporedba s ciljem', GREEN, 22)
    return 255, s, ''


@fig
def lottery():
    s = ''
    for i, (name, share, c) in enumerate((('M1', .5, BLUE), ('M2', .3, VIOLET), ('M3', .2, AMBER))):
        y = 30 + i * 62
        s += label(30, y + 30, name, 22, c) + f'<rect x="90" y="{y}" width="{share * 700}" height="44" rx="10" fill="{c}" opacity=".85"/>'
        s += label(100 + share * 700, y + 30, f'{int(share * 100)} % snage → {int(share * 100)} % blokova', 20, INK, 600)
    gaps = [3, 14, 7, 21, 2, 11, 9, 4, 16]
    x = 40
    s += f'<path d="M30,280 H1010" stroke="#b3c4d0" stroke-width="2"/>'
    for g in gaps:
        x += g * 9.5
        s += f'<rect x="{x - 9}" y="258" width="18" height="44" rx="4" fill="{BLUE}"/>'
    s += text(520, 335, 'razmaci između blokova su slučajni; prosjek je 10 minuta', 20, MUTED, 600)
    return 350, s, ''


@fig
def difficulty():
    s = panel(20, 10, 320, 250, 'Snaga se udvostruči', '2016 blokova traje 7 dana umjesto 14', AMBER, 22)
    s += arrow(350, 135, 380, 135)
    s += panel(390, 10, 300, 250, 'Prilagodba', 'cilj se prepolovi: težina × 2', BLUE, 22)
    s += arrow(700, 135, 730, 135)
    s += panel(740, 10, 280, 250, 'Rezultat', 'opet 10 minuta po bloku', GREEN, 22)
    s += text(520, 295, 'svakih 2016 blokova; promjena najviše × 4 u jednom koraku', 20, MUTED, 600)
    return 315, s, ''


@fig
def work_binds():
    s = ''
    for i, n in enumerate((5, 6, 7, 8, 9)):
        x = 20 + i * 205
        tone = 'note' if n in (6, 7, 8) else 'good' if n == 9 else ''
        s += mini_block(x, 40, 180, f'Blok {n}', 'novi dokaz rada' if n in (6, 7, 8) else 'mreža dodaje' if n == 9 else 'nepromijenjen', tone, 110)
        if i:
            s += arrow(x - 4, 95, x - 21, 95, color=MUTED)
    s += pill(420, 200, 640, 'izmjena bloka 6 → novi dokaz rada za 6, 7 i 8', 'note', 22, 56)
    s += label(820, 208, '… a mreža nastavlja', 21, GREEN)
    return 240, s, ''


@fig
def reward():
    s = card(240, 10, 560, 230, 'COINBASE (prva transakcija bloka)', ['nagrada: 3,125 BTC (od visine 840 000)', '+ naknade svih transakcija u bloku', 'izlazi se mogu potrošiti tek nakon 100 blokova'], 'note', line_size=22)
    s += text(520, 280, 'početno 50 BTC; prepolovljenje svakih 210 000 blokova', 20, MUTED, 600)
    return 300, s, ''


@fig
def fork():
    s = mini_block(20, 120, 200, 'Blok 7', '')
    s += mini_block(330, 20, 220, 'Blok 8a', 'rudar M1') + mini_block(330, 220, 220, 'Blok 8b', 'rudar M2')
    s += arrow(322, 70, 228, 150, color=MUTED) + arrow(322, 270, 228, 190, color=MUTED)
    s += mini_block(660, 20, 200, 'Blok 9', 'na 8a', 'good')
    s += arrow(652, 68, 558, 68, color=GREEN)
    s += label(600, 300, 'dio čvorova radi na 8a, dio na 8b', 20, MUTED, 600)
    s += label(880, 75, 'teža grana', 20, GREEN, 700)
    return 330, s, ''


@fig
def heaviest():
    s = label(20, 40, 'grana A: 3 bloka', 21, MUTED)
    for i in range(3):
        s += mini_block(20 + i * 170, 55, 150, f'rad 10', '', '', 70)
    s += label(560, 100, 'ukupno 30', 24, MUTED)
    s += label(20, 185, 'grana B: 2 bloka', 21, GREEN)
    for i in range(2):
        s += mini_block(20 + i * 255, 200, 235, 'rad 20', '', 'good', 70)
    s += label(560, 245, 'ukupno 40 ✓', 24, GREEN)
    s += pill(860, 170, 300, 'čvor bira B', 'good', 23, 60)
    return 290, s, ''


@fig
def reorg():
    s = label(20, 34, 'prije', 20) + label(20, 194, 'poslije', 20)
    s += mini_block(20, 50, 160, 'Blok 7') + mini_block(230, 50, 200, 'Blok 8a', 'tx1')
    s += arrow(222, 98, 188, 98, color=MUTED)
    s += mini_block(20, 210, 160, 'Blok 7') + mini_block(230, 210, 200, 'Blok 8b', 'tx2', 'good') + mini_block(480, 210, 200, 'Blok 9b', '', 'good')
    s += arrow(222, 258, 188, 258, color=MUTED) + arrow(472, 258, 438, 258, color=MUTED)
    s += pill(860, 90, 300, '8a poništen', 'down', 21, 52)
    s += pill(860, 230, 300, 'tx1 nevaljan: u1 potrošen', 'bad', 20, 52)
    return 320, s, ''


@fig
def confirmations():
    s = ''
    for i, n in enumerate((7, 8, 9, 10, 11)):
        x = 20 + i * 205
        s += mini_block(x, 30, 180, f'Blok {n}', 'tx1' if n == 8 else '', 'note' if n == 8 else '', 100)
        if i:
            s += arrow(x - 4, 80, x - 21, 80, color=MUTED)
    s += bracket(225, 1000, 175, 'tx1 ima 4 potvrde', GREEN, up=False)
    return 225, s, ''


def badge(cx, cy, n, colour=INK):
    return f'<circle cx="{cx}" cy="{cy}" r="17" fill="{colour}"/>' + text(cx, cy + 7, str(n), 19, '#ffffff', 700)


@fig
def attack_steps():
    """Nakamoto §11 scenario as two branches from block 7; numbered badges follow the order of events."""
    w, xs = 130, [200, 350, 500, 650, 800]
    s = mini_block(20, 145, w, 'Blok 7', '', '', 90)
    s += arrow(196, 110, 154, 160, color=MUTED) + arrow(196, 300, 154, 220, color=MUTED)
    for i, x in enumerate(xs[:4]):
        s += mini_block(x, 70, w, f'Blok {8 + i}a', 'tx1 → X' if i == 0 else '', 'note' if i == 0 else '', 90)
        if i:
            s += arrow(x - 4, 115, x - 16, 115, color=MUTED)
    s += f'<rect x="186" y="244" width="760" height="122" rx="18" fill="#fdf5f6" stroke="{RED}" stroke-width="2" stroke-dasharray="8 6"/>'
    for i, x in enumerate(xs):
        s += mini_block(x, 260, w, f'Blok {8 + i}b', 'tx2 → F' if i == 0 else '', 'bad', 90)
        if i:
            s += arrow(x - 4, 305, x - 16, 305, color=RED)
    s += bracket(200, 780, 52, 'trgovac čeka z = 4 potvrde i isporučuje robu', BLUE)
    s += badge(206, 76, 1) + badge(196, 250, 2, RED) + badge(190, 26, 3, BLUE)
    s += label(200, 396, 'tajna grana napadača F: tx2 troši isti izlaz u1 i vraća novac vlasniku F', 20, RED)
    s += pill(880, 202, 300, 'tajna grana je teža: 5 > 4', 'bad', 20, 50) + badge(748, 202, 4, RED)
    s += pill(520, 452, 1000, 'napadač objavi granu → reorganizacija: tx1 nevaljan, X ostaje bez novca', 'bad', 22, 56) + badge(40, 452, 5, RED)
    return 490, s, ''


@fig
def majority():
    s = panel(20, 10, 490, 290, 'Može', 'poništiti vlastite nedavne transakcije; izostavljati tuđe transakcije; napuštati tuđe blokove', RED, 22)
    s += panel(530, 10, 490, 290, 'Ne može', 'potrošiti tuđe izlaze (nema ključeve); stvoriti novac mimo pravila; nametnuti nevaljan blok punim čvorovima', GREEN, 22)
    return 315, s, ''


@fig
def counter():
    items = ['„Zauvijek konačna”|reorganizacija poništi vršni blok', '„Ukrasti tuđi novac”|napadač nema tuđe privatne ključeve',
             '„Najviše blokova”|pobjeđuje najveći kumulativni rad']
    return 12 + len(items) * 100 + 4, rows(items, title_x=225, sub_x=680), ''


@fig
def recap():
    items = ['UTXO|stanje su neiskorišteni izlazi; sukob = isti izlaz', 'Dokaz rada|glas je izračun, ne identitet',
             'Najveći rad|čvor bira granu s najviše rada', 'Potvrde|rizik pada eksponencijalno uz q < 1/2']
    return 12 + len(items) * 100 + 4, rows(items, title_x=200, sub_x=650), ''


@fig
def next_question():
    s = pill(520, 50, 1000, 'Što ako transakcija izvršava program?', 'plain', 26, 72)
    s += text(520, 142, 'Bitcoin premješta vrijednost između izlaza, uz ograničen jezik skripti', 23, INK)
    s += text(520, 190, 'predavanje 05: Ethereum i programabilni blockchain', 23, BLUE, 700)
    return 215, s, ''


if __name__ == '__main__':
    for name, fn in FIG.items():
        height, body, caption = fn()
        export(name, height, body, caption)
    print('Exported', len(FIG), 'SVG/PDF pairs')
