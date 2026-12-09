"""Original editable BA 02 illustrations, exported to SVG and vector PDF.

Visual grammar carried over from BA 01 (lecturer, 2026-10-27): cards are nodes
only (organizations, replicas, identities); pills are steps, options or
messages; coloured rows list concepts. Red marks a member that deviates from
the protocol, grey a stopped member. State versions become chips (version_chips).
"""
from pathlib import Path
import sys, subprocess
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from diagram_style import box, text, arrow, markers, BLUE, RED, INK
from version_chips import chips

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


def pill(cx, cy, w, label, tone='plain', size=20, h=50):
    fill, stroke, ink = {'plain': ('#f3f8fb', '#c6dbe8', INK), 'bad': ('#fbeaec', '#e3a5ad', RED),
                         'good': ('#e9f5ee', '#9fcdb1', GREEN), 'note': ('#fff6ea', '#ebcf9f', '#8a5a1c'),
                         'down': ('#f1f3f5', '#c9d1d8', MUTED)}[tone]
    return (f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{h / 2}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            + text(cx, cy + size * .36, label, size, ink, 600))


def rows(items, y0=15, h=78, gap=12, title_x=235, sub_x=700, sub_size=21):
    s = ''
    for i, item in enumerate(items):
        title, sub = item.split('|', 1)
        y, c = y0 + i * (h + gap), ROW_COLOURS[i % 4]
        s += f'<rect x="25" y="{y}" width="990" height="{h}" rx="12" fill="#f3f8fb"/><rect x="25" y="{y}" width="7" height="{h}" fill="{c}"/>'
        s += text(title_x, y + h / 2 + 8, title, 23, c, 600) + text(sub_x, y + h / 2 + 8, sub, sub_size)
    return s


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
    if caption:
        # Quiet italic note under the figure (lecturer, 2026-11-04).
        body += text(520, height - 22, caption, 19, '#5d7282').replace('<text ', '<text font-style="italic" ', 1)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="{height}" viewBox="0 0 1040 {height}">'
           + markers() + f'<rect width="1040" height="{height}" fill="white"/>' + body + '</svg>')
    path = P / f'{name}.hr.svg'
    path.write_text(chips(svg))
    subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', str(path.with_suffix('.pdf')), str(path)], check=True)


FIG = {}


def fig(fn):
    FIG[fn.__name__.replace('_', '-')] = fn
    return fn


@fig
def recap_two_of_three():
    return 345, venn('B', 'A', 'C', 'tx1: B sam broji B + A', 'tx2: C sam broji C + A', 'bad', 'A glasa za oba prijedloga'), \
        'Bez koordinatora: svaki član broji glasove koje je sam primio · 140 iz 100'


@fig
def two_questions():
    return 230, rows(['Neki sudionici lažu|Koliko poštenih treba? (bizantski članovi)',
                      'Identiteti se mogu stvarati|Što tada broji glasanje? (Sybil napad)']), \
        'Dva dijela predavanja, isti budžet F:100'


@fig
def local_views():
    # No coordinator: every member runs the same algorithm on what it has received (lecturer, 2026-11-11).
    left = lambda x, y, v, size=17, col=INK, w=400: text(x, y, v, size, col, w).replace('text-anchor="middle"', 'text-anchor="start"', 1)
    cards = [('A', ['prijedlozi: tx1, tx2', 'glasovi: A tx1 · B tx1 · C tx2'], '2 glasa za tx1, 1 za tx2', BLUE),
             ('B', ['prijedlozi: tx1, tx2', 'glasovi: B tx1 · A tx1', 'glas od C još putuje'], '2 glasa za tx1', BLUE),
             ('C', ['prijedlozi: tx2', 'tx1 još putuje', 'glasovi: C tx2'], '1 glas za tx2', AMBER)]
    s = ''
    for k, (name, lines, tally, col) in enumerate(cards):
        x = 20 + k * 345
        s += f'<rect x="{x}" y="15" width="310" height="200" rx="12" fill="#f8fbfd" stroke="#c6dbe8" stroke-width="1.5"/>'
        s += f'<rect x="{x}" y="15" width="7" height="200" fill="{col}"/>'
        s += left(x + 24, 48, 'Član ' + name, 22, INK, 700) + left(x + 120, 48, 'memorija', 15, MUTED)
        for i, ln in enumerate(lines):
            s += left(x + 24, 88 + i * 32, ln, 18, MUTED if 'putuje' in ln else INK)
        s += f'<rect x="{x + 18}" y="170" width="274" height="34" rx="17" fill="#fff" stroke="{col}" stroke-width="1.5"/>'
        s += text(x + 155, 193, tally, 17, col, 700)
    s += text(520, 252, 'Pravilo odlučivanja svaki član primjenjuje sam, nad svojom memorijom.', 19, INK, 600)
    return 310, s, 'Isti algoritam, različite lokalne slike'


