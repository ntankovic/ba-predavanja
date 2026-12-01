"""Write the GitHub Pages catalog (index.html) of the published Croatian slide decks.

Usage: python3 scripts/build_pages_index.py SITE_DIR

Lists the developed decks in output/hr/slides/ (lecture.json status other than
"planned", so build-sample decks stay unpublished) with title, version and
duration from lecture.json, slide count from timing.json, and a link to the
Croatian lecture PDF when output/hr/lectures/<name>.pdf exists (the workflow
copies those PDFs into SITE_DIR/pdf/). The course plan groups the
lectures into the units (cjeline) listed in UNITS.
"""

import argparse
from datetime import date, datetime
import html
import json
from pathlib import Path
import re
import subprocess
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
SLIDES = ROOT / 'output/hr/slides'
PDFS = ROOT / 'output/hr/lectures'


def published(name):
    info = ROOT / 'lectures' / name / 'lecture.json'
    return info.is_file() and json.loads(info.read_text(encoding='utf-8')).get('status') != 'planned'


def slide_title(path):
    match = re.search(r'^title:\s*"?(.*?)"?\s*$', path.read_text(encoding='utf-8'), re.M)
    return match.group(1) if match else None


def last_change(path):
    """Date and time (Europe/Zagreb) of the last commit that changed a published deck; file mtime outside git."""
    try:
        stamp = subprocess.run(['git', 'log', '-1', '--format=%cI', '--', str(path)], cwd=ROOT,
                               capture_output=True, text=True, check=True).stdout.strip()
        moment = datetime.fromisoformat(stamp) if stamp else None
    except (OSError, subprocess.CalledProcessError, ValueError):
        moment = None
    if moment is None:
        moment = datetime.fromtimestamp(path.stat().st_mtime).astimezone()
    return moment.astimezone(ZoneInfo('Europe/Zagreb'))


def deck(html_path):
    name = html_path.stem
    lecture = ROOT / 'lectures' / name
    info = json.loads((lecture / 'lecture.json').read_text(encoding='utf-8'))
    timing_path = lecture / 'timing.json'
    timing = json.loads(timing_path.read_text(encoding='utf-8')) if timing_path.is_file() else []
    minutes = round(max(s['end'] for s in timing)) if timing else info.get('duration_minutes')
    return {
        'name': name,
        'number': int(name[:2]),
        'title': info.get('title_hr') or slide_title(lecture / 'slides.hr.qmd') or name,
        'version': info.get('slides_version'),
        'slides': len(timing) or None,
        'minutes': minutes,
        'pdf': f'pdf/{name}.pdf' if (PDFS / f'{name}.pdf').is_file() else None,
        'updated': last_change(html_path),
    }


# Course units (cjeline) shown in the plan: title, guiding question, lecture numbers.
UNITS = [
    ('Zajedničko stanje, povjerenje i konsenzus',
     'Kako se sudionici bez upravitelja dogovore o zajedničkom stanju?', [1, 2, 3]),
    ('Otvorene mreže: Bitcoin i Ethereum',
     'Kako otvorena mreža bira zajedničku povijest i izvršava programe?', [4, 5, 6]),
    ('Pametni ugovori i Web3 aplikacije',
     'Kako napisati, provjeriti i s korisnikom povezati pametni ugovor?', [7, 8, 9]),
    ('Pohrana, arhitektura i procjena',
     'Treba li aplikaciji blockchain i koju cijenu zbog toga plaćamo?', [10, 11, 12]),
]


def slides_label(n):
    """Croatian plural: 1, 21 slajd · 2-4, 22-24 slajda · otherwise slajdova."""
    if n % 10 == 1 and n % 100 != 11:
        return f'{n} slajd'
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return f'{n} slajda'
    return f'{n} slajdova'


