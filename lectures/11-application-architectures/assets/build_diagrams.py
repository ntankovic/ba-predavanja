"""Original editable BA 11 illustrations, exported to SVG and vector PDF.

Helpers copied from BA 09 (only the ones used here) so the lectures share one
visual grammar: cards with a blue side bar are nodes; tinted cards are records
and services; green = the client can check it, amber = trust remains, red = the
service lies or the record was replaced.
"""
from pathlib import Path
import sys, subprocess, textwrap
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'scripts'))
from diagram_style import box, text, arrow, markers, BLUE, RED, INK
from version_chips import chips

P = Path(__file__).parent
MUTED, GREEN, AMBER, VIOLET = '#6b7f8e', '#28674b', '#b38337', '#7770a5'
ROW_COLOURS = [BLUE, VIOLET, AMBER, GREEN]
SHADOW = '<filter id="soft" x="-10%" y="-10%" width="120%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#24445c" flood-opacity=".10"/></filter>'
CARD_TONES = {'': ('#ffffff', '#a9bdcb', '#e8f1f7', INK), 'note': ('#fffaf2', '#e2bf86', '#fcecd2', '#8a5a1c'),
              'good': ('#f6fbf8', '#9fcdb1', '#e1f2e8', GREEN), 'bad': ('#fffafa', '#e3a9ae', '#fbe4e7', RED)}
CARD_TONES['acct'] = ('#ffffff', '#b5a0d4', '#f0ebfa', '#594079')
FIG = {}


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


def pill(cx, cy, w, label, tone='plain', size=22, h=56):
    fill, stroke, ink = {'plain': ('#f3f8fb', '#c6dbe8', INK), 'bad': ('#fbeaec', '#e3a5ad', RED),
                         'good': ('#e9f5ee', '#9fcdb1', GREEN), 'note': ('#fff6ea', '#ebcf9f', '#8a5a1c'),
                         'down': ('#f1f3f5', '#c9d1d8', MUTED)}[tone]
    size, h = max(size, 19), max(h, 44)
    return (f'<rect x="{cx - w / 2}" y="{cy - h / 2}" width="{w}" height="{h}" rx="{h / 2}" fill="{fill}" stroke="{stroke}" stroke-width="1.6" filter="url(#soft)"/>'
            + text(cx, cy + size * .36, label, size, ink, 600))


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


def mono(x, y, value, size=18, colour=INK, weight=400, anchor='middle'):
    """Digests and identifiers in a monospaced face."""
    return (f'<text x="{x}" y="{y}" font-family="Menlo, monospace" font-size="{size}" font-weight="{weight}" '
            f'fill="{colour}" text-anchor="{anchor}">{value}</text>')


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


def label(x, y, value, size=19, colour=MUTED, weight=700, anchor='start'):
    return text(x, y, value, size, colour, weight).replace('text-anchor="middle"', f'text-anchor="{anchor}"')


def export(name, height, body, caption=''):
    # No caption inside the figure (lecturer, 2026-11-27): slide prose and chapter captions carry the message;
    # the caption space is trimmed from the canvas.
    if caption:
        height -= 40
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="{height}" viewBox="0 0 1040 {height}">'
           + markers().replace('</defs>', SHADOW + '</defs>') + f'<rect width="1040" height="{height}" fill="white"/>' + body + '</svg>')
    path = P / f'{name}.hr.svg'
    path.write_text(chips(svg))
    subprocess.run(['rsvg-convert', '-f', 'pdf', '-o', str(path.with_suffix('.pdf')), str(path)], check=True)


def fig(fn):
    FIG[fn.__name__.replace('_', '-')] = fn
    return fn


