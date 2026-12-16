"""Original editable BA 09 illustrations, exported to SVG and vector PDF.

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
def recap_08():
    s = panel(20, 10, 490, 250, 'Predavanje 08: provjeren registar', '', VIOLET, 21)
    for i, t in enumerate(('testovi, pokrivenost, kontrola pristupa', 'provjere, učinci, interakcije', 'postavljanje skriptom (Ignition)')):
        s += text(265, 100 + i * 42, t, 20, INK)
    s += panel(530, 10, 490, 250, 'Otvoreno za danas', '', RED, 21)
    for i, t in enumerate(('korisnici ne pišu testove', 'tko čuva ključ i potpisuje?', 'kako sučelje zna što se dogodilo?')):
        s += text(775, 100 + i * 42, t, 20, INK, 700 if i == 1 else 400)
    return 275, s, ''


@fig
def architecture():
    s = node(20, 40, 230, 120, 'Sučelje', 'HTML + JS u pregledniku')
    s += card(300, 40, 220, 120, 'Novčanik', ['čuva ključ, potpisuje'], 'acct', 22, 18, 44)
    s += node(570, 40, 200, 120, 'RPC čvor', 'JSON-RPC')
    s += card(820, 40, 200, 120, 'Lanac', ['Registar na adresi'], '', 22, 18, 44)
    s += arrow(256, 100, 292, 100, color=MUTED) + arrow(526, 100, 562, 100, color=MUTED) + arrow(776, 100, 812, 100, color=MUTED)
    s += label(20, 205, 'čitanje: sučelje → RPC čvor (eth_call), bez potpisa i bez gasa', 19, BLUE, 700)
    s += label(20, 240, 'pisanje: sučelje → novčanik (potpis korisnika) → RPC čvor → blok', 19, AMBER, 700)
    s += label(20, 280, 'nema poslužitelja aplikacije koji drži ključeve korisnika', 19, MUTED, 600)
    return 295, s, ''


@fig
def wallet():
    items = ['Čuva ključ|privatni ključ ne napušta novčanik',
             'Prikazuje račun|adresa izvedena iz javnog ključa (03)',
             'Potpisuje|transakcije i poruke, uz pristanak korisnika',
             'Ne drži sredstva|saldo je stanje računa na lancu (05)']
    return 12 + len(items) * 100 + 4, rows(items, title_x=200, sub_x=660), ''


@fig
def signed_tx():
    f = [('type', '2 (EIP-1559)'), ('chainId', '31337'), ('nonce', '0'), ('to', '0x5FbD…0aa3 (Registar)'),
         ('value', '0'), ('gasLimit', '143 293'), ('maxFeePerGas', '2 344 284 812 wei'), ('maxPriorityFeePerGas', '1 gwei'),
         ('data', '0xafe7ea8b… (registriraj)')]
    s = panel(20, 10, 620, 430, 'Potpisana transakcija (492 hex znaka)', '', AMBER, 21)
    for i, (k, v) in enumerate(f):
        s += kv(40, 92 + i * 36, 580, k, v, 19, mono_v=True)
    s += panel(670, 10, 350, 430, 'Nije polje', '', BLUE, 21)
    s += text(845, 110, 'from', 22, INK, 700) + text(845, 145, 'izračuna se iz potpisa', 18, MUTED, 600)
    s += text(845, 200, '0x7099…79C8 (B)', 18, INK)
    s += text(845, 270, 'hash', 22, INK, 700) + text(845, 305, 'sažetak potpisane', 18, MUTED, 600) + text(845, 330, 'transakcije', 18, MUTED, 600)
    s += text(845, 370, '0x5bb0…45d1', 18, INK)
    return 455, s, ''


@fig
def abi_encoding():
    words = [('selektor', '0xafe7ea8b', 'keccak256("registriraj(bytes32,string)")[0..4]', AMBER),
             ('sazetak', 'de4d37a1…5147bf40', 'bytes32: 32 bajta', BLUE),
             ('pomak', '…0040', 'string je dinamičan: podaci počinju na bajtu 64', VIOLET),
             ('duljina', '…000f', '15 bajtova UTF-8 (ž = 2 bajta)', VIOLET),
             ('podaci', '506c616b…7a6c6fc5be6265 00…', '„Plakat izložbe”, dopunjeno nulama', VIOLET)]
    s = ''
    for i, (k, v, d, c) in enumerate(words):
        y = 20 + i * 66
        s += f'<rect x="20" y="{y}" width="1000" height="56" rx="10" fill="#f6f8fa" stroke="{c}" stroke-width="1.6"/>'
        s += label(36, y + 35, k, 19, c, 700) + mono(180, y + 35, v, 18, INK, 600, 'start') + label(600, y + 35, d, 17, MUTED, 600)
    s += label(20, 372, 'registriraj(H(plakat.png), "Plakat izložbe") → 4 + 4 × 32 bajta podataka poziva', 19, INK, 700)
    return 392, s, ''


@fig
def ethers_roles():
    s = card(20, 30, 310, 170, 'Provider', ['veza s RPC čvorom', 'čita: stanje, blokove,', 'zapise, izvješća'], '', 22, 18, 44)
    s += card(365, 30, 310, 170, 'Signer', ['račun iz novčanika', 'potpisuje i šalje', 'transakcije'], 'acct', 22, 18, 44)
    s += card(710, 30, 310, 170, 'Contract', ['adresa + ABI', 'funkcije kao metode', 'JavaScripta'], 'note', 22, 18, 44)
    s += label(20, 250, 'new Contract(ADRESA, ABI, provider) samo čita; s potpisnikom (signer) može i slati transakcije', 19, MUTED, 600)
    return 265, s, ''


@fig
def rpc_sequence():
    steps = [('eth_estimateGas', 'čvor izvrši poziv na probu: 0x27355 gasa', BLUE),
             ('potpis u novčaniku', 'korisnik vidi adresu, gas i podatke; potvrđuje', AMBER),
             ('eth_sendRawTransaction', 'čvor vrati hash; transakcija čeka na uključenje', AMBER),
             ('eth_getTransactionReceipt', 'ponavlja se dok transakcija nije u bloku', BLUE),
             ('izvješće', 'blok 2, status 1, jedan zapis Registriran', GREEN)]
    s = ''
    for i, (m, d, c) in enumerate(steps):
        y = 20 + i * 70
        s += pill(190, y + 28, 340, f'{i + 1}  {m}', 'note' if c == AMBER else ('good' if c == GREEN else 'plain'), 18, 50)
        s += label(390, y + 35, d, 19, INK, 400)
    return 375, s, ''


@fig
def lifecycle():
    st = [('priprema', 'procjena gasa', 'plain'), ('čeka potpis', 'novčanik', 'note'), ('poslano', 'hash poznat', 'note'),
          ('u bloku', 'status 1', 'good'), ('konačno', 'finalnost (06)', 'good')]
    s = ''
    for i, (t, sub_, tone) in enumerate(st):
        x = 110 + i * 205
        s += pill(x, 50, 180, t, tone, 20, 54) + text(x, 105, sub_, 17, MUTED, 600)
        if i < 4:
            s += arrow(x + 92, 50, x + 112, 50, color=MUTED)
    bad = [(110, 'revert u procjeni', 'ništa nije poslano'), (315, 'odbijen potpis', 'kod 4001'), (725, 'status 0', 'npr. preduhitren (08)')]
    for x, t, sub_ in bad:
        s += arrow(x if x != 725 else 520, 82 if x != 725 else 82, x, 160, color=RED) if False else ''
        s += f'<path d="M{x if x != 725 else 520},{118} V{150}" stroke="{RED}" stroke-width="2" stroke-dasharray="5 4"/>'
        s += pill(x if x != 725 else 520, 175, 190, t, 'bad', 18, 48) + text(x if x != 725 else 520, 222, sub_, 16, MUTED, 600)
    s += label(20, 270, 'sučelje prikazuje svako stanje; hash nije uspjeh, a status 1 još nije finalnost', 19, INK, 700)
    return 285, s, ''


@fig
def topics():
    s = panel(20, 10, 1000, 320, 'Zapis (log) događaja Registriran u izvješću', '', GREEN, 21)
    rows_ = [('address', '0x5FbD…0aa3', 'koji je ugovor objavio događaj'),
             ('topics[0]', '0x331afa82…589bff', 'keccak256("Registriran(uint256,address,bytes32)")'),
             ('topics[1]', '…0001', 'indexed id'),
             ('topics[2]', '…f39f…2266', 'indexed vlasnik'),
             ('data', '0x61c5400c…', 'sazetak (nije indexed)')]
    for i, (k, v, d) in enumerate(rows_):
        y = 96 + i * 44
        s += label(44, y + 6, k, 19, GREEN, 700) + mono(200, y + 6, v, 18, INK, 600, 'start') + label(500, y + 6, d, 18, MUTED, 600)
    s += label(20, 362, 'čvor filtrira po temama: „svi Registriran za vlasnika A” bez čitanja svih transakcija', 19, INK, 700)
    return 378, s, ''


@fig
def rpc_trust():
    s = node(20, 40, 260, 120, 'Sučelje', 'prikazuje što čvor vrati')
    s += card(380, 40, 280, 120, 'RPC čvor', ['pružatelj usluge'], 'note', 22, 18, 44)
    s += card(760, 40, 260, 120, 'Lanac', ['stvarno stanje'], '', 22, 18, 44)
    s += arrow(286, 100, 372, 100, color=MUTED) + arrow(666, 100, 752, 100, color=MUTED)
    items = [('može vratiti zastarjelo ili netočno stanje', RED), ('može odbiti ili odgoditi transakciju', RED), ('vidi IP adresu i račune korisnika', RED)]
    for i, (t, c) in enumerate(items):
        s += label(380, 210 + i * 34, '• ' + t, 19, c, 600)
    s += label(20, 330, 'potpis štiti od lažne transakcije, ali ne od lažnog odgovora na čitanje', 19, INK, 700)
    return 345, s, ''


@fig
def counter():
    items = ['„Novčanik drži moj ETH”|novčanik drži ključ; saldo je na lancu',
             '„Imam hash, rad je zapisan”|hash znači poslano, ne uključeno',
             '„Čitanje je provjereno”|čitanju vjerujemo onoliko koliko RPC čvoru']
    return 12 + len(items) * 100 + 4, rows(items, title_x=255, sub_x=720), ''


@fig
def recap():
    items = ['Arhitektura|sučelje, novčanik, RPC čvor, ugovor; bez poslužitelja s ključevima',
             'Čitanje|eth_call: ABI kodira poziv, čvor izvršava, bez potpisa',
             'Pisanje|potpis u novčaniku, eth_sendRawTransaction, izvješće',
             'Prikaz|stanja transakcije, greške, događaji, povjerenje u čvor']
    return 12 + len(items) * 100 + 4, rows(items, title_x=175, sub_x=640), ''


@fig
def next_question():
    s = pill(520, 50, 1000, 'Gdje čuvamo sliku plakata i opis rada?', 'plain', 24, 72)
    s += text(520, 142, 'u registru je samo sažetak; datoteke su prevelike i preskupe za lanac', 23, INK)
    s += text(520, 190, 'predavanje 10: Decentralizirana pohrana i IPFS', 23, BLUE, 700)
    return 215, s, ''


if __name__ == '__main__':
    for name, fn in FIG.items():
        height, body, caption = fn()
        export(name, height, body, caption)
    print('Exported', len(FIG), 'SVG/PDF pairs')