def card(d):
    e = html.escape
    label = 'Uvod' if d['number'] == 0 else f"Predavanje {d['number']:02d}"
    facts = [f"{d['minutes']} min" if d['minutes'] else None, slides_label(d['slides']) if d['slides'] else None,
             f"v{e(d['version'])}" if d['version'] else None]
    pdf = (f'<a class="btn ghost" href="{e(d["pdf"])}" download>PDF skripta</a>' if d['pdf'] else '')
    return f'''
      <article class="card">
        <a class="cover" href="{e(d['name'])}.html" target="_blank" rel="noopener" aria-label="Otvori slajdove: {e(d['title'])}">
          <span class="num">{d['number']:02d}</span>
        </a>
        <div class="body">
          <p class="kicker">{label}</p>
          <h3><a href="{e(d['name'])}.html" target="_blank" rel="noopener">{e(d['title'])}</a></h3>
          <p class="facts">{' · '.join(f for f in facts if f)}</p>
          <p class="updated">Izmijenjeno <time datetime="{d['updated'].isoformat()}">{d['updated'].strftime('%d. %m. %Y. u %H:%M')}</time></p>
          <div class="actions">
            <a class="btn" href="{e(d['name'])}.html" target="_blank" rel="noopener">Otvori slajdove</a>{pdf}
          </div>
        </div>
      </article>'''


def unit(title, question, numbers, published):
    ready = [n for n in numbers if n in published]
    status = f'{len(ready)} od {len(numbers)} objavljeno' if ready else 'u pripremi'
    dots = ''.join(f'<span class="dot{" on" if n in published else ""}" title="Predavanje {n:02d}"></span>'
                   for n in numbers)
    return f'''
        <li>
          <div><strong>{html.escape(title)}</strong><span>{html.escape(question)}</span></div>
          <div class="progress" aria-label="{status}">{dots}<em>{status}</em></div>
        </li>'''