def arr(x, y, x2, y2, color=MUTED, dash=False, both=False):
    """Arrow with a head in the line colour (the shared arrow() has only blue and red heads)."""
    import math
    a = math.atan2(y2 - y, x2 - x)
    def head(px, py, b):
        pts = [(px, py)] + [(px - 15 * math.cos(b + d), py - 15 * math.sin(b + d)) for d in (.42, -.42)]
        return f'<path d="M{pts[0][0]:.1f},{pts[0][1]:.1f} L{pts[1][0]:.1f},{pts[1][1]:.1f} L{pts[2][0]:.1f},{pts[2][1]:.1f} Z" fill="{color}"/>'
    s = f'<path d="M{x},{y} L{x2 - 8 * math.cos(a):.1f},{y2 - 8 * math.sin(a):.1f}" stroke="{color}" stroke-width="3" fill="none"' + (' stroke-dasharray="8 6"' if dash else '') + '/>'
    return s + head(x2, y2, a) + (head(x, y, a + math.pi) if both else '')


def lrows(items, title_w=300, h=80, gap=12, size=22, colours=None):
    """Concept rows: bold term left-aligned, explanation left-aligned in its own column."""
    s = ''
    for i, item in enumerate(items):
        title, sub = item.split('|', 1)
        y, c = 10 + i * (h + gap), (colours or ROW_COLOURS)[i % len(colours or ROW_COLOURS)]
        s += (f'<rect x="20" y="{y}" width="1000" height="{h}" rx="14" fill="#f6f9fb" stroke="#dfe8ee"/>'
              f'<rect x="20" y="{y}" width="10" height="{h}" rx="5" fill="{c}"/>')
        s += label(50, y + h / 2 + 8, title, 24, c)
        lines = textwrap.wrap(sub, int((930 - title_w) / (size * .455)))
        for j, l in enumerate(lines):
            s += label(50 + title_w, y + h / 2 + 8 + (j - (len(lines) - 1) / 2) * (size + 5), l, size, INK, 400)
    return 10 + len(items) * (h + gap), s, ''


def badge(cx, cy, n, color=BLUE, r=17):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" stroke="#ffffff" stroke-width="2"/>' + text(cx, cy + 7, str(n), 20, '#ffffff', 700)


def blk(x, y, title, sub, tone='', w=190, h=92):
    return card(x, y, w, h, title, [sub], tone, title_size=21, line_size=20, band=40)


@fig
def recap_10():
    s = panel(20, 10, 490, 265, 'Predavanje 10: registar i IPFS', '', VIOLET, 21)
    for i, t in enumerate(('ugovor: vlasnik, sažetak slike i CID', 'IPFS: metapodaci i slika', 'dostupno dok netko čuva kopiju', 'sučelje provjerava preuzete bajtove')):
        s += text(265, 112 + i * 42, t, 22, INK)
    s += panel(530, 10, 490, 265, 'Otvoreno za danas', '', RED, 21)
    for i, t in enumerate(('kako pretražiti tisuće radova?', 'tko još sudjeluje u aplikaciji?', 'što ako taj sudionik laže', 'ili prestane raditi?')):
        s += text(775, 112 + i * 42, t, 22, INK)
    return 290, s, ''


@fig
def requests():
    return lrows(['Pretraga|„Pronađi sve radove koji u nazivu imaju riječ izložba.”',
                  'Kontakt|„Komu se javiti za posudbu plakata?”',
                  'Obavijest|„Javi mi e-poštom kada se vlasnik rada promijeni.”',
                  'Identitet|„Pripada li račun 0xf39F…2266 doista muzeju?”',
                  'Prijevoz|„Je li temperatura u prijevozu bila ispod 25 °C?”'], 200, 70, 12)


@fig
def method():
    q = ['Tko se mora složiti|koje strane moraju vidjeti isti zapis',
         'Tko smije mijenjati|i tko provjerava to ovlaštenje',
         'Što ako operater laže ili nestane|može li korisnik to otkriti i nastaviti bez njega',
         'Koliko stoji|gas, kašnjenje, javnost podataka, održavanje']
    return lrows(q, 440, 82, 12, 21)


