"""Original editable BA 06 illustrations, exported to SVG and vector PDF.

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
def recap_execution():
    s = panel(20, 10, 1000, 110, 'Konsenzus: tko bira redoslijed?', 'otvoreno pitanje iz predavanja 05', VIOLET, 21)
    s += panel(20, 210, 1000, 110, 'Izvršavanje (predavanje 05)', 'EVM · svjetsko stanje · gas · tx1 uspijeva, tx2 se poništava', BLUE, 21)
    s += arrow(380, 128, 380, 202, color=MUTED) + label(395, 172, 'blok: redoslijed transakcija', 19, MUTED, 600)
    s += arrow(660, 202, 660, 128, color=MUTED) + label(675, 172, 'korijen stanja, izvješća', 19, MUTED, 600)
    return 335, s, ''


@fig
def pow_cost():
    items = ['Glas po radu|Sybil napad ne pomaže: ključevi dijele istu snagu',
             'Cijena|energija se troši namjerno, stalno i izvan sustava',
             'Konačnost|probabilistička: rizik pada s brojem potvrda',
             'Kazna|napadač ne gubi uređaje; može pokušati ponovno']
    return 12 + len(items) * 100 + 4, rows(items, title_x=190, sub_x=640), ''


@fig
def stake_vote():
    s = panel(20, 10, 480, 270, 'Dokaz rada', '', AMBER, 21)
    s += text(260, 110, 'glas = udio računalne snage', 22, INK, 700) + text(260, 160, 'trošak: energija i sklopovlje', 20, INK)
    s += text(260, 200, 'izvan blockchaina', 20, MUTED, 600)
    s += panel(540, 10, 480, 270, 'Dokaz uloga', '', GREEN, 21)
    s += text(780, 110, 'glas = udio zaključanog ETH', 22, INK, 700) + text(780, 160, 'trošak: kapital koji se može oduzeti', 20, INK)
    s += text(780, 200, 'unutar blockchaina, zapisan u stanju', 20, MUTED, 600)
    s += pill(520, 320, 1000, '1000 ključeva s istim ulogom imaju isti ukupni glas kao jedan ključ', 'plain', 21, 52)
    return 355, s, ''


@fig
def validator_life():
    steps = [('1', 'polog ≥ 32 ETH', 'plain'), ('2', 'red čekanja', 'plain'), ('3', 'aktivan', 'good'), ('4', 'izlaz', 'plain')]
    s = ''
    for i, (n, t, tone) in enumerate(steps):
        x = 140 + i * 250
        s += pill(x, 60, 230, f'{n}  {t}', tone, 19, 60)
        if i < 3:
            s += arrow(x + 118, 60, x + 132, 60, color=MUTED)
    s += text(640, 115, 'predlaže i glasa', 18, GREEN, 600)
    s += pill(640, 190, 520, 'prekršaj: kazna i prisilni izlaz', 'bad', 20, 54)
    s += arrow(640, 126, 640, 160, color=RED)
    s += label(20, 250, 'efektivni ulog: najmanje 32 ETH, od 2025. najviše 2048 ETH po validatoru', 20, MUTED, 600)
    return 270, s, ''


@fig
def merge():
    s = panel(20, 10, 470, 250, 'Prije: do 15. 9. 2022.', '', AMBER, 21)
    s += pill(255, 120, 400, 'izvršavanje (EVM, stanje)', 'plain', 20, 52) + pill(255, 195, 400, 'konsenzus: dokaz rada', 'note', 20, 52)
    s += panel(550, 10, 470, 250, 'Poslije: Spajanje (The Merge)', '', GREEN, 21)
    s += pill(785, 120, 400, 'izvršavanje (EVM, stanje): isto', 'plain', 20, 52) + pill(785, 195, 400, 'konsenzus: dokaz uloga', 'good', 20, 52)
    s += arrow(498, 135, 542, 135, color=MUTED)
    s += pill(520, 305, 1000, 'stanje, računi i ugovori ostali su isti; potrošnja energije pala je za oko 99,95 %', 'plain', 20, 50)
    return 340, s, ''


@fig
def slots():
    s = label(20, 30, 'epoha = 32 utora × 12 s = 6,4 min', 22, INK, 700)
    for i in range(32):
        x = 20 + i * 31.2
        miss = i in (5, 19)
        s += f'<rect x="{x}" y="55" width="27" height="70" rx="5" fill="{"#f1f3f5" if miss else "#e7f3fb"}" stroke="{"#b5c0c8" if miss else BLUE}" stroke-width="1.6"' + (' stroke-dasharray="4 3"' if miss else '') + '/>'
    s += f'<rect x="20" y="55" width="27" height="70" rx="5" fill="#e2f2e9" stroke="{GREEN}" stroke-width="2.4"/>'
    s += label(20, 160, '↑ prvi utor: kontrolna točka', 19, GREEN, 700)
    s += label(20 + 5 * 31.2 + 13, 195, '↑ prazan utor (predlagatelj izvan mreže)', 19, MUTED, 600, 'start')
    s += label(1020, 160, 'svaki utor: jedan predlagatelj, jedan odbor', 19, BLUE, 700, 'end')
    return 215, s, ''


@fig
def proposer_committee():
    s = node(20, 90, 230, 110, 'Predlagatelj', 'utor 8, odabran slučajno')
    s += arrow(258, 145, 360, 145, color=MUTED)
    s += mini_block(370, 95, 230, 'Blok (utor 8)', 'tx1, tx2')
    s += arrow(608, 145, 690, 145, color=MUTED)
    for i, n in enumerate(('V3', 'V7', 'V12', 'V20')):
        s += node(700 + (i % 2) * 165, 20 + (i // 2) * 135, 150, 100, n, 'glasa')
    s += label(860, 290, 'odbor utora 8', 19, MUTED, 700, 'middle')
    return 305, s, ''


@fig
def attestation():
    f = [('validator', 'V7'), ('utor', '8'), ('glas za vrh', 'blok utora 8'), ('izvor (source)', 'kontrolna točka e1'), ('cilj (target)', 'kontrolna točka e2')]
    s = record(20, 10, 560, 'GLAS VALIDATORA (attestation)', f, '', 21, 40, h=270)
    s += panel(620, 10, 400, 120, 'LMD-GHOST', 'glas za vrh bira granu', BLUE, 20)
    s += panel(620, 150, 400, 120, 'Casper FFG', 'izvor i cilj vode finalnosti', GREEN, 20)
    s += arrow(588, 120, 612, 80, color=MUTED) + arrow(588, 200, 612, 210, color=MUTED)
    s += label(20, 310, 'potpisan ključem validatora; vrijedi samo uz ulog', 19, MUTED, 600)
    return 325, s, ''


@fig
def ghost():
    pos = {'0': (90, 150), '1': (270, 150), '2a': (450, 55), '3a': (630, 55), '4a': (810, 55), '2b': (450, 240), '3b': (630, 200), '3c': (630, 285)}
    par = {'1': '0', '2a': '1', '3a': '2a', '4a': '3a', '2b': '1', '3b': '2b', '3c': '2b'}
    w = {'0': 10, '1': 10, '2a': 3, '3a': 3, '4a': 3, '2b': 7, '3b': 3, '3c': 2}
    on = {'0', '1', '2b', '3b'}
    s = ''
    for c, p in par.items():
        (x1, y1), (x2, y2) = pos[p], pos[c]
        s += f'<path d="M{x1 + 62},{y1} L{x2 - 62},{y2}" stroke="{BLUE if c in on else "#b3c4d0"}" stroke-width="{4 if c in on else 2}"/>'
    for k, (x, y) in pos.items():
        s += card(x - 60, y - 32, 120, 64, f'blok {k}', [], 'good' if k in on else '', 19, 17, 34)
        s += text(x, y + 25, f'{w[k]} glasova', 16, GREEN if k in on else MUTED, 600)
    s += label(1020, 60, 'najdulja grana', 19, MUTED, 600, 'end') + label(705, 206, '← vrh po LMD-GHOST', 19, GREEN, 700, 'start')
    return 325, s, ''


@fig
def finality():
    xs = [20, 290, 560, 810]
    names = [('e1', 'finalizirana', 'good'), ('e2', 'finalizirana', 'good'), ('e3', 'opravdana', ''), ('e4', 'predložena', 'note')]
    s = ''
    for x, (n, st, tone) in zip(xs, names):
        s += card(x, 40, 210, 110, f'točka {n}', [st], tone, 21, 20)
    for a, b in ((0, 1), (1, 2), (2, 3)):
        s += arrow(xs[a] + 216, 95, xs[b] - 6, 95, color=MUTED)
    s += bracket(125, 395, 190, '≥ 2/3 uloga: izvor e1, cilj e2', GREEN, False)
    s += bracket(395, 665, 250, '≥ 2/3 uloga: izvor e2, cilj e3', BLUE, False)
    s += label(20, 330, 'točka je opravdana kad je cilj glasova 2/3 uloga; finalizirana kad je i sljedeća opravdana', 19, MUTED, 600)
    return 345, s, ''


@fig
def overlap():
    s = f'<rect x="20" y="40" width="1000" height="60" rx="10" fill="#edf1f5" stroke="#c9d1d8"/>' + label(20, 28, 'ukupni ulog', 19, MUTED, 700) + ''.join(label(20 + 1000 * k / 3, 80, t, 20, INK, 700, 'middle') for k, t in ((1, '1/3'), (2, '2/3')))
    s += f'<rect x="20" y="130" width="{1000 * 2 / 3}" height="56" rx="10" fill="{BLUE}" opacity=".8"/>' + text(20 + 1000 / 6, 166, 'glasovi za L: 2/3', 21, '#ffffff', 700)
    s += f'<rect x="{20 + 1000 / 3}" y="210" width="{1000 * 2 / 3}" height="56" rx="10" fill="{VIOLET}" opacity=".8"/>' + text(20 + 1000 * 5 / 6, 246, 'glasovi za D: 2/3', 21, '#ffffff', 700)
    s += f'<rect x="{20 + 1000 / 3}" y="120" width="{1000 / 3}" height="156" rx="10" fill="none" stroke="{RED}" stroke-width="3.5" stroke-dasharray="8 6"/>'
    s += text(520, 310, 'preklapanje ≥ 1/3: ti su validatori glasali dvaput i to se može dokazati', 21, RED, 700)
    return 330, s, ''


@fig
def offences():
    items = ['Dvostruki prijedlog|dva različita bloka za isti utor',
             'Dvostruki glas|dva različita cilja u istoj epohi',
             'Okružujući glas|glas koji „obuhvaća” vlastiti raniji glas']
    return 12 + len(items) * 100 + 4, rows(items, title_x=230, sub_x=680), ''


@fig
def slashing_timeline():
    s = f'<path d="M40,110 H1000" stroke="#b3c4d0" stroke-width="3"/>'
    for x, d, t, sub_, c in ((60, 'dan 1', 'početna kazna', '1/4096 efektivnog uloga', RED), (420, 'oko dana 18', 'korelacijska kazna', 'raste s ukupnim kažnjenim ulogom', RED),
                             (800, 'dan 36', 'prisilni izlaz', 'validator izlazi iz skupa', MUTED)):
        s += f'<circle cx="{x + 60}" cy="110" r="12" fill="{c}"/>' + text(x + 60, 75, d, 21, c, 700)
        s += text(x + 60, 155, t, 21, INK, 700) + text(x + 60, 185, sub_, 18, MUTED)
    s += pill(520, 245, 1000, 'kazna je najveća kad prekrši mnogo validatora istodobno: do cijelog uloga', 'bad', 20, 50)
    return 280, s, ''


@fig
def leak():
    s = ''
    for i, (on, off) in enumerate(((60, 40), (60, 38.5), (60, 34.4), (60, 29.8))):  # 40·exp(−t²/2^25), t = 225 epoha na dan
        y = 30 + i * 62
        tot = on + off
        w1, w2 = 700 * on / 100, 700 * off / 100
        s += label(20, y + 32, f'dan {(0, 5, 10, 14)[i]}', 20, INK, 600)
        s += f'<rect x="150" y="{y}" width="{w1}" height="44" rx="8" fill="{GREEN}" opacity=".85"/><rect x="{150 + w1}" y="{y}" width="{w2}" height="44" rx="8" fill="#a4b0ba"/>'
        s += label(160 + w1 + w2, y + 30, f'aktivni {round(100 * on / tot)} %', 20, GREEN if on / tot >= 2 / 3 else INK, 700)
    s += label(20, 290, 'približan izračun za 60 % aktivnih: finalnost se vraća nakon oko dva tjedna', 19, MUTED, 600)
    return 305, s, ''


@fig
def two_clients():
    s = f'<rect x="20" y="10" width="1000" height="150" rx="16" fill="#f3effa" stroke="{VIOLET}" stroke-width="2"/>'
    s += text(520, 46, 'klijent konsenzusa (beacon chain)', 22, VIOLET, 700) + text(520, 82, 'validatori, utori, glasovi, finalnost', 20, INK)
    s += f'<rect x="300" y="100" width="440" height="46" rx="10" fill="#ffffff" stroke="{VIOLET}"/>' + text(520, 130, 'beacon blok sadrži izvršni payload', 19, INK, 600)
    s += f'<rect x="20" y="250" width="1000" height="110" rx="16" fill="#e7f3fb" stroke="{BLUE}" stroke-width="2"/>'
    s += text(520, 290, 'izvršni klijent', 22, BLUE, 700) + text(520, 326, 'EVM, svjetsko stanje, transakcije na čekanju', 20, INK)
    s += arrow(400, 168, 400, 242, color=MUTED) + arrow(640, 242, 640, 168, color=MUTED)
    s += label(410, 212, 'Engine API: izvrši payload', 18, MUTED, 600) + label(650, 212, 'valjano? korijen stanja', 18, MUTED, 600)
    return 375, s, ''


@fig
def tx_journey():
    steps = [('A potpiše tx1', 'plain'), ('na čekanju', 'plain'), ('u bloku utora 8', 'note'), ('opravdana', 'plain'), ('finalizirana', 'good')]
    times = ['0 s', 'sekunde', '≤ 12 s', '~ 1 epoha', '~ 2 epohe (~13 min)']
    s = ''
    for i, ((t, tone), tm) in enumerate(zip(steps, times)):
        x = 112 + i * 204
        s += pill(x, 60, 190, t, tone, 18, 58) + text(x, 125, tm, 18, MUTED, 600)
        if i < 4:
            s += arrow(x + 96, 60, x + 108, 60, color=MUTED)
    s += pill(520, 195, 1000, 'nakon finalizacije poništenje traži spaljivanje najmanje 1/3 cijelog uloga', 'good', 20, 50)
    return 230, s, ''


@fig
def l1_limit():
    s = ''
    for i, n in enumerate(('Čvor 1', 'Čvor 2', 'Čvor 3', 'Čvor …')):
        s += node(20 + i * 255, 20, 235, 100, n, 'izvršava svaku transakciju')
    s += pill(520, 175, 1000, 'propusnost određuje najsporiji čvor kojeg želimo zadržati u mreži', 'plain', 21, 54)
    s += pill(520, 250, 1000, 'ograničenje gasa bloka čuva decentralizaciju, ali ograničava broj transakcija', 'note', 21, 54)
    return 285, s, ''


@fig
def rollup():
    s = panel(20, 10, 480, 260, 'Rollup (sloj 2)', '', VIOLET, 21)
    s += pill(260, 110, 400, 'izvršava tisuće transakcija', 'plain', 20, 50) + pill(260, 180, 400, 'sažme ih u jedan paket', 'plain', 20, 50)
    s += arrow(508, 140, 552, 140, color=MUTED)
    s += panel(560, 10, 460, 260, 'Ethereum (sloj 1)', '', BLUE, 21)
    s += pill(790, 110, 400, 'podaci paketa (blobovi)', 'note', 20, 50) + pill(790, 180, 400, 'novi korijen stanja + dokaz', 'good', 20, 50)
    s += label(20, 310, 'sloj 1 čuva podatke i provjerava dokaze; ne izvršava svaku transakciju rollupa', 19, MUTED, 600)
    return 325, s, ''


@fig
def rollup_kinds():
    s = panel(20, 10, 490, 270, 'Optimistični rollup', '', AMBER, 21)
    s += text(265, 110, 'pretpostavlja da je paket ispravan', 20, INK, 700) + text(265, 150, 'svatko može podnijeti dokaz prijevare', 20, INK)
    s += text(265, 200, 'povlačenje na L1: oko 7 dana', 21, AMBER, 700)
    s += panel(530, 10, 490, 270, 'ZK rollup', '', GREEN, 21)
    s += text(775, 110, 'uz paket šalje dokaz valjanosti', 20, INK, 700) + text(775, 150, 'L1 provjerava dokaz odmah', 20, INK)
    s += text(775, 200, 'nema razdoblja osporavanja', 21, GREEN, 700)
    return 295, s, ''


@fig
def counter():
    items = ['„51 % uloga krade tuđi ETH”|nema tuđe ključeve; pravila izvršavanja vrijede',
             '„Finalizirano je nepromjenjivo”|poništenje traži spaljivanje ≥ 1/3 uloga',
             '„Rollup je odvojen lanac”|podaci i dokazi objavljuju se na L1']
    return 12 + len(items) * 100 + 4, rows(items, title_x=255, sub_x=700), ''


@fig
def recap():
    items = ['Ulog|glas je zaključan ETH koji se može oduzeti',
             'Uloge|predlagatelj po utoru, odbori glasaju svake epohe',
             'Finalnost|2/3 uloga u dvije epohe; poništenje stoji ≥ 1/3 uloga',
             'Slojevi|konsenzus bira, izvršavanje računa; L2 rasterećuje L1']
    return 12 + len(items) * 100 + 4, rows(items, title_x=180, sub_x=640), ''


@fig
def next_question():
    s = pill(520, 50, 1000, 'Kako poslovna radnja postaje provjerljiva promjena stanja ugovora?', 'plain', 24, 72)
    s += text(520, 142, 'ugovor Budžet iz predavanja 05, napisan u stvarnom jeziku', 23, INK)
    s += text(520, 190, 'predavanje 07: Pametni ugovori u Solidityju', 23, BLUE, 700)
    return 215, s, ''


if __name__ == '__main__':
    for name, fn in FIG.items():
        height, body, caption = fn()
        export(name, height, body, caption)
    print('Exported', len(FIG), 'SVG/PDF pairs')