def page(decks):
    published = {d['number'] for d in decks}
    cards = ''.join(card(d) for d in decks)
    blocks = ''.join(unit(*u, published) for u in UNITS)
    return f'''<!doctype html>
<html lang="hr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Blockchain aplikacije · Predavanja</title>
<meta name="description" content="Slajdovi predavanja iz kolegija Blockchain aplikacije, Fakultet informatike u Puli.">
<link rel="icon" href="fipu-logo.svg">
<style>
  :root {{
    --bg: #f5f7f9; --surface: #ffffff; --ink: #1e2b36; --muted: #5b6875; --line: #dde3e8;
    --accent: #1585b4; --accent-ink: #ffffff; --accent-soft: #e3f1f7; --cover: #1e2b36; --cover-ink: #e6edf3;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{
      --bg: #11181f; --surface: #1a232c; --ink: #e6edf3; --muted: #9aa7b3; --line: #2b3742;
      --accent: #4fb3dd; --accent-ink: #0d1a22; --accent-soft: #17303d; --cover: #0b1117; --cover-ink: #e6edf3;
    }}
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: var(--bg); color: var(--ink);
    font: 16px/1.5 "Source Sans Pro", "Source Sans 3", -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
  a {{ color: inherit; }}
  .wrap {{ max-width: 1040px; margin: 0 auto; padding: 0 16px; }}
  header {{ background: var(--surface); border-bottom: 4px solid var(--accent); }}
  .hero {{ display: flex; gap: 24px; align-items: center; padding: 36px 16px 32px; }}
  .logo {{ width: 84px; height: 84px; flex: none; background: #fff; border-radius: 14px; padding: 8px; }}
  .hero p {{ margin: 0; color: var(--muted); }}
  .hero h1 {{ margin: 2px 0 6px; font-size: clamp(28px, 5vw, 40px); line-height: 1.1; letter-spacing: -0.01em; }}
  .hero .links {{ margin-top: 12px; display: flex; flex-wrap: wrap; gap: 8px 18px; }}
  .hero .links a {{ color: var(--accent); font-weight: 600; text-decoration: none; }}
  .hero .links a:hover {{ text-decoration: underline; }}
  h2 {{ font-size: 13px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--muted); margin: 40px 0 14px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 14px; }}
  .card {{ display: flex; flex-direction: column; background: var(--surface); border: 1px solid var(--line);
    border-radius: 14px; overflow: hidden; transition: transform .15s ease, box-shadow .15s ease; }}
  .card:hover {{ transform: translateY(-2px); box-shadow: 0 10px 24px rgba(16, 32, 48, .12); }}
  .cover {{ position: relative; display: block; height: 76px; background: var(--cover); text-decoration: none;
    background-image: radial-gradient(circle at 1px 1px, rgba(255,255,255,.09) 1px, transparent 0);
    background-size: 18px 18px; }}
  .cover::after {{ content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 4px; background: var(--accent); }}
  .num {{ position: absolute; left: 16px; bottom: 8px; font-size: 42px; font-weight: 700; line-height: 1;
    color: var(--cover-ink); opacity: .92; font-variant-numeric: tabular-nums; }}
  .body {{ padding: 12px 16px 14px; display: flex; flex-direction: column; flex: 1; }}
  .kicker {{ margin: 0; font-size: 12px; font-weight: 600; color: var(--accent); text-transform: uppercase; letter-spacing: .06em; }}
  .card h3 {{ margin: 3px 0 4px; font-size: 17px; line-height: 1.25; }}
  .card h3 a {{ text-decoration: none; }}
  .facts {{ margin: 0; color: var(--muted); font-size: 13px; }}
  .updated {{ margin: 0 0 10px; color: var(--muted); font-size: 12.5px; }}
  .actions {{ margin-top: auto; display: flex; flex-wrap: wrap; gap: 6px; }}
  .btn {{ display: inline-block; padding: 4px 8px; border-radius: 6px; white-space: nowrap; background: var(--accent); color: var(--accent-ink);
    font-weight: 600; font-size: 12.5px; text-decoration: none; border: 1px solid var(--accent); }}
  .btn:hover {{ filter: brightness(1.08); }}
  .btn.ghost {{ background: transparent; color: var(--accent); }}
  .btn.ghost:hover {{ background: var(--accent-soft); filter: none; }}
  .plan {{ list-style: none; margin: 0; padding: 0; background: var(--surface); border: 1px solid var(--line); border-radius: 14px; }}
  .plan li {{ display: flex; justify-content: space-between; align-items: center; gap: 16px; padding: 14px 20px; }}
  .plan li + li {{ border-top: 1px solid var(--line); }}
  .plan strong {{ display: block; }}
  .plan span {{ color: var(--muted); font-size: 15px; }}
  .progress {{ display: flex; align-items: center; gap: 5px; flex: none; }}
  .dot {{ width: 10px; height: 10px; border-radius: 50%; border: 2px solid var(--accent); }}
  .dot.on {{ background: var(--accent); }}
  .progress em {{ font-style: normal; font-size: 13px; color: var(--muted); margin-left: 6px; min-width: 104px; }}
  footer.wrap {{ margin-top: 48px; margin-bottom: 32px; color: var(--muted); font-size: 14px; }}
  kbd {{ font: 12px/1 ui-monospace, Menlo, monospace; border: 1px solid var(--line); border-bottom-width: 2px;
    border-radius: 4px; padding: 2px 5px; background: var(--surface); }}
  @media (max-width: 560px) {{
    .hero {{ flex-direction: column; align-items: flex-start; gap: 14px; padding-top: 24px; }}
    .logo {{ width: 64px; height: 64px; }}
    .plan li {{ flex-direction: column; align-items: flex-start; gap: 8px; }}
  }}
  @media (prefers-reduced-motion: reduce) {{ .card {{ transition: none; }} .card:hover {{ transform: none; }} }}
</style>
</head>
<body>
<header>
  <div class="wrap hero">
    <img class="logo" src="fipu-logo.svg" alt="FIPU">
    <div>
      <p>Fakultet informatike · Sveučilište Jurja Dobrile u Puli</p>
      <h1>Blockchain aplikacije</h1>
      <p>izv. prof. dr. sc. Nikola Tanković · slajdovi predavanja</p>
      <div class="links"><a href="https://e-ucenje.unipu.hr" target="_blank" rel="noopener">Moodle (e-učenje)</a><a href="https://ntankovic.unipu.hr/ba" target="_blank" rel="noopener">Javni web kolegija</a></div>
    </div>
  </div>
</header>
<main class="wrap">
  <h2>Objavljena predavanja</h2>
  <div class="grid">{cards}
  </div>

  <h2>Plan kolegija</h2>
  <ul class="plan">{blocks}
  </ul>
</main>
<footer class="wrap">
  Slajdovi se otvaraju u pregledniku. <kbd>F</kbd> cijeli zaslon · <kbd>S</kbd> bilješke · <kbd>Esc</kbd> pregled svih slajdova.
  Ažurirano {date.today().strftime('%d. %m. %Y.')}
</footer>
<script>
  // When embedded (e.g. in Moodle), report the page height so the parent can size its iframe.
  if (window.parent !== window) {{
    const sendHeight = () => parent.postMessage({{ rsHeight: document.documentElement.scrollHeight }}, '*');
    window.addEventListener('load', sendHeight);
    new ResizeObserver(sendHeight).observe(document.body);
  }}
</script>
</body>
</html>
'''