@fig
def consensus_task():
    s = node(30, 20, 300, 120, 'B', 'predlaže tx1 · v7') + node(370, 20, 300, 120, 'C', 'predlaže tx2 · v7') + node(710, 20, 300, 120, 'A', 'ne predlaže ništa')
    for x in (180, 520, 860):
        s += arrow(x, 150, x, 200)
    s += pill(520, 240, 760, 'Svi ispravni članovi odluče isto: npr. tx1 · v8', 'good', 21, 56)
    return 330, s, 'Konsenzus: od različitih prijedloga do jedne zajedničke odluke'


@fig
def agreement_broken():
    s = node(60, 20, 400, 130, 'B', 'odlučio: tx1 konačan · F:20') + node(580, 20, 400, 130, 'C', 'odlučio: tx2 konačan · F:40')
    s += text(520, 95, '≠', 46, RED, 700)
    return 230, s, 'Dva ispravna člana, dvije različite odluke: dogovor je prekršen'


@fig
def validity_trivial():
    s = ''.join(node(30 + i * 340, 20, 300, 120, k, 'odlučio: ništa') for i, k in enumerate('ABC'))
    s += pill(270, 205, 440, 'dogovor ✓ (svi isto)', 'good') + pill(770, 205, 440, 'valjanost ✗ (nije prijedlog)', 'bad')
    return 300, s, 'Protokol „uvijek odbij sve” ispunjava dogovor, ali je beskoristan'


@fig
def termination_wait():
    s = node(30, 20, 300, 120, 'A', 'čeka glas C…') + node(370, 20, 300, 120, 'B', 'čeka glas C…') + node(710, 20, 300, 120, 'C', 'stao je', 'down')
    s += pill(520, 205, 620, 'nitko nikad ne odluči', 'bad')
    return 300, s, 'Protokol „čekaj sve” nikad ne krši dogovor, ali može zauvijek čekati'


@fig
def properties():
    # Left-aligned columns and a category pill per row (lecturer, 2026-11-11): centred columns looked ragged.
    left = lambda x, y, v, size, col, w=400: text(x, y, v, size, col, w).replace('text-anchor="middle"', 'text-anchor="start"', 1)
    tones = {'sigurnost': ('#eef6fa', '#9cc4da', '#105d80'), 'napredovanje': ('#fff6ea', '#ebcf9f', '#8a5a1c')}
    s, h, gap = '', 78, 12
    for i, (title, sub, cat) in enumerate([('Dogovor', 'Nijedna dva ispravna člana ne odluče različito.', 'sigurnost'),
                                            ('Valjanost', 'Odluka poštuje prijedloge, nije izmišljena.', 'sigurnost'),
                                            ('Okončanje', 'Svaki ispravan član na kraju odluči.', 'napredovanje')]):
        y, c = 15 + i * (h + gap), ROW_COLOURS[i % 4]
        fill, stroke, ink = tones[cat]
        s += f'<rect x="25" y="{y}" width="990" height="{h}" rx="12" fill="#f3f8fb"/><rect x="25" y="{y}" width="7" height="{h}" fill="{c}"/>'
        s += left(62, y + h / 2 + 8, title, 23, c, 600) + left(240, y + h / 2 + 7, sub, 21, INK)
        s += f'<rect x="845" y="{y + h / 2 - 19}" width="140" height="38" rx="19" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
        s += text(915, y + h / 2 + 6, cat, 17, ink, 700)
    return 285, s, ''


@fig
def timing_models():
    """Space-time diagram per model: sender lane on top, receiver below, time to the right."""
    def lane_lines(y):
        return (line(270, y, 1000, y, '#b5c7d2', False) + line(270, y + 50, 1000, y + 50, '#b5c7d2', False)
                + text(258, y + 6, 'B', 17, MUTED, 700).replace('middle', 'end') + text(258, y + 56, 'C', 17, MUTED, 700).replace('middle', 'end'))

    def window(x1, x2, y, label):
        # The deadline: C must receive within Δ of the send time.
        return (f'<rect x="{x1}" y="{y + 44}" width="{x2 - x1}" height="12" fill="#cfe4f0"/>'
                + f'<path d="M{x1},{y + 64} L{x1},{y + 70} L{x2},{y + 70} L{x2},{y + 64}" fill="none" stroke="{BLUE}" stroke-width="1.8"/>'
                + text((x1 + x2) / 2, y + 88, label, 15, BLUE, 600))

    def msg(x1, x2, y, colour=BLUE):
        return f'<circle cx="{x1}" cy="{y}" r="5" fill="{colour}"/>' + arrow(x1, y, x2, y + 46, color=colour)

    s, rows = '', [('Sinkrono', 'rok Δ je poznat', BLUE), ('Asinkrono', 'roka nema', RED), ('Djelomično', 'rok Δ tek nakon GST', AMBER)]
    for i, (title, sub, c) in enumerate(rows):
        y0 = 15 + i * 125
        s += f'<rect x="25" y="{y0}" width="990" height="112" rx="12" fill="#f3f8fb"/><rect x="25" y="{y0}" width="7" height="112" fill="{c}"/>'
        s += text(135, y0 + 44, title, 21, c, 600) + (text(135, y0 + 68, 'sinkrono', 21, c, 600) if i == 2 else '') + text(135, y0 + (94 if i == 2 else 70), sub, 15, MUTED)
        y = y0 + 22
        s += lane_lines(y)
        if i == 0:
            s += window(330, 530, y, 'rok Δ') + msg(330, 470, y)
        elif i == 1:
            s += msg(330, 960, y, RED) + text(645, y - 6, 'stiže kad stigne, bez gornje granice', 15, RED)
        else:
            s += f'<path d="M640,{y - 12} L640,{y + 62}" stroke="{AMBER}" stroke-width="2.4" stroke-dasharray="5 4"/>'
            s += text(640, y - 15, 'GST: od tada se mreža smirila', 15, AMBER, 700)
            s += msg(300, 610, y, RED) + text(455, y + 82, 'prije GST: kasni proizvoljno', 15, RED)
            s += window(680, 880, y, 'nakon GST: rok Δ') + msg(680, 820, y)
    return 430, s, 'Gornja traka šalje, donja prima; vrijeme teče slijeva nadesno'