@fig
def placements():
    d = [('1  Stanje ugovora', ['vlasnik rada', '', 'mijenja se samo', 'transakcijom,', 'prema pravilima'], ''),
         ('2  Uz sažetak', ['slika plakata', '', 'datoteka je izvan,', 'a njezin sažetak', 'u ugovoru'], 'good'),
         ('3  Izvedeno', ['indeks naziva', '', 'može se ponovno', 'izračunati iz', 'blockchaina'], 'acct'),
         ('4  Vlastita baza', ['kontakt osobe', '', 'nema traga na', 'blockchainu;', 'vrijedi riječ', 'operatera'], 'note')]
    s = ''
    for i, (t, ls, tone) in enumerate(d):
        x = 20 + i * 254
        s += card(x, 50, 238, 250, t, [], tone, 22, 21, 50)
        s += text(x + 119, 136, ls[0], 22, INK, 700)
        for j, l in enumerate(ls[2:]):
            s += text(x + 119, 178 + j * 30, l, 21, INK)
    s += text(139, 32, 'na blockchainu', 22, BLUE, 700) + text(647, 32, 'izvan blockchaina', 22, MUTED, 700)
    s += f'<path d="M274,24 H530 M764,24 H1020" stroke="#c9d1d8" stroke-width="2"/>'
    return 315, s, ''


@fig
def search_gas():
    cap = 16_777_216
    data = [('10 radova', 53_651, False), ('100 radova', 314_393, False), ('1000 radova', 2_921_705, False), ('oko 5800 radova', cap, True)]
    s, x0, w = '', 250, 560
    for i, (n, g, est) in enumerate(data):
        y = 20 + i * 74
        s += label(x0 - 18, y + 33, n, 22, INK, 600, 'end')
        s += f'<rect x="{x0}" y="{y}" width="{max(3, w * g / cap):.1f}" height="50" rx="4" fill="{"#fbeaec" if est else BLUE}" stroke="{RED if est else BLUE}" stroke-width="1.6"' + (' stroke-dasharray="7 5"' if est else '') + '/>'
        s += label(x0 + w * g / cap + 14, y + 33, f'{g:,}'.replace(',', ' '), 22, RED if est else INK)
    s += f'<path d="M{x0},8 V318" stroke="#9fb3c2" stroke-width="2"/><path d="M{x0 + w},8 V318" stroke="{RED}" stroke-width="2.4" stroke-dasharray="8 6"/>'
    s += text(x0 + w, 345, 'najviše gasa za jednu transakciju', 21, RED, 700)
    s += text(x0 + 130, 345, 'gas za jednu pretragu', 21, MUTED, 600)
    return 358, s, ''


@fig
def indexer():
    s = card(20, 60, 250, 210, 'Registar (ugovor)', ['Registriran(1, A, …)', 'Registriran(2, B, …)', 'Prenesen(1, A, C)'], '', 22, 21)
    s += node(375, 90, 220, 150, 'Indekser', 'čita blokove redom')
    s += card(700, 60, 320, 210, 'Baza podataka indeksera', [], 'acct', 22, 21)
    for i, r in enumerate([('id', 'naziv', 'vlasnik'), ('1', 'Plakat izložbe', 'C'), ('2', 'Katalog izložbe', 'B')]):
        y = 136 + i * 44
        s += label(718, y, r[0], 21, MUTED if not i else INK, 700 if not i else 400) + label(760, y, r[1], 21, MUTED if not i else INK, 700 if not i else 400)
        s += label(1004, y, r[2], 21, MUTED if not i else INK, 700 if not i else 600, 'end')
    s += arr(276, 165, 369, 165, BLUE) + text(322, 148, 'događaji', 20, BLUE, 700)
    s += arr(601, 165, 694, 165, VIOLET) + text(647, 148, 'upis', 20, VIOLET, 700)
    s += node(375, 330, 220, 80, 'Sučelje')
    s += arr(480, 324, 480, 246, MUTED, both=True) + label(505, 292, 'upit „izložbe” i odgovor', 21, MUTED, 600)
    return 425, s, ''


