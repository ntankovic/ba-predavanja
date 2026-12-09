"""Original editable BA 05 illustrations, exported to SVG and vector PDF.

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


@fig
def recap_bitcoin():
    items = ['UTXO|stanje su neiskorišteni izlazi; transakcija ih troši',
             'Dokaz rada|blok dodaje onaj tko pronađe sažetak ispod cilja',
             'Najveći rad|čvorovi prihvaćaju granu s najviše rada',
             'Skripta|izlaz troši onaj tko ispuni uvjet, npr. potpis vlasnika']
    return 12 + len(items) * 100 + 4, rows(items, title_x=190, sub_x=640), ''


@fig
def script_limits():
    items = ['Bez petlji|skripta ne može ponavljati korake',
             'Slijepa za iznos|ne može propisati koliko se smije podići',
             'Bez stanja|izlaz je potrošen ili nije; nema međukoraka',
             'Slijepa za blok|ne vidi vrijeme, nonce ni prethodni sažetak']
    return 12 + len(items) * 100 + 4, rows(items, title_x=200, sub_x=650), ''


@fig
def state_machine():
    s = state_box(20, 40, 270, 150, 'S_7', 'saldo 100, primljeno X 0')
    s += f'<g filter="url(#soft)"><rect x="380" y="58" width="280" height="114" rx="14" fill="#f3effa" stroke="{VIOLET}" stroke-width="2" stroke-dasharray="7 5"/></g>'
    s += text(520, 102, 'APPLY(S, tx)', 25, VIOLET, 700) + text(520, 140, 'pravila protokola', 20, INK)
    s += pill(520, 16, 250, 'TRANSAKCIJA tx1', 'note', 20, 40)
    s += arrow(298, 115, 372, 115, color=MUTED) + arrow(668, 115, 742, 115, color=MUTED)
    s += state_box(750, 40, 270, 150, 'S_8', 'saldo 20, primljeno X 80')
    s += arrow(520, 180, 520, 232, color=RED)
    s += pill(520, 262, 600, 'nevaljana transakcija: GREŠKA, stanje ostaje S_7', 'bad', 21, 52)
    s = f'<g transform="translate(0,22)">{s}</g>'
    return 322, s, ''


@fig
def accounts():
    s = record(20, 20, 480, 'Vanjski račun A', [('nonce', '3'), ('saldo', '1,2 ETH'), ('kod', '— (nema)'), ('pohrana', '— (prazna)')], 'acct', h=230)
    s += record(540, 20, 480, 'Ugovorni račun Budžet', [('nonce', '1'), ('saldo', '0 ETH'), ('kod', 'sažetak koda'), ('pohrana', 'saldo 100, primljeno …')], 'acct', h=230)
    s += pill(260, 300, 470, 'upravlja njime privatni ključ', 'plain', 21, 50)
    s += pill(780, 300, 470, 'upravlja njime njegov kod', 'plain', 21, 50)
    return 340, s, ''


@fig
def world_state():
    addrs = [('0xA1…', 'A', 'nonce 3 · 1,2 ETH'), ('0xB7…', 'B', 'nonce 0 · 0,5 ETH'), ('0x5F…', 'Budžet', 'kod · pohrana')]
    s = label(20, 30, 'ADRESA (160 bita)', 17, MUTED) + label(560, 30, 'STANJE RAČUNA', 17, MUTED)
    for i, (a, n, sub_) in enumerate(addrs):
        y = 50 + i * 82
        s += f'<rect x="20" y="{y}" width="300" height="62" rx="12" fill="#f6f9fb" stroke="#dfe8ee"/>' + mono(40, y + 40, a, 22, INK, 700, 'start') + label(300, y + 40, n, 22, '#594079', 700, 'end')
        s += arrow(330, y + 31, 552, y + 31, color=MUTED)
        s += f'<rect x="560" y="{y}" width="460" height="62" rx="12" fill="#f0ebfa" stroke="#b5a0d4"/>' + text(790, y + 40, sub_, 22, '#594079', 600)
    root_ = hx('svjetsko stanje S_8')
    s += f'<rect x="20" y="310" width="1000" height="64" rx="14" fill="#e6f1f8" stroke="{BLUE}" stroke-width="1.6"/>'
    s += label(44, 350, 'korijen stanja u zaglavlju bloka:', 22, BLUE, 700) + digest(640, 350, root_, 22, 'start')
    return 390, s, ''


@fig
def utxo_vs_accounts():
    s = panel(20, 10, 480, 300, 'Bitcoin: izlazi', '', TEAL, 21)
    s += utxo(140, 150, 'u1', 100, 'F', 200) + arrow(245, 150, 300, 150, color=MUTED)
    s += utxo(400, 115, 'u2', 80, 'X', 180, new=True) + utxo(400, 185, 'u3', 19, 'F', 180, new=True)
    s += text(260, 270, 'troši cijeli izlaz, stvara nove; kusur', 19, MUTED, 600)
    s += panel(540, 10, 480, 300, 'Ethereum: računi', '', VIOLET, 21)
    for i, (k, a, b) in enumerate((('F', '100', '20'), ('X', '0', '80'), ('nonce F', '0', '1'))):
        y = 120 + i * 50
        s += label(600, y, k, 23, INK, 700) + label(820, y, a, 23, MUTED, 400, 'end') + text(870, y, '→', 23, MUTED) + label(960, y, b, 23, '#594079', 700, 'end')
    s += text(780, 270, 'mijenja salda na mjestu; nonce broji', 19, MUTED, 600)
    return 325, s, ''


@fig
def nonce_replay():
    s = pill(260, 40, 480, '1  A potpiše tx1 s nonceom 0', 'plain', 21, 54)
    s += pill(780, 40, 460, 'izvršena; nonce A: 0 → 1', 'good', 21, 54)
    s += arrow(504, 40, 544, 40, color=MUTED)
    s += pill(260, 140, 480, '2  netko ponovno pošalje istu tx1', 'bad', 21, 54)
    s += pill(780, 140, 460, 'odbijena: nonce 0 ≠ 1', 'bad', 21, 54)
    s += arrow(504, 140, 544, 140, color=RED)
    s += pill(260, 240, 480, '3  A potpiše novu s nonceom 1', 'plain', 21, 54)
    s += pill(780, 240, 460, 'izvršena; nonce A: 1 → 2', 'good', 21, 54)
    s += arrow(504, 240, 544, 240, color=MUTED)
    return 285, s, ''


@fig
def tx_anatomy():
    f = [('nonce', '0'), ('to (primatelj)', 'Budžet'), ('value (vrijednost)', '0 ETH'), ('data (podaci)', 'isplati(X, 80)'),
         ('ograničenje gasa', '60 000'), ('najviša naknada', '20 gwei / gas'), ('naknada za prioritet', '1 gwei / gas')]
    s = record(20, 10, 600, 'TRANSAKCIJA tx1', f, 'tx', 21, 36, h=330)
    s += f'<g filter="url(#soft)"><rect x="660" y="60" width="360" height="110" rx="14" fill="#fffaf2" stroke="#e2bf86" stroke-width="1.8"/></g>'
    s += text(840, 102, 'potpis privatnim ključem A', 21, '#8a5a1c', 700) + text(840, 140, '(v, r, s)', 21, INK)
    s += arrow(840, 178, 840, 232, color=MUTED)
    s += pill(840, 270, 360, 'pošiljatelj A izvodi se iz potpisa', 'note', 19, 56)
    return 350, s, ''


@fig
def tx_kinds():
    s = ''
    for i, (t, a, b, c) in enumerate((('Prijenos', 'to: račun', 'data: prazno', BLUE), ('Poziv ugovora', 'to: ugovor', 'data: funkcija i argumenti', VIOLET),
                                       ('Stvaranje ugovora', 'to: prazno', 'data: kod ugovora', AMBER))):
        x = 20 + i * 340
        s += panel(x, 10, 320, 200, t, '', c, 21)
        s += text(x + 160, 120, a, 22, INK, 700) + text(x + 160, 165, b, 20, INK)
    return 225, s, ''


@fig
def evm():
    s = f'<rect x="300" y="10" width="440" height="330" rx="18" fill="#f3effa" stroke="{VIOLET}" stroke-width="2" stroke-dasharray="8 6"/>'
    s += text(520, 46, 'EVM', 26, VIOLET, 700)
    for i, (t, d, c) in enumerate((('stog', 'do 1024 riječi od 256 bita', BLUE), ('memorija', 'privremena, briše se nakon poziva', AMBER),
                                   ('pohrana', 'trajna, zasebna za svaki ugovor', GREEN))):
        y = 70 + i * 82
        s += f'<rect x="325" y="{y}" width="390" height="66" rx="12" fill="#ffffff" stroke="{c}" stroke-width="2"/>'
        s += text(520, y + 28, t, 22, c, 700) + text(520, y + 54, d, 18, INK)
    s += tag(520, 320, 'brojač gasa', SLATE, 19)
    for i, t in enumerate(('kod ugovora', 'podaci poziva', 'pozivatelj, vrijednost')):
        y = 80 + i * 90
        s += pill(140, y, 250, t, 'plain', 20, 50) + arrow(268, y, 316, y, color=MUTED)
    for i, (t, tone) in enumerate((('nova pohrana', 'good'), ('događaji', 'note'), ('status 1 ili 0', 'plain'))):
        y = 80 + i * 90
        s += arrow(724, y, 772, y, color=MUTED) + pill(900, y, 240, t, tone, 20, 50)
    return 350, s, ''


@fig
def determinism():
    r = hx('S_7 + [tx1, tx2]')
    s = state_box(20, 110, 240, 130, 'S_7', '+ blok [tx1, tx2]')
    for i, n in enumerate(('Čvor 1', 'Čvor 2', 'Čvor 3')):
        y = 20 + i * 115
        s += arrow(268, 175, 395, y + 45, color=MUTED)
        s += node(400, y, 210, 90, n, 'izvršava EVM')
        s += arrow(618, y + 45, 680, y + 45, color=MUTED)
        s += digest(690, y + 53, r, 22, 'start', 600, 'korijen ')
    return 360, s, ''


@fig
def gas_loop():
    s = panel(20, 10, 480, 250, 'Bez ograničenja', '', RED, 21)
    s += mono(260, 110, 'dok (istina): ...', 24, RED, 700)
    s += text(260, 165, 'svaki čvor izvršava', 21, INK) + text(260, 197, 'isti beskonačni program', 21, INK)
    s += panel(540, 10, 480, 250, 'S gasom', '', GREEN, 21)
    for i, g in enumerate(('60 000', '41 200', '12 900', '0')):
        x = 600 + i * 110
        s += tag(x + 20, 115, g, GREEN if g != '0' else RED, 19, 100)
        if i < 3:
            s += arrow(x + 72, 115, x + 86, 115, color=MUTED)
    s += text(780, 182, 'svaka instrukcija troši gas;', 21, INK) + text(780, 214, 'kad ga nestane, izvršavanje staje', 21, INK)
    return 275, s, ''


@fig
def gas_costs():
    items = [('ADD (zbrajanje)', 3), ('JUMPI (uvjetni skok)', 10), ('SLOAD, topli pristup', 100), ('LOG2 s 32 B podataka', 1381),
             ('SLOAD, hladni pristup', 2100), ('SSTORE, promjena vrijednosti', 2900), ('SSTORE, novi zapis', 20000), ('osnovni trošak transakcije', 21000)]
    s = ''
    for i, (k, v) in enumerate(items):
        y = 20 + i * 52
        c = GREEN if v >= 2900 and 'SSTORE' in k else AMBER if v >= 1000 else BLUE
        c = SLATE if 'transakcije' in k else c
        s += label(380, y + 28, k, 21, INK, 600, 'end')
        w = max(4, 520 * v / 21000)
        s += f'<rect x="400" y="{y + 8}" width="{w}" height="28" rx="6" fill="{c}" opacity=".85"/>'
        s += label(400 + w + 10, y + 29, f'{v:,}'.replace(',', ' '), 21, INK, 700)
    return 20 + len(items) * 52 + 10, s, ''


@fig
def gas_breakdown():
    parts = [('osnovni trošak', 21000, SLATE), ('podaci poziva', 572, MUTED), ('dva čitanja (SLOAD)', 4200, BLUE), ('promjena salda', 2900, GREEN),
             ('novi zapis primljeno[X]', 20000, '#1f6b43'), ('događaj Isplata', 1381, AMBER), ('ostale instrukcije', 88, '#a4b0ba')]
    total = sum(p[1] for p in parts)
    s, x = '', 20
    for k, v, c in parts:
        w = 1000 * v / total
        s += f'<rect x="{x}" y="30" width="{w}" height="64" fill="{c}" stroke="#ffffff" stroke-width="2"/>'
        if w > 90:
            s += text(x + w / 2, 70, f'{v:,}'.replace(',', ' '), 21, '#ffffff', 700)
        x += w
    for i, (k, v, c) in enumerate(parts):
        col, row = i % 2, i // 2
        lx, ly = 30 + col * 500, 140 + row * 40
        s += f'<rect x="{lx}" y="{ly - 16}" width="20" height="20" rx="4" fill="{c}"/>' + label(lx + 32, ly, f'{k}: {v:,}'.replace(',', ' '), 20, INK, 400)
    s += label(1020, 140 + 3 * 40, f'ukupno {total:,} gasa'.replace(',', ' '), 22, INK, 700, 'end')
    return 140 + 3 * 40 + 20, s, ''


@fig
def fee_split():
    s = f'<g filter="url(#soft)"><rect x="20" y="20" width="420" height="200" rx="16" fill="#fffaf2" stroke="#e2bf86" stroke-width="1.8"/></g>'
    s += text(230, 66, 'tx1 plaća', 22, '#8a5a1c', 700) + text(230, 112, '50 141 gasa × 11 gwei', 23, INK, 700) + text(230, 160, '= 551 551 gwei', 23, INK) + text(230, 198, '≈ 0,00055 ETH', 20, MUTED)
    s += arrow(448, 80, 560, 60, color=MUTED) + arrow(448, 160, 560, 180, color=MUTED)
    s += panel(570, 10, 450, 110, 'osnovna naknada: 10 gwei', '501 410 gwei se spaljuje', RED, 20)
    s += panel(570, 135, 450, 110, 'prioritet: 1 gwei', '50 141 gwei predlagatelju bloka', GREEN, 20)
    s += pill(520, 285, 1000, 'neiskorišteni gas (60 000 − 50 141) ne plaća se', 'plain', 21, 52)
    return 320, s, ''


@fig
def two_payouts():
    s = panel(20, 10, 420, 250, 'Transakcije na čekanju', '', MUTED, 21)
    s += pill(230, 120, 360, 'tx1: A · isplati(X, 80)', 'note', 21, 54) + pill(230, 200, 360, 'tx2: B · isplati(Y, 60)', 'note', 21, 54)
    s += arrow(450, 140, 560, 140, color=MUTED)
    s += card(570, 10, 450, 250, 'Blok 8', [], '')
    s += pill(795, 110, 380, '1. tx1', 'note', 21, 50) + pill(795, 180, 380, '2. tx2', 'note', 21, 50)
    s += text(795, 240, 'redoslijed bira predlagatelj bloka', 18, MUTED, 600)
    return 275, s, ''


def store_card(x, y, w, title, vals, changed=(), tone=''):
    s = card(x, y, w, 200, title, [], tone, title_size=21, band=44)
    for i, (k, v) in enumerate(vals):
        yy = y + 82 + i * 38
        if k in changed:
            s += f'<rect x="{x + 10}" y="{yy - 26}" width="{w - 20}" height="36" rx="6" fill="#fff3c4"/>'
        s += kv(x + 22, yy, w - 44, k, v, 21)
    return s


@fig
def trace_success():
    s = store_card(20, 10, 300, 'Pohrana prije', [('saldo', '100'), ('primljeno[X]', '0'), ('primljeno[Y]', '0')])
    s += pill(520, 70, 300, 'tx1: isplati(X, 80)', 'note', 21, 52) + arrow(330, 110, 700, 110, color=GREEN)
    s += text(520, 150, '80 ≤ 100: provjera prolazi', 20, GREEN, 700)
    s += store_card(720, 10, 300, 'Pohrana poslije', [('saldo', '20'), ('primljeno[X]', '80'), ('primljeno[Y]', '0')], ('saldo', 'primljeno[X]'), 'good')
    s += pill(270, 260, 500, 'status 1 · 50 141 gasa · nonce A: 0 → 1', 'good', 20, 50)
    s += pill(790, 260, 460, 'događaj Isplata(X, 80)', 'note', 20, 50)
    return 300, s, ''


@fig
def trace_revert():
    s = store_card(20, 10, 300, 'Pohrana prije', [('saldo', '20'), ('primljeno[X]', '80'), ('primljeno[Y]', '0')])
    s += pill(520, 70, 300, 'tx2: isplati(Y, 60)', 'note', 21, 52) + arrow(330, 110, 700, 110, color=RED)
    s += text(520, 150, '60 > 20: REVERT', 20, RED, 700)
    s += store_card(720, 10, 300, 'Pohrana poslije', [('saldo', '20'), ('primljeno[X]', '80'), ('primljeno[Y]', '0')], (), 'bad')
    s += pill(270, 260, 500, 'status 0 · 23 710 gasa · nonce B: 0 → 1', 'bad', 20, 50)
    s += pill(790, 260, 460, 'nema događaja', 'down', 20, 50)
    return 300, s, ''


@fig
def trace_oog():
    marks = [(21572, 'osnovni trošak', SLATE), (26609, 'saldo zapisan', GREEN), (28730, 'čitanje', BLUE), (40000, 'ostatak', RED)]
    s = f'<rect x="20" y="60" width="1000" height="44" rx="10" fill="#edf1f5" stroke="#c9d1d8"/>'
    x0 = 20
    for v, k, c in marks:
        x1 = 20 + 1000 * v / 40000
        s += f'<rect x="{x0}" y="60" width="{x1 - x0}" height="44" fill="{c}" opacity=".75"/>'
        x0 = x1
    s += label(20, 40, '0', 19, MUTED, 600) + label(1020, 40, 'ograničenje 40 000', 19, RED, 700, 'end')
    s += label(20 + 1000 * 21572 / 40000, 40, '21 572', 19, SLATE, 700, 'middle') + label(20 + 1000 * 28730 / 40000, 40, '28 730', 19, BLUE, 700, 'middle')
    s += text(290, 140, 'osnovni trošak', 19, SLATE, 600) + text(648, 140, 'provjera, saldo, čitanje', 18, INK, 600)
    s += text(880, 172, 'ostaje 11 270; SSTORE traži 20 000', 19, RED, 700)
    s += pill(270, 235, 500, 'pohrana se vraća: saldo opet 100', 'bad', 20, 52)
    s += pill(790, 235, 460, 'plaća se svih 40 000 gasa', 'bad', 20, 52)
    return 275, s, ''


@fig
def receipt():
    f = [('status', '1'), ('kumulativno utrošeno', '50 141'), ('zapisi (logs)', '1'), ('Bloomov filtar', '256 B')]
    s = record(20, 10, 470, 'IZVJEŠĆE ZA tx1', f, '', 21, 38, h=250)
    s += arrow(498, 135, 560, 135, color=MUTED)
    s += record(570, 10, 450, 'Zapis: događaj Isplata', [('adresa', 'Budžet'), ('tema 1', 'vrsta: Isplata'), ('tema 2', 'primatelj X'), ('podaci', 'iznos 80')], 'note', 21, 38, h=250)
    s += pill(280, 305, 520, 'aplikacije prate zapise (predavanje 09)', 'good', 20, 50)
    s += pill(800, 305, 440, 'ugovori ih ne mogu čitati', 'bad', 20, 50)
    return 345, s, ''


@fig
def block_header():
    f = [('parentHash', 'sažetak prethodnog'), ('stateRoot', 'korijen stanja'), ('transactionsRoot', 'korijen transakcija'), ('receiptsRoot', 'korijen izvješća'),
         ('logsBloom', 'filtar zapisa'), ('gasLimit, gasUsed', 'kapacitet, utrošeno'), ('baseFeePerGas', '10 gwei')]
    s = card(20, 10, 560, 340, 'Zaglavlje bloka 8 (izbor polja)', [], '', title_size=21)
    for i, (k, v) in enumerate(f):
        y = 92 + i * 38
        s += mono(42, y, k, 19, INK, 700, 'start') + label(560, y, v, 19, MUTED, 400, 'end')
    for i, (t, c) in enumerate((('stablo stanja', BLUE), ('stablo transakcija', AMBER), ('stablo izvješća', GREEN))):
        y = 130 + i * 38
        s += arrow(588, y - 6, 700, 60 + i * 100, color=MUTED)
        s += panel(710, 20 + i * 108, 310, 90, t, '', c, 19)
    return 360, s, ''


@fig
def exec_vs_consensus():
    s = panel(20, 10, 1000, 110, 'Konsenzus (predavanje 06)', 'tko predlaže blok · redoslijed transakcija · konačnost', VIOLET, 21)
    s += panel(20, 210, 1000, 110, 'Izvršavanje (ovo predavanje)', 'EVM · svjetsko stanje · gas · izvješća i događaji', BLUE, 21)
    s += arrow(380, 128, 380, 202, color=MUTED) + label(395, 172, 'blok: redoslijed transakcija', 19, MUTED, 600)
    s += arrow(660, 202, 660, 128, color=MUTED) + label(675, 172, 'korijen stanja, izvješća', 19, MUTED, 600)
    return 335, s, ''


@fig
def counter():
    items = ['„Neuspjela ne košta”|REVERT: plaća se utrošeni gas',
             '„Ugovor dohvaća tečaj”|EVM nema mreže; izvršavanje je determinističko',
             '„Gas je kriptovaluta”|gas je mjera rada; plaća se u ETH']
    return 12 + len(items) * 100 + 4, rows(items, title_x=245, sub_x=690), ''


@fig
def recap():
    items = ['Računi|stanje je preslikavanje adresa u račune',
             'EVM|svaki čvor deterministički izvršava isti kod',
             'Gas|ograničava i naplaćuje izvršavanje',
             'Prekid|REVERT poništava promjene, ali ne i naknadu']
    return 12 + len(items) * 100 + 4, rows(items, title_x=180, sub_x=640), ''


@fig
def next_question():
    s = pill(520, 50, 1000, 'Tko predlaže blok i kada je odluka konačna?', 'plain', 26, 72)
    s += text(520, 142, 'Ethereum je 2022. dokaz rada zamijenio dokazom uloga', 23, INK)
    s += text(520, 190, 'predavanje 06: Dokaz uloga i moderni Ethereum', 23, BLUE, 700)
    return 215, s, ''


if __name__ == '__main__':
    for name, fn in FIG.items():
        height, body, caption = fn()
        export(name, height, body, caption)
    print('Exported', len(FIG), 'SVG/PDF pairs')
