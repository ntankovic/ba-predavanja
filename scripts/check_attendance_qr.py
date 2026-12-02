"""Fail if a published Croatian deck lacks the attendance slide or the corner-QR script.

Published = lecture.json status is not "planned" (same rule as the Pages workflow).
A deck built before the shared corner-QR config, or committed from a stale build,
fails here, so it can be neither staged locally nor deployed.
"""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    failures = []
    for lecture in sorted((ROOT / 'lectures').glob('[0-9][0-9]-*')):
        meta = json.loads((lecture / 'lecture.json').read_text())
        if meta.get('status') == 'planned':
            continue
        source = lecture / 'slides.hr.qmd'
        deck = ROOT / 'output' / 'hr' / 'slides' / f'{lecture.name}.html'
        if source.is_file() and '{#attendance' not in source.read_text():
            failures.append(f'{lecture.name}: slides.hr.qmd has no "## Evidencija prisutnosti {{#attendance ...}}" slide')
        if not deck.is_file():
            failures.append(f'{lecture.name}: deck not built (just slides {lecture.name} hr)')
            continue
        html = deck.read_text(errors='ignore')
        if 'id="attendance"' not in html:
            failures.append(f'{lecture.name}: built deck has no attendance slide')
        if 'qr-corner' not in html:
            failures.append(f'{lecture.name}: built deck lacks the corner QR; rebuild: just slides {lecture.name} hr')
    if failures:
        print('Attendance QR check failed:\n  ' + '\n  '.join(failures), file=sys.stderr)
        raise SystemExit(1)
    print('Attendance QR check: all published HR decks OK.')


if __name__ == '__main__':
    main()