@fig
def growing_timeouts():
    """Unknown Δ: each failed round doubles the timeout until it exceeds the real delay."""
    s, unit, x0 = '', 150, 230
    real = x0 + 3 * unit
    for i, (t, ok) in enumerate([(1, False), (2, False), (4, True)]):
        y = 30 + i * 70
        w = t * unit
        fill, stroke, ink = ('#e9f5ee', '#9fcdb1', GREEN) if ok else ('#fbeaec', '#e3a5ad', RED)
        s += text(130, y + 30, f'{i + 1}. krug', 20, INK, 600)
        s += f'<rect x="{x0}" y="{y + 8}" width="{w}" height="34" rx="17" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
        s += text(x0 + w / 2, y + 32, f'istek roka {t} s ' + ('✓' if ok else '✗'), 18, ink, 600)
    s += f'<path d="M{real},18 L{real},250" stroke="{AMBER}" stroke-width="2.4" stroke-dasharray="6 5"/>'
    s += text(real, 275, 'stvarno kašnjenje: 3 s (protokol ga ne zna)', 17, AMBER, 700)
    return 330, s, 'Neuspjeli krug udvostruči istek roka dok ne premaši stvarno kašnjenje'


@fig
def flp_dilemma():
    s = node(30, 95, 290, 130, 'B', 'nema glasa od C')
    s += line(330, 160, 420, 160, BLUE, False) + line(420, 75, 420, 250, BLUE, False)
    s += arrow(420, 75, 470, 75) + arrow(420, 250, 470, 250)
    s += pill(740, 75, 520, 'čeka dalje → možda zauvijek (C je stao)', 'bad', 19, 56)
    s += pill(740, 250, 520, 'odluči bez C → C je možda odlučio drukčije', 'bad', 19, 56)
    return 345, s, 'B ne može razlikovati spor i zaustavljen čvor (lekcija 01)'


@fig
def quorum_majority():
    # Show the outcome, not two formed quorums: honest B votes once, so only one quorum completes (lecturer, 2026-11-03).
    return 345, venn('A', 'B', 'C', 'tx1: A + B → kvorum skupljen', 'tx2: samo C → kvorum nepotpun', 'good',
                     'B je pošten: glasa samo za tx1', (GREEN, RED)), \
        'Dvije većine od tri dijele člana; pošten član omogućuje samo jednu odluku'


def capsule(p1, p2, colour, dashed=False, pad=38):
    """Rounded outline around two member dots, rotated along the line between them."""
    import math
    (x1, y1), (x2, y2) = p1, p2
    mx, my, d = (x1 + x2) / 2, (y1 + y2) / 2, math.hypot(x2 - x1, y2 - y1)
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    dash = ' stroke-dasharray="8 6"' if dashed else ''
    return (f'<rect x="{mx - d / 2 - pad:.1f}" y="{my - pad:.1f}" width="{d + 2 * pad:.1f}" height="{2 * pad}" rx="{pad}" fill="none" '
            f'stroke="{colour}" stroke-width="2.6"{dash} transform="rotate({ang:.1f} {mx:.1f} {my:.1f})"/>')


def link(p1, p2, r=34, off=0, **kw):
    """Arrow between two dots, trimmed to their edges and shifted sideways by off (for two-way pairs)."""
    import math
    (x1, y1), (x2, y2) = p1, p2
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    nx, ny = -uy * off, ux * off
    return arrow(round(x1 + ux * r + nx, 1), round(y1 + uy * r + ny, 1),
                 round(x2 - ux * (r + 8) + nx, 1), round(y2 - uy * (r + 8) + ny, 1), **kw)