# Attendance QR in the index header; click enlarges it (lecturer decision 2026-12-01).
# Empty path: the course has no attendance link yet, so no QR is shown.
ATTENDANCE_QR = 'lectures/00-course-introduction/assets/attendance-ba.png'
ATTENDANCE_URL = 'https://bit.ly/bc-tu-sam'


def attendance_qr():
    """Header button with the attendance QR as a data URI, plus its enlarge overlay."""
    import base64, mimetypes
    path = Path(__file__).resolve().parent.parent / ATTENDANCE_QR
    if not ATTENDANCE_QR or not path.is_file():
        return '', ''
    mime = mimetypes.guess_type(path.name)[0] or 'image/png'
    src = f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"
    short = ATTENDANCE_URL.split('//', 1)[-1]
    button = (f'    <button type="button" class="qr-mini" title="Evidencija prisutnosti" '
              f'aria-label="Evidencija prisutnosti: povećaj QR kod"><img alt="" src="{src}"></button>\n')
    tail = f'''<div class="qr-overlay" role="dialog"><div class="qr-title">Evidencija prisutnosti</div>
<img alt="QR kod za evidenciju prisutnosti" src="{src}"><a class="qr-link" href="{ATTENDANCE_URL}">{short}</a></div>
<style>
  .qr-mini {{ margin-left: auto; flex: none; width: 76px; height: 76px; padding: 5px; background: #fff; border: 1px solid #c6dbe8; border-radius: 10px; cursor: zoom-in; }}
  .qr-mini img {{ display: block; width: 100%; height: 100%; }}
  .qr-overlay {{ position: fixed; inset: 0; z-index: 100; display: none; flex-direction: column; align-items: center; justify-content: center; gap: 18px; background: rgba(255,255,255,.97); cursor: zoom-out; }}
  .qr-overlay.qr-open {{ display: flex; }}
  .qr-overlay img {{ width: min(70vh, 80vw); height: min(70vh, 80vw); }}
  .qr-overlay .qr-title {{ font-size: 32px; font-weight: 700; color: #18344b; }}
  .qr-overlay .qr-link {{ font-size: 28px; color: #1585b4; text-decoration: none; }}
  @media (max-width: 640px) {{ .qr-mini {{ margin-left: 0; width: 64px; height: 64px; }} }}
</style>
<script>
  (function () {{
    var overlay = document.querySelector('.qr-overlay');
    document.querySelector('.qr-mini').addEventListener('click', function () {{ overlay.classList.add('qr-open'); }});
    overlay.addEventListener('click', function (e) {{ if (e.target.tagName !== 'A') overlay.classList.remove('qr-open'); }});
    document.addEventListener('keydown', function (e) {{ if (e.key === 'Escape') overlay.classList.remove('qr-open'); }});
  }})();
</script>
'''
    return button, tail


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('site', type=Path, help='Directory that receives index.html')
    args = parser.parse_args()
    decks = sorted((deck(p) for p in SLIDES.glob('*.html') if published(p.stem)), key=lambda d: d['number'])
    args.site.mkdir(parents=True, exist_ok=True)
    html = page(decks)
    button, tail = attendance_qr()
    if button:
        html = html.replace('  </div>\n</header>', button + '  </div>\n</header>', 1).replace('</body>', tail + '</body>', 1)
    (args.site / 'index.html').write_text(html, encoding='utf-8')
    print(f"Wrote {args.site / 'index.html'} with {len(decks)} decks.")


if __name__ == '__main__':
    main()
