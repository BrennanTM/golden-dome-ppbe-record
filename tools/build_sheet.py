#!/usr/bin/env python3
"""Renders one sheet of the record from markdown to HTML and PDF, in the set's single style.

usage: build_sheet.py IN.md OUT_BASENAME [FOOTER_LABEL]

The markdown is a "# Title", a "## Deck", a byline paragraph beginning "As of", then paragraphs and pipe
tables. A paragraph that opens with a bold lead-in is set as a section; the paragraph beginning
"**Sources.**" becomes the source block. OUT_BASENAME is relative to the sheets folder (see
sheet_style.sheets_dir). FOOTER_LABEL, for a sheet longer than a page, prints "LABEL, page N of M".
Set CHROME_BIN to the browser binary if it is not at the default macOS location."""
import html, os, re, shutil, subprocess, sys, tempfile, time

import sheet_style as S

src, base = sys.argv[1], sys.argv[2]
FOOT = sys.argv[3] if len(sys.argv) > 3 else None
md = open(src, encoding='utf-8').read()


def inline(s, sources=False):
    s = S.keep_together(S.typo(html.escape(s, quote=False)))
    if sources:     # in the source block a marker stays with the first word of its entry
        s = re.sub(r'(\[\d{1,2}\]) ', lambda m: m.group(1) + S.NB, s)
    else:           # in text a marker stays with the words it cites
        s = re.sub(r' (?=\[\d{1,2}\])', S.NB, s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'((?:\[\d{1,2}\])+)', r'<span class="src">\1</span>', s)
    return s


# Column widths (percent), keyed on a table's header row.
def widths(hdr):
    n = len(hdr)
    if hdr[0] == 'Phase' and hdr[1].startswith('What the governing'): return [8.5, 26, 44.5, 21]
    if hdr[0] == 'Phase': return [9.5, 28, 37.5, 25]
    if hdr[0] == 'Step' and n == 3: return [13, 40, 47]
    if hdr[0] == 'Term used': return [13, 40, 47]
    if hdr[0] == 'Term': return [15, 42, 21, 22]
    if hdr[0] == '#' and n == 5: return [2.6, 31.4, 17.5, 30, 18.5]
    if hdr[0] == '#' and n == 6: return [2.6, 17, 9, 10.5, 10.5, 50.4]
    if hdr[0].startswith('Appropriation line'): return [63, 11, 26]
    return [100.0 / n] * n


NUM = re.compile(r'^−?[\d,]+(?:\.\d+)?$')
KEYED = ('Phase', 'Step', 'Term', 'Term used')


def table(rows):
    hdr = [c.strip() for c in rows[0].strip('|').split('|')]
    body = [[c.strip() for c in r.strip('|').split('|')] for r in rows[2:]]
    w = widths(hdr)
    numeric = [all(NUM.match(r[k]) for r in body if k < len(r) and r[k]) and any(r[k] for r in body if k < len(r))
               for k in range(len(hdr))]
    cg = '<colgroup>' + ''.join(f'<col style="width:{x:.2f}%">' for x in w) + '</colgroup>'
    h = '<table>' + cg + '<thead><tr>' + ''.join(
        f'<th{" class=num" if numeric[k] else ""}>{inline(c)}</th>' for k, c in enumerate(hdr)) + '</tr></thead><tbody>'
    for b in body:
        cells = []
        for k, c in enumerate(b):
            cls = 'num' if numeric[k] else ('key' if k == 0 and hdr[0] in KEYED else '')
            cells.append(f'<td{" class=" + cls if cls else ""}>{inline(c)}</td>')
        h += '<tr>' + ''.join(cells) + '</tr>'
    return h + '</tbody></table>'


lines = md.split('\n'); out = []; i = 0
title = deck = ''
seen_byline = seen_lede = False
while i < len(lines):
    l = lines[i]
    if l.startswith('# '):
        title = l[2:].strip(); out.append(f'<h1>{inline(title)}</h1>'); i += 1; continue
    if l.startswith('## '):
        deck = l[3:].strip(); out.append(f'<div class="deck">{inline(deck)}</div>'); i += 1; continue
    if l.startswith('|'):
        j = i
        while j < len(lines) and lines[j].startswith('|'): j += 1
        out.append(table(lines[i:j])); i = j; continue
    if l.strip() == '':
        i += 1; continue
    if not seen_byline and l.startswith('As of '):
        seen_byline = True
        out.append('<div class="byline">' + inline(l.replace('. Prepared', ' · Prepared', 1)) + '</div>'); i += 1; continue
    if l.startswith('**Sources.**'):
        out.append('<div class="sources">' + inline(l, sources=True) + '</div>'); i += 1; continue
    if l.startswith('**'):
        out.append(f'<p class="sec">{inline(l)}</p>'); i += 1; continue
    if seen_byline and not seen_lede:
        seen_lede = True
        out.append(f'<p class="lede">{inline(l)}</p>'); i += 1; continue
    out.append(f'<p>{inline(l)}</p>'); i += 1
body = '\n'.join(out)

R = S.sheets_dir()
htmlp = os.path.join(R, base + '.html'); pdf = os.path.join(R, base + '.pdf')
css = S.font_face(htmlp) + '\n' + S.page_rule(FOOT) + S.BASE_CSS
TITLE = html.escape(title + (': ' + deck if deck else ''))
doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{TITLE}</title><style>\n{css}</style></head>'
       f'<body>\n{body}\n</body></html>')
open(htmlp, 'w', encoding='utf-8').write(doc)

CH = os.environ.get('CHROME_BIN', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
prof = tempfile.mkdtemp(prefix='print-profile-')
if os.path.exists(pdf): os.remove(pdf)
proc = subprocess.Popen([CH, '--headless=new', '--disable-gpu', '--no-sandbox', f'--user-data-dir={prof}', '--no-pdf-header-footer',
                         '--allow-file-access-from-files', '--timeout=20000', f'--print-to-pdf={pdf}', f'file://{htmlp}'],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(60):
    time.sleep(1)
    if proc.poll() is not None: break
    if os.path.exists(pdf) and os.path.getsize(pdf) > 1000:
        time.sleep(2); break
try:
    proc.terminate(); proc.wait(timeout=10)
except Exception:
    pass
shutil.rmtree(prof, ignore_errors=True)
if os.path.exists(pdf):
    info = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
    print(info.split('Pages:')[1].split('\n')[0].strip() if 'Pages:' in info else 'printed')
else:
    print('NO PDF')