@fig
def vote_delivery():
    # Roles and vote delivery named before the quorum (lecturer, 2026-11-26): the deck used both patterns without naming them.
    s = ''
    for x0, title in ((20, 'svatko svima'), (540, 'preko predlagatelja')):
        s += f'<rect x="{x0}" y="15" width="480" height="330" rx="14" fill="#f8fbfd" stroke="#c6dbe8" stroke-width="1.5"/>'
        s += text(x0 + 240, 50, title, 21, INK, 700)
    left = {'A': (260, 100), 'B': (160, 230), 'C': (360, 230)}
    for a, b in (('A', 'B'), ('A', 'C'), ('B', 'C')):
        s += link(left[a], left[b], off=7) + link(left[b], left[a], off=7)
    for l, (x, y) in left.items():
        s += dot(x, y, l)
    s += text(260, 300, 'svaki član svima šalje glas', 18, INK, 600) + text(260, 326, 'i sam broji primljene glasove', 18, INK, 600)
    right = {'B': (780, 100), 'A': (680, 230), 'C': (880, 230)}
    for l in 'AC':
        s += link(right[l], right['B'], off=8) + link(right['B'], right[l], off=8, color=GREEN, dash=True)
    s += text(655, 150, 'glas', 18, BLUE, 700) + text(905, 150, 'glas', 18, BLUE, 700)
    s += text(780, 205, 'odluka', 18, GREEN, 700)
    for l, (x, y) in right.items():
        s += dot(x, y, l)
    s += text(780, 300, 'članovi glas šalju predlagatelju B;', 18, INK, 600) + text(780, 326, 'B broji glasove i javlja odluku svima', 18, INK, 600)
    return 395, s, 'Isto pravilo odlučivanja, dva načina dostave glasova'


@fig
def quorum_sets():
    # Colour rule (lecturer, 2026-11-25): red only for a lying member, grey only for an unavailable one.
    # What a quorum is, nothing more (lecturer, 2026-11-25): n = 3, rule "any 2 of 3" gives three possible quorums.
    # Grey is reserved for unavailable members and red for liars, so members outside a quorum stay plain.
    # Triangle layout (lecturer, 2026-11-26): in a row, the {A, C} outline also enclosed B; in a triangle every pair is adjacent.
    s = ''
    for k, pair in enumerate(['AB', 'AC', 'BC']):
        x0, cx = 20 + k * 345, 20 + k * 345 + 155
        pos = {'A': (cx, 62), 'B': (cx - 58, 150), 'C': (cx + 58, 150)}
        s += f'<rect x="{x0}" y="15" width="310" height="230" rx="14" fill="#f8fbfd" stroke="#c6dbe8" stroke-width="1.5"/>'
        s += capsule(pos[pair[0]], pos[pair[1]], GREEN)
        for l, (x, y) in pos.items():
            s += dot(x, y, l, '', 28)
        s += text(cx, 225, 'kvorum {' + pair[0] + ', ' + pair[1] + '}', 20, GREEN, 700)
    return 310, s, 'n = 3, pravilo „dva od tri”: svaki par članova je kvorum'


@fig
def quorum_intersection():
    # Both panels with n = 3 (lecturer, 2026-11-26): left two quorums that overlap, right two that do not; the
    # outlines show where each quorum lies. Colours follow the simulation: quorum 1 blue, quorum 2 orange, shared green.
    Q1, Q2 = '#1585b4', '#d17a12'
    s = ''
    for x0, title in ((20, 'kvorum 2 od 3: s preklapanjem'), (540, 'kvorum 1 od 3: bez preklapanja')):
        s += f'<rect x="{x0}" y="15" width="480" height="320" rx="14" fill="#f8fbfd" stroke="#c6dbe8" stroke-width="1.5"/>'
        s += text(x0 + 240, 50, title, 20, INK, 700)
    for cx, pairs, shared, lines in (
            (260, (('A', 'B'), ('A', 'C')), 'A', ('{A, B} i {A, C} dijele A; A glasa jednom,', 'pa odluka može biti samo jedna')),
            (780, (('B', 'B'), ('C', 'C')), '', ('{B} i {C} nemaju zajedničkog člana:', 'B odluči tx1, a C tx2'))):
        pos = {'A': (cx, 110), 'B': (cx - 64, 200), 'C': (cx + 64, 200)}
        s += capsule(pos[pairs[0][0]], pos[pairs[0][1]], Q1, pad=40) + capsule(pos[pairs[1][0]], pos[pairs[1][1]], Q2, pad=40)
        for l, (x, y) in pos.items():
            s += dot(x, y, l, '', 28)
            if l == shared:
                s += f'<circle cx="{x}" cy="{y}" r="28" fill="#e8f4ec" fill-opacity=".9" stroke="{GREEN}" stroke-width="3"/>' + text(x, y + 8, l, 22, GREEN, 700)
        s += text(cx - 165, 205, 'kvorum 1', 17, Q1, 700) + text(cx + 165, 205, 'kvorum 2', 17, Q2, 700)
        s += text(cx, 280, lines[0], 18, INK, 600) + text(cx, 306, lines[1], 18, INK, 600)
    return 385, s, 'n = 3: hoće li se kvorumi preklapati, ovisi o veličini kvoruma'


