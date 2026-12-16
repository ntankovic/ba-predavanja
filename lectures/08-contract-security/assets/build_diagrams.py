"""Original editable BA 08 illustrations, exported to SVG and vector PDF.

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
def recap_07():
    s = panel(20, 10, 490, 250, 'Predavanje 07: registar radova', '', VIOLET, 21)
    for i, t in enumerate(('struct, mapping, modifikator, događaj', 'Remix: postavljanje i pozivi', 'kompajler ne zna poslovna pravila')):
        s += text(265, 100 + i * 42, t, 20, INK, 700 if i == 2 else 400)
    s += panel(530, 10, 490, 250, 'Otvoreno za danas', '', RED, 21)
    for i, t in enumerate(('prijenos na adresu 0', 'tko smije što (suautorstvo)', 'C kopira sažetak s većom naknadom')):
        s += text(775, 100 + i * 42, t, 20, INK)
    return 275, s, ''


@fig
def immutable():
    items = ['Nepromjenjiv|kod na adresi se ne mijenja; ispravak je novi ugovor',
             'Javan|izvorni i bajtni kod svatko čita i isprobava',
             'Drži vrijednost|pogreška se pretvara u gubitak, ne u prijavu greške',
             'Napadač poziva|svaku funkciju, bilo kojim redom i argumentima']
    return 12 + len(items) * 100 + 4, rows(items, title_x=200, sub_x=650), ''


@fig
def attacker_model():
    s = card(380, 110, 280, 110, 'Registar', ['javne funkcije'], '', 22, 19, 46)
    for i, (n, sub_) in enumerate((('A', 'pošten korisnik'), ('C', 'bilo koji račun'), ('Napadac', 'ugovor kao pozivatelj'))):
        y = 20 + i * 110
        s += card(20, y, 260, 84, n, [sub_], 'acct' if i < 2 else 'bad', 21, 18, 42)
        s += arrow(286, y + 42, 372, 165, color=MUTED)
    s += panel(720, 20, 300, 300, 'Predlagatelj', '', AMBER, 21)
    s += text(870, 110, 'vidi transakcije', 19, INK) + text(870, 145, 'na čekanju', 19, INK)
    s += text(870, 200, 'bira redoslijed', 19, INK, 700) + text(870, 235, 'u bloku (06)', 19, INK)
    s += arrow(714, 165, 668, 165, color=AMBER)
    return 345, s, ''


@fig
def project_tree():
    rows_ = [('contracts/', 'Registar.sol, RegistarSObvezom.sol, fond/', BLUE), ('test/', 'Registar.ts, Fond.ts, Preduhitrivanje.ts', GREEN),
             ('ignition/modules/', 'Registar.ts: opis postavljanja', AMBER), ('hardhat.config.ts', 'inačica prevoditelja 0.8.39, dodaci', VIOLET),
             ('package.json', 'hardhat 3.25, ethers 6, mocha, chai', MUTED)]
    s = ''
    for i, (a, b, c) in enumerate(rows_):
        y = 20 + i * 58
        s += mono(30, y + 30, a, 21, c, 700, 'start') + label(330, y + 30, b, 20, INK, 400)
    s += label(20, 330, 'testovi se izvršavaju na lokalnom lancu u procesu; nijedan račun ne drži stvarna sredstva', 19, MUTED, 600)
    return 345, s, ''


@fig
def access_matrix():
    cols = ['bilo tko', 'vlasnik rada', 'administrator']
    data = [('registriraj', ('da', 'da', 'da')), ('prenesi', ('ne', 'da', 'ne')), ('oznaciSporan', ('ne', 'ne', 'da')), ('vlasnikRada (čitanje)', ('da', 'da', 'da'))]
    s = ''
    for j, c in enumerate(cols):
        s += text(470 + j * 200, 34, c, 20, INK, 700)
    for i, (f, vals) in enumerate(data):
        y = 60 + i * 62
        s += f'<rect x="20" y="{y}" width="1000" height="52" rx="10" fill="{"#f5f9fb" if i % 2 == 0 else "#ffffff"}"/>'
        s += mono(40, y + 33, f, 20, INK, 700, 'start')
        for j, v in enumerate(vals):
            s += tag(470 + j * 200, y + 26, v, GREEN if v == 'da' else RED, 19, 70)
    s += label(20, 330, 'provjeru provodi ugovor (modifikator), a ne sučelje aplikacije', 19, MUTED, 600)
    return 345, s, ''


@fig
def control_handover():
    s = card(20, 60, 300, 120, 'Fond', ['povuci(): šalje ETH'], '', 22, 19, 46)
    s += card(720, 60, 300, 120, 'Primatelj', ['ugovor s receive()'], 'bad', 22, 19, 46)
    s += arrow(328, 100, 712, 100, color=BLUE) + label(420, 88, 'call{value: iznos}', 19, BLUE, 700)
    s += arrow(712, 150, 328, 150, color=RED) + label(380, 178, 'ponovni poziv prije kraja povuci()', 19, RED, 700)
    s += label(20, 235, 'svaki vanjski poziv i svaka uplata ETH ugovoru predaju mu kontrolu izvršavanja', 19, INK, 700)
    return 255, s, ''


@fig
def reentrancy_seq():
    lanes = [('Napadac', 120), ('FondRanjiv', 520), ('saldo[Napadac]', 880)]
    s = ''
    for n, x in lanes:
        s += pill(x, 30, 220, n, 'bad' if n == 'Napadac' else 'plain', 19, 46)
        s += f'<path d="M{x},56 V420" stroke="#c9d1d8" stroke-width="2" stroke-dasharray="6 5"/>'
    steps = [(120, 520, 'povuci()', INK), (520, 520, 'require(saldo > 0): 1 ETH', GREEN), (520, 120, 'šalje 1 ETH', BLUE),
             (120, 520, 'receive(): povuci() ponovno', RED), (520, 520, 'saldo je još 1 ETH: prolazi', RED), (520, 120, 'šalje još 1 ETH …', BLUE)]
    for i, (a, b, t, c) in enumerate(steps):
        y = 90 + i * 52
        if a == b:
            s += f'<rect x="{a - 8}" y="{y - 16}" width="16" height="30" fill="{c}" opacity=".35"/>' + label(a + 18, y + 6, t, 18, c, 700)
        else:
            s += arrow(a + (8 if b > a else -8), y, b - (8 if b > a else -8), y, color=c) + label(min(a, b) + 30, y - 8, t, 18, c, 700)
    s += label(880, 120, '1 ETH', 20, INK, 700, 'middle') + label(880, 330, '1 ETH', 20, RED, 700, 'middle')
    s += label(20, 412, 'saldo = 0 izvršava se tek kad se svi ugniježđeni pozivi vrate', 19, RED, 700)
    return 430, s, ''


@fig
def cei():
    steps = [('1', 'provjere', 'require: tko, koliko, smije li', 'note'), ('2', 'učinci', 'promijeni vlastito stanje', 'good'), ('3', 'interakcije', 'tek onda vanjski poziv ili uplata', 'plain')]
    s = ''
    for i, (n, t, sub_, tone) in enumerate(steps):
        x = 180 + i * 340
        s += pill(x, 50, 300, f'{n}  {t}', tone, 21, 58) + text(x, 110, sub_, 18, MUTED, 600)
        if i < 2:
            s += arrow(x + 152, 50, x + 188, 50, color=MUTED)
    s += label(20, 170, 'ponovni ulazak tada nalazi već ažurirano stanje: saldo = 0, require ne prolazi', 19, INK, 700)
    return 190, s, ''


@fig
def rounding():
    s = panel(20, 10, 490, 260, 'Dijeli pa množi', '', RED, 21)
    s += mono(265, 105, '5000 / 10000 * 3000', 22, INK, 700) + text(265, 150, '= 0 * 3000', 20, INK) + text(265, 200, '= 0 wei', 24, RED, 700)
    s += panel(530, 10, 490, 260, 'Množi pa dijeli', '', GREEN, 21)
    s += mono(775, 105, '5000 * 3000 / 10000', 22, INK, 700) + text(775, 150, '= 15 000 000 / 10000', 20, INK) + text(775, 200, '= 1500 wei', 24, GREEN, 700)
    s += label(20, 305, 'cjelobrojno dijeljenje odbacuje ostatak; udio 30 % zapisan je kao 3000 baznih bodova', 19, MUTED, 600)
    return 320, s, ''


@fig
def oracle():
    s = node(20, 40, 280, 110, 'Svijet', 'cijena, vrijeme, autor')
    s += card(380, 40, 280, 110, 'Oracle', ['tko upisuje činjenicu'], 'note', 22, 19, 46)
    s += card(740, 40, 280, 110, 'Ugovor', ['vjeruje upisanom'], '', 22, 19, 46)
    s += arrow(306, 95, 372, 95, color=MUTED) + arrow(666, 95, 732, 95, color=MUTED)
    s += pill(520, 215, 1000, 'ugovor ne vidi svijet: povjerenje se seli na onoga tko upisuje podatke', 'note', 20, 52)
    s += label(20, 285, 'jedan oracle je jedna točka kvara; više neovisnih izvora smanjuje, ali ne uklanja povjerenje', 19, MUTED, 600)
    return 300, s, ''


@fig
def frontrun():
    s = panel(20, 10, 440, 270, 'Na čekanju', '', AMBER, 21)
    s += pill(240, 110, 380, 'tx1 · A · registriraj(H) · 1 gwei', 'plain', 18, 50) + pill(240, 190, 380, 'tx2 · C · registriraj(H) · 3 gwei', 'bad', 18, 50)
    s += arrow(468, 150, 530, 150, color=MUTED)
    s += panel(540, 10, 480, 270, 'Blok', '', BLUE, 21)
    s += pill(780, 110, 420, '1. tx2 · C: status 1, vlasnik C', 'bad', 18, 50) + pill(780, 190, 420, '2. tx1 · A: VecRegistriran, status 0', 'plain', 18, 50)
    s += label(20, 315, 'C je H vidio u transakciji A; veća naknada za prioritet daje raniji položaj u bloku', 19, MUTED, 600)
    return 330, s, ''


@fig
def commit_reveal():
    s = pill(150, 50, 260, '1  obvezi(O)', 'note', 20, 56) + text(150, 110, 'O = keccak256(A, H, tajna)', 17, MUTED, 600)
    s += arrow(284, 50, 370, 50, color=MUTED) + label(327, 14, 'barem 1 blok', 16, MUTED, 700, 'middle')
    s += pill(520, 50, 280, '2  otkrij(H, tajna)', 'good', 20, 56) + text(520, 110, 'ugovor ponovno računa O s msg.sender', 17, MUTED, 600)
    s += panel(720, 10, 300, 230, 'Što C može', '', RED, 20)
    s += text(870, 95, 'ponovno poslati O: odbijeno', 17, INK) + text(870, 130, 'kopirati tajnu: nema', 17, INK) + text(870, 155, 'vlastite obveze', 17, INK)
    s += text(870, 195, 'obvezati se sada: kasni', 17, INK)
    s += label(20, 200, 'H se otkriva tek kad je obveza već u ranijem bloku', 19, INK, 700)
    return 255, s, ''


@fig
def proxy():
    s = card(20, 60, 280, 140, 'Korisnik', ['uvijek ista adresa'], 'acct', 22, 19, 46)
    s += card(380, 40, 280, 180, 'Posrednik (proxy)', ['pohrana', 'adresa logike', 'administrator'], '', 22, 19, 46)
    s += card(740, 20, 280, 100, 'Logika, inačica 1', ['kod'], '', 21, 18, 44)
    s += card(740, 150, 280, 100, 'Logika, inačica 2', ['novi kod'], 'good', 21, 18, 44)
    s += arrow(306, 130, 372, 130, color=MUTED)
    s += arrow(666, 110, 732, 75, color='#9fb3c2', dash=True) + arrow(666, 150, 732, 195, color=GREEN) + label(672, 220, 'delegatecall', 16, GREEN, 700)
    s += label(20, 290, 'nadogradnja mijenja kod, ali uvodi nekoga kome se mora vjerovati: administratora', 19, RED, 700)
    return 305, s, ''


@fig
def assurance():
    items = ['Testovi|pokazuju da ugovor radi u zadanim slučajevima',
             'Pokrivenost|otkriva retke koje nijedan test nije izvršio',
             'Statička analiza|Slither, Mythril, Aderyn: poznati obrasci pogrešaka',
             'Revizija i nagrade|neovisni pregled; nagrade za prijavu ranjivosti']
    return 12 + len(items) * 100 + 4, rows(items, title_x=200, sub_x=660), ''


@fig
def counter():
    items = ['„Prošli su svi testovi”|testovi ne dokazuju odsutnost pogrešaka',
             '„Ugovor je nepromjenjiv”|posrednik može promijeniti logiku',
             '„Lanac zna cijenu”|zna samo ono što je netko upisao']
    return 12 + len(items) * 100 + 4, rows(items, title_x=235, sub_x=700), ''


@fig
def recap():
    items = ['Napadač|poziva sve, bilo kojim redom; predlagatelj bira redoslijed',
             'Obrasci|provjere, učinci, interakcije; kontrola pristupa u ugovoru',
             'Granice|oracle, preduhitrivanje, zaokruživanje, nadogradnja',
             'Provjera|testovi, pokrivenost, analiza, revizija prije postavljanja']
    return 12 + len(items) * 100 + 4, rows(items, title_x=180, sub_x=640), ''


@fig
def next_question():
    s = pill(520, 50, 1000, 'Kako korisnik iz preglednika potpisuje transakciju prema registru?', 'plain', 24, 72)
    s += text(520, 142, 'novčanik, RPC čvor, ABI i događaji u stvarnom sučelju', 23, INK)
    s += text(520, 190, 'predavanje 09: Razvoj Web3 aplikacija', 23, BLUE, 700)
    return 215, s, ''


if __name__ == '__main__':
    for name, fn in FIG.items():
        height, body, caption = fn()
        export(name, height, body, caption)
    print('Exported', len(FIG), 'SVG/PDF pairs')