@fig
def reorg():
    s = label(20, 60, 'Blockchain', 23, BLUE) + label(20, 88, 'nakon zamjene', 20, MUTED, 400)
    s += label(20, 285, 'Indeks', 23, VIOLET) + label(20, 313, 'prije usklađivanja', 20, MUTED, 400)
    for i, (n, sub) in enumerate([('Blok 3', 'sažetak 93cf'), ('Blok 4', 'sažetak d290')]):
        s += blk(230 + i * 260, 20, n, sub) + blk(230 + i * 260, 245, n, sub)
        s += arr(325 + i * 260, 237, 325 + i * 260, 120, GREEN, both=True)
        s += text(325 + i * 260 + 58, 186, 'jednako', 21, GREEN, 700)
    s += blk(750, 20, 'Blok 5 (novi)', 'sažetak c115', '', 250) + blk(750, 245, 'Blok 5 (stari)', 'sažetak e9f8', 'bad', 250)
    s += arr(875, 237, 875, 120, RED, both=True) + text(943, 186, 'različito', 21, RED, 700)
    for y in (66, 291):
        s += arr(486, y, 426, y, MUTED) + arr(746, y, 686, y, MUTED)
    s += text(875, 372, 'Letak izložbe', 21, RED, 600) + text(560, 372, 'zajednički blok: od njega se nastavlja', 21, GREEN, 600)
    return 388, s, ''


@fig
def check():
    s = card(20, 15, 490, 330, 'Ispravnost', [], 'good', 25, 21, 54) + card(530, 15, 490, 330, 'Potpunost', [], 'note', 25, 21, 54)
    a = ['„Je li vraćeni redak točan?”', '', 'usporedba s radovi(1) u ugovoru', 'jedan upit po vraćenom retku', '', 'promijenjen vlasnik: otkriva se']
    b = ['„Jesu li vraćeni svi radovi?”', '', 'treba pročitati sve nazive', '1000 radova: 1000 upita', '', 'izostavljen rad: ostaje skriven']
    for x, ls, c in ((265, a, GREEN), (775, b, '#8a5a1c')):
        for j, l in enumerate(ls):
            s += text(x, 112 + j * 41, l, 23 if j else 24, c if j in (0, 5) else INK, 700 if j in (0, 5) else 400)
    return 360, s, ''


@fig
def oracle():
    s = card(20, 70, 270, 170, 'Izvan blockchaina', ['arhiva, svjedoci,', 'prijava udruge C'], 'note', 22, 21, 46)
    s += node(385, 70, 270, 170, 'Administrator', 'čita dokaze i odlučuje: rad 1 je sporan')
    s += card(750, 70, 270, 170, 'Registar', ['radovi(1).sporan', '= true'], '', 22, 21, 46)
    s += arr(296, 155, 379, 155, AMBER) + arr(661, 155, 744, 155, BLUE)
    s += text(337, 138, 'tvrdnja', 20, '#8a5a1c', 700) + text(702, 138, 'potpis', 20, BLUE, 700)
    s += text(337, 290, 'ovdje ugovor ne vidi ništa', 22, RED, 700) + text(800, 290, 'ovdje ugovor provjerava samo tko šalje', 22, GREEN, 700)
    return 310, s, ''


@fig
def backend():
    s = card(20, 15, 490, 290, 'Smije', [], 'good', 25, 21, 52) + card(530, 15, 490, 290, 'Ne smije', [], 'bad', 25, 21, 52)
    for x, ls in ((265, ['čuvati privatne kontakte', 'slati obavijesti o prijenosu', 'čuvati kopije datoteka na IPFS-u', 'ubrzati prikaz privremenom kopijom']),
                  (775, ['čuvati privatne ključeve korisnika', 'potpisivati u ime svih korisnika', 'odlučivati tko je vlasnik rada', 'prikazivati kopiju kao jedini izvor'])):
        for j, l in enumerate(ls):
            s += text(x, 118 + j * 48, l, 23, INK)
    return 320, s, ''


@fig
def identity():
    s = card(20, 55, 290, 160, 'Račun', ['0xf39F…2266', 'dokaz: potpis'], 'acct', 24, 22, 50)
    s += card(730, 55, 290, 160, 'Institucija', ['Muzej A', 'izvan blockchaina'], 'note', 24, 22, 50)
    s += f'<path d="M318,135 H722" stroke="{RED}" stroke-width="3" stroke-dasharray="9 7"/>'
    s += pill(520, 135, 300, 'tko to potvrđuje?', 'bad', 23, 58)
    s += label(20, 262, 'Potpis dokazuje: potpisnik drži ključ ovog računa.', 23, GREEN, 700)
    s += label(20, 300, 'Potpis ne dokazuje: potpisnik je zaposlenik muzeja i smije djelovati u njegovo ime.', 23, RED, 700)
    return 318, s, ''