def memory_cards(cards, bottom, bottom_col=INK):
    """Per-member memory: each member counts the votes it received (lecturer, 2026-11-25).
    cards = (name, state, lines, result, tone); state '' normal, 'bad' liar (red), 'down' unavailable (grey)."""
    left = lambda x, y, v, size=17, col=INK, w=400: text(x, y, v, size, col, w).replace('text-anchor="middle"', 'text-anchor="start"', 1)
    look = {'': ('#f8fbfd', '#c6dbe8', BLUE, INK), 'bad': ('#fdf5f6', '#e3a5ad', RED, RED), 'down': ('#f1f3f5', '#c9d1d8', '#b5c0c8', MUTED)}
    s = ''
    for k, (name, state, lines, result, tone) in enumerate(cards):
        x = 20 + k * 345
        fill, stroke, bar, ink = look[state]
        dash = ' stroke-dasharray="7 5"' if state == 'down' else ''
        s += f'<rect x="{x}" y="15" width="310" height="200" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{dash}/>'
        s += f'<rect x="{x}" y="15" width="7" height="200" fill="{bar}"/>'
        s += left(x + 24, 48, 'Član ' + name, 22, ink, 700) + left(x + 120, 48, 'memorija', 15, MUTED)
        for i, ln in enumerate(lines):
            col = MUTED if (state == 'down' or 'premalo' in ln) else (RED if state == 'bad' and i == 0 else INK)
            s += left(x + 24, 88 + i * 30, ln, 17, col)
        s += pill(x + 155, 187, 274, result, tone, 18, 34)
    s += text(520, 252, bottom, 19, bottom_col, 600)
    return s


HONEST = [(m, '', ['glasa: ' + v, 'tx1: glasovi A, B → 2, kvorum', 'tx2: glas C → 1, premalo'], 'odluči tx1', 'good')
          for m, v in (('A', 'tx1'), ('B', 'tx1'), ('C', 'tx2'))]


@fig
def quorum_overlap():
    # Example 1: crashes, n = 3, f = 0.
    return 310, memory_cards(HONEST, 'Za tx2 trebao bi i glas od B, a B je već glasao za tx1.'), \
        'Padovi, f = 0: nitko ne pada; 3 ≥ 2 · 0 + 1'


@fig
def quorum_crash():
    # Example 2: crashes, n = 3, f = 1; C voted tx2 and then crashed (grey).
    cards = HONEST[:2] + [('C', 'down', ['glasao: tx2', 'zatim pao', 'više ne odgovara'], 'ne odlučuje', 'down')]
    return 310, memory_cards(cards, 'Kvorum 2 = n − f skupi se bez C; {A, C} i {B, C} dijele A ili B.'), \
        'Padovi, f = 1: C je pao; 3 ≥ 2 · 1 + 1'


@fig
def quorum_honest():
    # Example 3: liars allowed, n = 3, f = 0: the same run, nobody lies.
    return 310, memory_cards(HONEST, 'Zajednički član B je pošten i glasa samo jednom.'), \
        'Lažljivci, f = 0: nitko ne laže; 3 ≥ 3 · 0 + 1'


@fig
def quorum_liar():
    # Example 4: liars, n = 3, f = 1: A (red) votes for both, so B and C decide differently.
    cards = [('A', 'bad', ['lažljivac', 'B-u šalje: tx1', 'C-u šalje: tx2'], 'glasa za oba', 'bad'),
             ('B', '', ['glasa: tx1', 'tx1: glasovi A, B → 2, kvorum', 'tx2: glas C → 1, premalo'], 'odluči tx1', 'good'),
             ('C', '', ['glasa: tx2', 'tx2: glasovi A, C → 2, kvorum', 'tx1: glas B → 1, premalo'], 'odluči tx2', 'bad')]
    return 310, memory_cards(cards, 'Kvorumi {A, B} i {A, C} dijele samo A, a A laže: 140 iz 100.', RED), \
        'Lažljivci, f = 1: 3 < 3 · 1 + 1 = 4'


