"""Original editable BA 10 illustrations, exported to SVG and vector PDF.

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


def lines(x, y, items, size=23, step=42, bold=()):
    """Left-aligned statements inside a card or panel."""
    return ''.join(label(x, y + i * step, t, size, INK, 700 if i in bold else 400) for i, t in enumerate(items))


def blk(x, y, w, h, title, sub, tone='good', mono_sub=True):
    """An IPFS block: name on top, CID ending below."""
    fill, stroke, ink = {'good': ('#e9f5ee', '#9fcdb1', GREEN), 'new': ('#fff6ea', '#ebcf9f', '#8a5a1c'), 'down': ('#f1f3f5', '#c9d1d8', MUTED)}[tone]
    dash = ' stroke-dasharray="6 5"' if tone == 'down' else ''
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="1.8"{dash}/>'
    s += text(x + w / 2, y + h / 2 - 6, title, 22, ink, 700)
    return s + (mono if mono_sub else text)(x + w / 2, y + h / 2 + 24, sub, 18)


@fig
def recap_09():
    s = panel(20, 10, 490, 270, 'Predavanje 09', '', VIOLET)
    s += lines(48, 118, ('sučelje u pregledniku čita registar', 'novčanik potpisuje transakcije', 'ugovor čuva sažetak datoteke', 'zapis ima 32 bajta'), 23)
    s += panel(530, 10, 490, 270, 'Otvoreno za danas', '', RED)
    s += lines(558, 118, ('gdje je sama slika plakata?', 'gdje je opis rada?', 'kako ih dohvatiti i provjeriti', 'prema zapisu u registru?'), 23)
    return 295, s, ''


@fig
def chain_cost():
    # measured 2026-12-16 on Hardhat 3.25 (solc 0.8.39, osaka): first k KiB of plakat.png stored as contract bytes
    data = [('1 KiB', 770891), ('4 KiB', 2950571), ('16 KiB', 11669255), ('23 KiB', 16755183)]
    cap, x0, scale = 16777216, 130, 700 / 17000000
    s = label(20, 34, 'Gas za upis podataka u pohranu ugovora', 24, INK)
    for i, (k, g) in enumerate(data):
        y = 64 + i * 70
        s += label(x0 - 16, y + 34, k, 24, INK, 700, 'end')
        s += f'<rect x="{x0}" y="{y + 5}" width="{g * scale:.0f}" height="42" rx="7" fill="{BLUE}" opacity=".85"/>'
        inside = g > 9e6
        s += mono(x0 + g * scale + (-14 if inside else 14), y + 34, f'{g:,}'.replace(',', ' '), 23, '#ffffff' if inside else INK, 700, 'end' if inside else 'start')
    xc = x0 + cap * scale
    s += f'<path d="M{xc:.0f},56 V350" stroke="{RED}" stroke-width="3" stroke-dasharray="8 6"/>'
    s += label(xc + 12, 92, 'najviše po', 21, RED) + label(xc + 12, 120, 'transakciji', 21, RED) + mono(xc + 12, 152, '16 777 216', 20, RED, 700, 'start')
    return 360, s, ''


@fig
def location_vs_content():
    s = card(20, 10, 490, 320, 'Adresa lokacije (URL)', [], 'note', 25, band=54)
    s += mono(265, 112, 'https://muzej.example/plakat.png', 22, INK, 700)
    s += lines(48, 170, ('kaže GDJE se datoteka nalazi', 'ista adresa, a sadržaj se', 'može zamijeniti', 'odgovara samo taj poslužitelj'), 23)
    s += card(530, 10, 490, 320, 'Adresa sadržaja (CID)', [], 'good', 25, band=54)
    s += mono(775, 112, 'ipfs://bafybeidxzz…mx6lnoxi', 22, INK, 700)
    s += lines(558, 170, ('kaže KOJI je to sadržaj', 'drugi sadržaj ima drugi CID', 'može ga poslužiti svaki čvor', 'koji ima iste bajtove'), 23)
    return 345, s, ''


@fig
def cid_anatomy():
    s = mono(520, 44, 'bafkreibnmvatkulpcxqgi53tgjwsgmtw7zzouc52zw53r2mgdszatlxgxe', 25, INK, 700)
    parts = [('b', 'zapis', 'base32', 124), ('01', 'verzija', 'CIDv1', 124), ('55', 'kodek', 'raw', 124),
             ('12', 'funkcija', 'sha2-256', 134), ('20', 'duljina', '32 bajta', 134)]
    x = 14
    s += f'<path d="M{x + 5},76 V66 H{x + 109} V76" fill="none" stroke="{BLUE}" stroke-width="2.4"/>'
    s += f'<path d="M{x + 129},76 V66 H1026 V76" fill="none" stroke="{MUTED}" stroke-width="2.4"/>'
    for v, k, d, w in parts:
        s += f'<rect x="{x}" y="90" width="{w - 10}" height="150" rx="12" fill="#f6f9fb" stroke="#c6dbe8" stroke-width="1.6"/>'
        s += mono(x + (w - 10) / 2, 138, v, 32, BLUE, 700) + text(x + (w - 10) / 2, 180, k, 23, INK, 700) + text(x + (w - 10) / 2, 214, d, 22, '#536b7b')
        x += w
    s += f'<rect x="{x}" y="90" width="{1026 - x}" height="150" rx="12" fill="#e9f5ee" stroke="#9fcdb1" stroke-width="1.6"/>'
    c = x + (1026 - x) / 2
    s += mono(c, 138, '2d654135…09aee6b9', 28, GREEN, 700) + text(c, 180, 'sažetak', 23, INK, 700) + text(c, 214, 'sha256(ikona.png)', 22, '#536b7b')
    return 255, s, ''


CHUNKS = [('komad 1', '…2dv5vgopdm', '262 144 B'), ('komad 2', '…hl2rwihnpm', '262 144 B'), ('komad 3', '…yzopnmm22ye', '262 144 B'), ('komad 4', '…l4r3kkjfyu', '122 818 B')]


@fig
def merkle_dag():
    s = card(250, 8, 540, 150, 'korijen plakata (208 B)', ['bafybeidxzz…mx6lnoxi', 'popis: CID i veličina svakog komada'], 'good', 25, 22, 52)
    for i, (name, c, n) in enumerate(CHUNKS):
        x = 14 + i * 256
        s += arrow(380 + i * 93, 162, x + 122, 236)
        s += card(x, 242, 244, 138, name, [c, n], '', 24, 22, 50)
    return 392, s, ''


@fig
def change_dag():
    s = blk(60, 8, 400, 92, 'stari korijen', 'bafybeidxzz…mx6lnoxi') + blk(580, 8, 400, 92, 'novi korijen', 'bafybeib6jx…pwmr6tm', 'new')
    xs = [14, 222, 430, 638, 846]
    names = [('komad 1', '…5vgopdm', 'good'), ('stari komad 2', '…rwihnpm', 'good'), ('novi komad 2', '…rkgybkai', 'new'), ('komad 3', '…nmm22ye', 'good'), ('komad 4', '…3kkjfyu', 'good')]
    for x, (n, c, t) in zip(xs, names):
        s += blk(x, 262, 180, 96, n, c, t)
    for k, i in enumerate((0, 1, 3, 4)):
        s += arrow(150 + k * 75, 104, xs[i] + 78, 256)
    for k, i in enumerate((0, 2, 3, 4)):
        s += arrow(660 + k * 75, 104, xs[i] + 104, 256, color='#c27612').replace('arrow-blue', 'arrow-amber')
    s = f'<defs><marker id="arrow-amber" markerWidth="18" markerHeight="18" refX="14" refY="9" orient="auto" markerUnits="userSpaceOnUse"><path d="M2,2 L18,9 L2,16 Z" fill="#c27612"/></marker></defs>' + s
    return 370, s, ''


@fig
def ipfs_node():
    s = node(14, 12, 250, 376, 'IPFS čvor', 'npr. program kubo')
    items = ['Pohrana blokova|čuva blokove pod njihovim CID-ovima', 'Usmjeravanje sadržaja|pronalazi čvorove koji imaju traženi CID', 'Razmjena blokova|šalje i prima blokove (protokol Bitswap)', 'Pristupnik|poslužuje sadržaj preko HTTP-a']
    for i, it in enumerate(items):
        t, d = it.split('|')
        y = 12 + i * 97
        s += f'<rect x="290" y="{y}" width="736" height="85" rx="14" fill="#f6f9fb" stroke="#dfe8ee"/><rect x="290" y="{y}" width="9" height="85" rx="4.5" fill="{ROW_COLOURS[i]}"/>'
        s += label(318, y + 36, t, 25, ROW_COLOURS[i]) + label(318, y + 68, d, 22, INK, 400)
    return 400, s, ''


@fig
def retrieval():
    xs = {'v': 150, 'd': 520, 'm': 890}
    names = {'v': 'čvor posjetitelja', 'd': 'DHT', 'm': 'čvor muzeja'}
    msgs = [('v', 'd', 'tko ima bafybeidxzz…?', 1), ('d', 'v', 'čvor muzeja', 0), ('v', 'm', 'želim korijen', 2), ('m', 'v', 'korijen (208 B)', 0),
            ('v', 'm', 'želim komade 1–4', 4), ('m', 'v', 'četiri komada', 0)]
    ys = [112, 158, 204, 250, 358, 404]
    s = ''
    for k, x in xs.items():
        s += line(x, 66, x, 480) + box(x - 125, 8, 250, 58, names[k])
    for (a, b, t, n), y in zip(msgs, ys):
        d = 1 if xs[b] > xs[a] else -1
        s += arrow(xs[a] + d * 6, y, xs[b] - d * 6, y, color=BLUE)
        near = (xs['v'] + xs['d']) / 2
        s += text(near, y - 12, t, 22, INK, 600 if n else 400)
        if n:
            s += f'<circle cx="{xs[a]}" cy="{y}" r="16" fill="{BLUE}"/>' + text(xs[a], y + 7, str(n), 19, '#ffffff', 700)
    for y, n, t in ((300, 3, 'sažetak korijena odgovara CID-u'), (454, 5, 'svaki komad odgovara CID-u iz korijena')):
        s += pill(368, y, 540, '', 'good', 21, 42) + text(385, y + 8, t, 22, GREEN, 700) + f'<circle cx="{118}" cy="{y}" r="16" fill="{GREEN}"/>' + text(118, y + 7, str(n), 19, '#ffffff', 700)
    return 490, s, ''


@fig
def pin_gc():
    s = card(14, 8, 480, 330, 'Prije čišćenja', [], '', 24, band=52) + card(546, 8, 480, 330, 'Nakon čišćenja', [], '', 24, band=52)
    s += arrow(498, 180, 540, 180)
    for x, after in ((30, False), (562, True)):
        s += tag(x + 112, 88, 'pin: plakat.png', GREEN, 21, 220)
        s += tag(x + 336, 88, 'izmijenjena', MUTED, 21, 200)
        s += blk(x, 116, 218, 84, 'korijen', '…mx6lnoxi')
        s += blk(x + 230, 116, 218, 84, 'novi korijen', 'obrisan' if after else '…pwmr6tm', 'down', not after)
        s += blk(x, 212, 142, 108, '1, 3 i 4', 'zajednički', 'good', False) + blk(x + 153, 212, 142, 108, 'komad 2', '…wihnpm')
        s += blk(x + 306, 212, 142, 108, 'novi 2', 'obrisan' if after else '…gybkai', 'down', not after)
    return 350, s, ''


@fig
def availability():
    head = ('Tko ima blokove plakata?', 'Može li ih netko dohvatiti?')
    s = label(20, 32, head[0], 24, MUTED) + label(590, 32, head[1], 24, MUTED)
    rows_ = [('čvor muzeja: uključen, pin', 'da', 'good'), ('čvor muzeja: isključen, pin', 'ne, dok se ponovno ne uključi', 'bad'),
             ('muzej isključen, pružatelj: pin', 'da, od pružatelja', 'good'),
             ('samo posjetitelj, bez pina', 'da, do čišćenja pohrane', 'note'), ('nijedan čvor', 'ne; CID je i dalje ispravan', 'bad')]
    for i, (a, b, tone) in enumerate(rows_):
        y = 52 + i * 66
        s += f'<path d="M20,{y} H1020" stroke="#dfe8ee" stroke-width="1.5"/>'
        s += label(20, y + 42, a, 24, INK, 600) + pill(805, y + 33, 430, b, tone, 22, 48)
    return 388, s, ''


@fig
def gateway_trust():
    s = card(14, 8, 496, 330, 'Pristupnik šalje gotovu datoteku', [], 'note', 25, band=54)
    s += mono(262, 112, 'GET /ipfs/CID', 23, INK, 700)
    s += lines(42, 170, ('provjerava samo pristupnik', 'preglednik prima PNG bez CID-ova', 'krivotvorena slika izgleda', 'kao ispravan odgovor'), 23)
    s += card(530, 8, 496, 330, 'Pristupnik šalje blok', [], 'good', 25, band=54)
    s += mono(778, 112, 'GET /ipfs/CID?format=raw', 23, INK, 700)
    s += lines(558, 170, ('klijent računa sažetak bloka', 'i uspoređuje ga s CID-om', 'krivotvoren blok ima drugi CID', 'i klijent ga odbacuje'), 23)
    return 350, s, ''


@fig
def architecture():
    s = record(14, 12, 350, 'Ugovor Registar, rad 1', [('sazetak', '0x0d16ffa5…'), ('metapodaci', 'bafkreibr7…')], 'acct', 22, 50, 54, 200)
    s += record(420, 12, 320, 'metapodaci.json', [('name', 'Plakat izložbe'), ('image', 'ipfs://bafy…')], 'note', 22, 50, 54, 200)
    s += record(796, 12, 230, 'plakat.png', [('CID', 'bafybeidx…'), ('bajtova', '909 250')], 'note', 22, 50, 54, 200)
    s += arrow(366, 150, 414, 150) + arrow(742, 150, 790, 150)
    s += f'<path d="M910,214 V316 H130 V222" fill="none" stroke="{GREEN}" stroke-width="3.2" stroke-dasharray="8 6"/>'
    s += f'<path d="M122,232 L130,216 L138,232 Z" fill="{GREEN}"/>'
    s += f'<rect x="250" y="292" width="540" height="48" fill="#ffffff"/>' + text(520, 324, 'keccak256(slika) = sazetak u registru?', 25, GREEN, 700)
    return 350, s, ''


@fig
def nft():
    s = record(14, 12, 350, 'Ugovor ERC-721', [('ownerOf(1)', '0xf39F…2266'), ('tokenURI(1)', 'ipfs://bafk…')], 'acct', 22, 50, 54, 190)
    s += record(420, 12, 320, 'metapodaci.json', [('name', 'Plakat izložbe'), ('image', 'ipfs://bafy…')], 'note', 22, 50, 54, 190)
    s += record(796, 12, 230, 'plakat.png', [('CID', 'bafybeidx…'), ('bajtova', '909 250')], 'note', 22, 50, 54, 190)
    s += arrow(366, 150, 414, 150) + arrow(742, 150, 790, 150)
    return 215, s, ''


@fig
def counter():
    items = ['Zapisano je na IPFS-u, pa je dostupno zauvijek.|Dostupno je dok ga barem jedan uključen čvor čuva.',
             'CID dokazuje da je muzej autor plakata.|CID određuje bajtove; autora i istinitost ne dokazuje.',
             'Datoteka je privatna jer CID nitko ne pogađa.|CID je javan čim ga objavimo ili zapišemo u registar.']
    s = ''
    for i, it in enumerate(items):
        a, b = it.split('|')
        y = 10 + i * 124
        s += f'<rect x="14" y="{y}" width="1012" height="110" rx="14" fill="#f6f9fb" stroke="#dfe8ee"/><rect x="14" y="{y}" width="9" height="110" rx="4.5" fill="{ROW_COLOURS[i]}"/>'
        s += label(44, y + 44, '„' + a + '”', 24, RED) + label(44, y + 84, b, 25, GREEN)
    return 385, s, ''


@fig
def recap():
    items = ['Trošak|datoteke ostaju izvan ugovora; u ugovoru su sažetak i CID', 'Identitet|CID nastaje iz sadržaja, pa ga primatelj sam provjerava',
             'Dostupnost|netko mora čuvati blokove: pin, više čvorova, nadzor', 'Povezivanje|ugovor upućuje na metapodatke, a metapodaci na sliku']
    s = ''
    for i, it in enumerate(items):
        a, b = it.split('|')
        y = 10 + i * 92
        s += f'<rect x="14" y="{y}" width="1012" height="80" rx="14" fill="#f6f9fb" stroke="#dfe8ee"/><rect x="14" y="{y}" width="9" height="80" rx="4.5" fill="{ROW_COLOURS[i]}"/>'
        s += label(44, y + 49, a, 26, ROW_COLOURS[i]) + label(230, y + 49, b, 24, INK, 400)
    return 385, s, ''


@fig
def next_question():
    s = node(14, 110, 190, 110, 'sučelje')
    steps = [('1 upit', 'popis događaja Registriran'), ('2 upita po radu', 'stanje rada i CID metapodataka'), ('2 dohvata po radu', 'metapodaci i slika')]
    for i, (a, b) in enumerate(steps):
        y = 12 + i * 110
        s += arrow(208, 165, 296, y + 44)
        s += f'<rect x="300" y="{y}" width="430" height="90" rx="14" fill="#f6f9fb" stroke="#dfe8ee"/>' + label(322, y + 38, a, 25, BLUE) + label(322, y + 70, b, 22, INK, 400)
    s += panel(770, 12, 256, 310, '1000 radova', '', RED, 23)
    s += mono(898, 170, '4001', 46, RED, 700) + text(898, 212, 'zahtjev za', 24) + text(898, 244, 'jedan prikaz', 24)
    return 335, s, ''


if __name__ == '__main__':
    for name, fn in FIG.items():
        height, body, caption = fn()
        export(name, height, body, caption)
    print('Exported', len(FIG), 'SVG/PDF pairs')