@fig
def tokens():
    s = card(20, 15, 490, 290, 'Zamjenjivi token (ERC-20)', [], '', 24, 21, 52) + card(530, 15, 490, 290, 'Nezamjenjivi token (ERC-721)', [], 'acct', 24, 21, 52)
    a = [('stanje', 'račun → količina'), ('primjer', 'A ima 34 glasa, B ima 25'), ('upit', 'balanceOf(A)'), ('jedinice', 'međusobno jednake')]
    b = [('stanje', 'oznaka tokena → vlasnik'), ('primjer', 'rad 1 drži C'), ('upit', 'ownerOf(1)'), ('jedinice', 'svaka je različita')]
    for x, ls in ((44, a), (554, b)):
        for j, (k, v) in enumerate(ls):
            s += label(x, 118 + j * 48, k, 22, MUTED, 600) + label(x + 115, 118 + j * 48, v, 23, INK, 400)
    return 320, s, ''


@fig
def supply():
    s = node(20, 15, 200, 80, 'Muzej A') + node(420, 15, 200, 80, 'Prijevoznik') + node(820, 15, 200, 80, 'Galerija B')
    s += arr(226, 55, 414, 55, BLUE) + arr(626, 55, 814, 55, BLUE)
    s += text(320, 40, 'predaje sliku', 21, BLUE, 700) + text(720, 40, 'predaje sliku', 21, BLUE, 700)
    s += card(20, 125, 490, 250, 'Zapis dokazuje', [], 'good', 24, 21, 50) + card(530, 125, 490, 250, 'Zapis ne dokazuje', [], 'bad', 24, 21, 50)
    for x, ls in ((265, ['koji je račun potpisao primopredaju', 'u kojem je bloku zapis nastao', 'da mjerenja nisu naknadno mijenjana', '(sažetak datoteke s mjerenjima)']),
                  (775, ['da je senzor mjerio točno', 'da je senzor bio uz sliku', 'da je u sanduku izvorna slika', 'da je potpisnik pregledao sanduk'])):
        for j, l in enumerate(ls):
            s += text(x, 218 + j * 42, l, 22, INK)
    return 390, s, ''


@fig
def dao():
    st = [('prijedlog', 'poziv funkcije', 'plain'), ('snimka', 'glasovi u bloku', 'plain'), ('glasovanje', 'za, protiv, suzdržan', 'note'), ('provjera', 'kvorum i većina', 'note'), ('izvršenje', 'ugovor sam poziva', 'good')]
    s = ''
    for i, (t, d, tone) in enumerate(st):
        x = 110 + i * 205
        s += pill(x, 48, 172, t, tone, 23, 58) + text(x, 108, d, 20, MUTED, 600)
        if i < 4:
            s += arr(x + 90, 48, x + 116, 48, MUTED)
    s += panel(20, 145, 490, 165, 'Ugovor može provesti', 'zbrojiti glasove i promijeniti vlastito stanje ili pozvati drugi ugovor', GREEN, 23)
    s += panel(530, 145, 490, 165, 'Ugovor ne može provesti', 'natjerati muzej da vrati sliku ili provjeriti je li odluka poštena', RED, 23)
    return 325, s, ''


@fig
def defi():
    s = card(20, 20, 300, 200, 'Na blockchainu', ['zalog: 150 X', 'dug: 100 Y', 'pravilo: zalog ≥ 120 % duga'], '', 23, 21, 48)
    s += card(370, 20, 300, 200, 'Oracle: 1 X = 1,00 Y', ['150 / 100 = 150 %', 'zalog je dovoljan'], 'good', 23, 22, 48)
    s += card(720, 20, 300, 200, 'Oracle: 1 X = 0,70 Y', ['105 / 100 = 105 %', 'zalog se oduzima'], 'bad', 23, 22, 48)
    s += text(520, 270, 'Ugovor u oba slučaja točno provodi pravilo.', 24, INK, 700)
    s += text(520, 305, 'Ako je druga cijena pogrešna, korisnik gubi zalog bez pogreške u kodu ugovora.', 23, RED, 600)
    return 325, s, ''