def overlap_rows(rows):
    """Worst case for two quorums of size n − f: pushed to opposite ends, each formed while the other f members are silent.
    rows = (n, f, liars, verdict, ok). Shared honest members green, a liar red (lecturer colour rule, 2026-11-25)."""
    Q1, Q2 = '#1585b4', '#d17a12'
    s = ''
    for k, (n, f, liars, verdict, ok) in enumerate(rows):
        y0, q, names = 20 + k * 195, n - f, 'ABCDE'[:n]
        x = lambda i: 330 + i * 100
        s += text(150, y0 + 82, f'n = {n}, f = {f}', 22, INK, 700) + text(150, y0 + 110, f'veličina kvoruma: n − f = {q}', 16, MUTED, 600)
        s += bracket(x(0) - 32, x(q - 1) + 32, y0 + 32, 'kvorum 1: ' + ', '.join(names[q:]) + ' šut' + ('e' if f > 1 else 'i'), Q1, True)
        s += bracket(x(n - q) - 32, x(n - 1) + 32, y0 + 140, 'kvorum 2: ' + ', '.join(names[:n - q]) + ' šut' + ('e' if f > 1 else 'i'), Q2, False)
        for i, l in enumerate(names):
            shared = q - 1 >= i >= n - q
            if l in liars:
                s += dot(x(i), y0 + 86, l, 'bad', 30)
            elif shared:
                s += f'<circle cx="{x(i)}" cy="{y0 + 86}" r="30" fill="#e8f4ec" stroke="{GREEN}" stroke-width="3"/>' + text(x(i), y0 + 94, l, 22, GREEN, 700)
            else:
                s += dot(x(i), y0 + 86, l, '', 30)
        s += text(900, y0 + 82, f'{q} + {q} − {n} = {2 * q - n}', 22, GREEN if ok else RED, 700)
        s += text(900, y0 + 110, verdict + (' ✓' if ok else ' ✗'), 17, GREEN if ok else RED, 600)
    return s


@fig
def crash_threshold():
    # Overlap derivation drawn (lecturer, 2026-11-26). No caption: the slide text states the formula.
    return 420, overlap_rows([(4, 2, '', 'nema zajedničkog', False), (5, 2, '', 'zajednički: C', True)]), ''


@fig
def generals():
    s = node(370, 15, 300, 110, 'Zapovjednik', 'šalje zapovijed')
    s += node(60, 230, 300, 110, 'Poručnik 1', 'izvršava zapovijed') + node(680, 230, 300, 110, 'Poručnik 2', 'izvršava zapovijed')
    s += side_arrow(430, 130, 250, 222, '„napad”', BLUE, 'l') + side_arrow(610, 130, 790, 222, '„napad”', BLUE, 'r')
    s += f'<path d="M370,285 L670,285" stroke="{BLUE}" stroke-width="2.6" stroke-dasharray="7 6" fill="none"/>' + text(520, 272, 'prepričavaju što su čuli', 18, BLUE)
    return 410, s, 'Lamport, Shostak i Pease (1982): izdajica može biti i zapovjednik'


@fig
def generals_two_views():
    s = ''
    for k, (title, cmd_state, l2_state, to2, says) in enumerate([
            ('Slučaj a: izdajica je poručnik 2', '', 'bad', '„napad”', '„rekao je povlačenje”'),
            ('Slučaj b: izdajica je zapovjednik', 'bad', '', '„povlačenje”', '„rekao je povlačenje”')]):
        ox = k * 520
        s += text(ox + 260, 28, title, 20, RED, 600)
        s += node(ox + 150, 45, 220, 80, 'Zapovjednik', '', cmd_state)
        s += node(ox + 20, 225, 200, 80, 'Poručnik 1', '') + node(ox + 300, 225, 200, 80, 'Poručnik 2', '', l2_state)
        s += side_arrow(ox + 205, 132, ox + 130, 218, '„napad”', BLUE, 'l') + side_arrow(ox + 315, 132, ox + 390, 218, to2, RED if k else BLUE, 'r')
        s += arrow(ox + 300, 285, ox + 228, 285) + text(ox + 260, 340, says, 16, RED if not k else BLUE)
    s += f'<path d="M520,40 L520,330" stroke="#c6dbe8" stroke-width="2"/>'
    return 420, s, 'Poručnik 1 u oba slučaja vidi isto: „napad” i „rekao je povlačenje”'


@fig
def byz_threshold():
    # Same worst-case picture as for crashes (lecturer, 2026-11-26); the shared member B is the liar.
    return 420, overlap_rows([(3, 1, 'B', 'presjek samo lažljivac B', False),
                              (4, 1, 'B', 'presjek B, C: C je pošten', True)]), ''


@fig
def four_orgs():
    s, h = seq([('A', 'A · bizantski', 'bad'), ('B', 'B · predlaže tx1', ''), ('C', 'C · predlaže tx2', ''), ('D', 'D', '')],
               [('A', 'B', 'DA za tx1 · v7', 'bad'), ('A', 'C', 'DA za tx2 · v7', 'bad'), ('D', 'B', 'DA za tx1 · v7', ''),
                ('C', 'D', 'glasaj za tx2?', ''), ('note', 'D', 'već glasao za v7: NE'), ('note', 'B', 'A + B + D = 3 → tx1 konačan')],
               {'B': ('tx1 · v8', 'good'), 'C': ('tx2: samo 2 glasa', 'bad'), 'D': ('tx1 · v8', 'good')})
    return h + 30, s, 'Četiri organizacije: pošten D ne glasa dvaput, tx2 ne skupi kvorum'


@fig
def silent_member():
    s = dot(230, 110, 'A', 'bad') + dot(410, 110, 'B') + dot(590, 110, 'C') + dot(770, 110, 'D')
    s += text(230, 175, 'bizantski, šuti', 18, RED, 600)
    s += bracket(376, 804, 200, 'B + C + D = 3 = 2f + 1 → odluka', GREEN, False)
    return 300, s, 'n − f = 3 poštenih dovoljno je za kvorum i bez A'


@fig
def timing_algorithms():
    """Same observation, two algorithms: only the partially synchronous one keeps timeouts out of the decision (lecturer, 2026-10-28)."""
    s = ''
    cols = [(270, 'Sinkroni algoritam', BLUE, [('zna rok Δ', 'plain'), ('nakon Δ: „C je pao”', 'plain'), ('odluči bez C', 'plain')],
             'ispravno samo ako je Δ stvarna granica', RED),
            (770, 'Djelomično sinkroni algoritam', AMBER, [('ne zna rok Δ', 'plain'), ('istek roka: novi krug, dulji rok', 'note'), ('odluči tek s 2f + 1 glasova', 'good')],
             'istek roka nikad ne mijenja odluku', GREEN)]
    for cx, title, c, steps, note, nc in cols:
        s += text(cx, 30, title, 22, c, 700)
        for i, (lab, tone) in enumerate(steps):
            y = 80 + i * 78
            s += pill(cx, y, 420, lab, tone, 19, 52)
            if i < len(steps) - 1:
                s += arrow(cx, y + 28, cx, y + 48)
        s += text(cx, 315, note, 18, nc, 600)
    s += f'<path d="M520,20 L520,325" stroke="#c6dbe8" stroke-width="2"/>'
    return 380, s, 'Vrijeme smije ubrzati odluku, ali je ne smije učiniti pogrešnom'


@fig
def bft_phases():
    s = ''
    steps = [('Prijedlog', 'vođa predlaže tx1 · v7'), ('Priprema', '2f + 1 prihvaća prijedlog'), ('Potvrda', '2f + 1 zna da su drugi prihvatili'), ('Izvrši', 'tx1 · v8 konačan')]
    for i, (t, sub) in enumerate(steps):
        cx = 135 + i * 257
        s += pill(cx, 70, 220, t, 'plain', 22, 56) + text(cx, 130, sub, 16, MUTED)
        if i < 3:
            s += arrow(cx + 114, 70, cx + 142, 70)
    s += pill(520, 215, 760, 'vođa šuti ili laže → istek roka → vođa je sljedeći član po redu', 'note', 19, 52)
    return 300, s, 'Shema BFT protokola, npr. PBFT (Castro i Liskov, 1999)'


@fig
def bft_commit():
    """Why the commit phase: after a view change the new leader asks any 2f + 1 members (lecturer, 2026-12-08).
    n = 4, f = 1; A is the lying leader (red), knowers green; B is the next leader and hears A, B, C while D is late."""
    rows_ = [('Samo priprema', 'D izvrši čim sam zna', {'D'}, 'nitko od A, B, C ne zna za tx1', 'B smije predložiti tx2 ✗', False),
             ('Priprema + potvrda', 'D izvrši tek kad 3 jave „znam”', {'C', 'D'}, 'C zna i javi tx1', 'B mora nastaviti s tx1 ✓', True)]
    s = ''
    for k, (title, sub, knows, line1, line2, ok) in enumerate(rows_):
        y0, col = 5 + k * 160, GREEN if ok else RED
        x = lambda i: 350 + i * 110
        s += text(150, y0 + 70, title, 22, INK, 700) + text(150, y0 + 100, sub, 17, MUTED, 600)
        for i, m in enumerate('ABCD'):
            if m == 'A':
                s += dot(x(i), y0 + 76, m, 'bad', 30) + text(x(i), y0 + 130, 'vođa, laže', 17, RED, 600)
            elif m in knows:
                s += f'<circle cx="{x(i)}" cy="{y0 + 76}" r="30" fill="#e8f4ec" stroke="{GREEN}" stroke-width="3"/>' + text(x(i), y0 + 84, m, 22, GREEN, 700)
                s += text(x(i), y0 + 130, 'zna', 17, GREEN, 600)
            else:
                s += dot(x(i), y0 + 76, m, '', 30) + text(x(i), y0 + 130, 'ne zna', 17, MUTED, 600)
        s += bracket(x(0) - 34, x(2) + 34, y0 + 154, 'novi vođa B pita A, B, C' if k == 0 else '', BLUE, False)
        s += text(870, y0 + 70, line1, 19, col, 600) + text(870, y0 + 100, line2, 19, col, 700)
    return 325, s, ''