@fig
def architecture():
    n = lambda x, y, t, sub: node(x, y, 280 if x == 20 else 250, 96, t, sub)
    s = n(20, 20, 'Novčanik', 'ključ korisnika') + n(20, 205, 'Sučelje', 'u pregledniku') + n(20, 390, 'Pozadinska usluga', 'kontakti, obavijesti')
    s += n(400, 20, 'RPC čvor', 'kopija stanja') + n(400, 205, 'Indekser', 'pretraga') + n(400, 390, 'IPFS čvor', 'metapodaci, slike')
    s += card(770, 20, 250, 281, 'Registar (ugovor)', ['vlasnik', 'sažetak slike', 'CID metapodataka', 'oznaka spora'], '', 23, 21, 50)
    s += node(770, 390, 250, 96, 'Administrator', 'odluka o sporu')
    s += arr(306, 68, 394, 68, GREEN) + badge(346, 68, 1, GREEN)
    s += arr(160, 199, 160, 122, GREEN)
    s += arr(306, 222, 416, 122, AMBER) + badge(357, 175, 2, AMBER)
    s += arr(306, 258, 394, 258, AMBER) + badge(346, 258, 3, AMBER)
    s += arr(306, 285, 416, 384, GREEN) + badge(357, 331, 4, GREEN)
    s += arr(160, 307, 160, 384, AMBER) + badge(160, 345, 5, AMBER)
    s += arr(656, 68, 764, 68, GREEN)
    s += arr(525, 199, 525, 122, AMBER)
    s += arr(895, 384, 895, 307, AMBER) + badge(895, 345, 6, AMBER)
    s += f'<circle cx="325" cy="530" r="9" fill="{GREEN}"/>' + label(343, 537, 'štiti potpis ili provjera klijenta', 21, GREEN, 700)
    s += f'<circle cx="775" cy="530" r="9" fill="{AMBER}"/>' + label(793, 537, 'ostaje povjerenje', 21, '#8a5a1c', 700)
    s += label(20, 537, 'Strelica: tko koga poziva', 21, MUTED, 600)
    return 555, s, ''


@fig
def counter():
    return lrows(['„Na blockchainu = istinito”|zapis dokazuje tko je što potpisao i kada, a ne da je tvrdnja točna',
                  '„Provjereno = potpuno”|provjera vraćenih redaka ne otkriva izostavljeni rad',
                  '„Tokeni = decentralizirano”|član s više od polovice glasova odlučuje sam'], 390, 92, 14, 22, [RED, AMBER, VIOLET])


@fig
def recap():
    return lrows(['Metoda|tko se slaže, tko mijenja, što ako operater laže ili nestane, cijena',
                  'Mjesto|stanje ugovora, uz sažetak, izvedeno iz blockchaina, vlastita baza',
                  'Indekser|ubrzava pretragu; klijent provjerava ispravnost, ali ne i potpunost',
                  'Vanjski svijet|oracle i identitet: povjerenje u potpisnika ostaje',
                  'Scenariji|što više tvrdnji o vanjskom svijetu, to manje ugovor može jamčiti'], 190, 74, 10)


@fig
def next_question():
    s = text(520, 40, 'Isti registar, tri moguća temelja', 26, INK, 700)
    for i, (t, d, tone) in enumerate([('Ethereum (L1)', ['svaki čvor izvršava', 'svaku transakciju'], ''), ('Sloj 2 (L2)', ['izvršavanje izvan L1,', 'podaci objavljeni na L1'], 'acct'), ('Obična baza', ['jedan operater,', 'bez konsenzusa'], 'note')]):
        s += card(20 + i * 345, 70, 310, 165, t, d, tone, 24, 22, 52)
    s += text(520, 285, 'Koliko nas stoji dogovor bez upravitelja i treba li nam uopće?', 25, BLUE, 700)
    return 305, s, ''


if __name__ == '__main__':
    for name, fn in FIG.items():
        height, body, caption = fn()
        export(name, height, body, caption)
    print('Exported', len(FIG), 'SVG/PDF pairs')