@fig
def bft_cost():
    import math
    s = ''
    for k, (n, cx) in enumerate([(4, 260), (8, 780)]):
        pts = [(cx + 120 * math.cos(2 * math.pi * i / n - math.pi / 2), 150 + 110 * math.sin(2 * math.pi * i / n - math.pi / 2)) for i in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                s += f'<path d="M{pts[i][0]:.0f},{pts[i][1]:.0f} L{pts[j][0]:.0f},{pts[j][1]:.0f}" stroke="#b9cfdd" stroke-width="1.6"/>'
        for x, y in pts:
            s += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="13" fill="#f8fbfd" stroke="{BLUE}" stroke-width="2"/>'
        s += text(cx, 305, f'n = {n}: {n * (n - 1)} poruka po koraku', 21, INK, 600)
    return 380, s, 'Svaki član šalje svakome: broj poruka raste s n²'


@fig
def known_membership():
    s = ''.join(node(25 + i * 255, 20, 225, 110, k, 'na popisu') for i, k in enumerate('ABCD'))
    s += pill(520, 200, 700, 'popis članova dogovoren je unaprijed', 'good', 20, 52)
    return 290, s, 'Sve dosad: n i f brojimo po poznatim organizacijama'


@fig
def open_identities():
    s = ''
    for i, (ident, who) in enumerate([('čvor 3f9a', '?'), ('čvor 71c2', '?'), ('čvor b04e', '?'), ('čvor e5d8', '?')]):
        s += node(25 + i * 255, 20, 225, 110, ident, 'tko je iza?')
    s += pill(520, 200, 760, 'pridružiti se može bilo tko, bez popisa', 'note', 20, 52)
    return 290, s, 'Otvorena mreža vidi identitete, ne osobe ni organizacije'


@fig
def sybil():
    s = ''
    for i, k in enumerate('ABCD'):
        s += dot(130 + i * 110, 120, k)
    for i in range(3):
        s += dot(640 + i * 110, 120, f'M{i + 1}', 'sybil')
    s += f'<rect x="595" y="55" width="310" height="130" rx="20" fill="none" stroke="{RED}" stroke-width="2.2" stroke-dasharray="7 5"/>' + text(750, 215, 'jedna strana, tri identiteta', 19, RED, 600)
    s += text(295, 215, 'četiri organizacije', 19, INK, 600)
    s += pill(520, 285, 820, '7 identiteta → „f = 2”, ali M drži 3 glasa od 7', 'bad', 20, 52)
    return 370, s, 'Douceur (2002): Sybil napad'


@fig
def limit_identities():
    s = pill(270, 60, 470, 'Središnji upis identiteta', 'plain', 21, 56) + text(270, 125, 'netko odobrava članove', 18, MUTED) + text(270, 152, '→ opet koordinator (lekcija 01)', 18, RED)
    s += pill(770, 60, 470, 'Cijena po identitetu', 'plain', 21, 56) + text(770, 125, 'svaki glas troši teško umnoživ resurs', 18, MUTED) + text(770, 152, '→ predavanje 04', 18, BLUE)
    return 230, s, 'Dva smjera; nijedan ne dolazi besplatno'


@fig
def counter():
    s = ''
    items = [('„podnosi lažljivca”', 'M doda 3 čvora: od 7 glasova drži 3 > f', 'Sybil napad'),
             ('„konačna kad 3 glasa”', 'od 7 čvorova dva skupa od 3 ne moraju se ni preklapati', 'kvorum 2f + 1'),
             ('„vođa je pao”', 'vođa samo kasni; ostali su tx1 već potvrdili', '„FLP”: spor ili stao?')]
    for i, (t, sub, ref) in enumerate(items):
        y, c = 15 + i * 112, ROW_COLOURS[i]
        s += f'<rect x="25" y="{y}" width="990" height="96" rx="12" fill="#f3f8fb"/><rect x="25" y="{y}" width="7" height="96" fill="{c}"/>'
        s += text(195, y + 56, t, 23, c, 600) + text(665, y + 44, sub, 20) + text(665, y + 75, ref, 16, MUTED)
    return 400, s, 'Popravak: poznato članstvo, kvorum po modelu, istek roka samo za napredovanje'


@fig
def recap():
    return 340, rows(['Konsenzus|dogovor + valjanost (sigurnost) i okončanje (napredovanje)',
                      'Prag|pad: n ≥ 2f + 1 · bizantski: n ≥ 3f + 1',
                      'Članstvo|f broji neovisne članove, ne identitete']), \
        'Svaki prag vrijedi samo uz izričit model vremena, kvarova i članstva'


@fig
def next_question():
    s = pill(270, 60, 470, 'Tko je poslao poruku?', 'plain', 21, 56) + text(270, 122, 'provjerljiv potpis → predavanje 03', 18, BLUE)
    s += pill(770, 60, 470, 'Je li zapis naknadno mijenjan?', 'plain', 21, 56) + text(770, 122, 'povezani zapisi → predavanje 03', 18, BLUE)
    return 210, s, 'Prvo alati za provjeru, zatim otvorena mreža bez popisa članova (predavanje 04)'


if __name__ == '__main__':
    for name, fn in FIG.items():
        height, body, caption = fn()
        export(name, height, body, caption)
    print('Exported', len(FIG), 'SVG/PDF pairs')
