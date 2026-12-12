#!/usr/bin/env python3
"""Renders a reference sheet written in markdown (a title, paragraphs, and pipe tables) to HTML and to PDF
with headless Chrome.

usage: build_companion.py IN.md OUT_BASENAME [MARGIN] [LINE_HEIGHT] [FONT_PT] [FOOTER_LABEL]

OUT_BASENAME is relative to the sheets folder beside tools/ (for example sm6_ppbe_instance_v1); the folder
is sheets/ (or crosswalk/ where that exists), or the directory named in SHEETS_DIR.
MARGIN is a CSS page margin ("0.4in 0.4in 0.45in"). FOOTER_LABEL adds "LABEL, page N of M" at the foot.
Set CHROME_BIN to the browser binary if it is not at the default macOS location."""
import html, os, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
R = os.environ.get('SHEETS_DIR') or next((os.path.join(ROOT, d) for d in ('sheets', 'crosswalk')
                                         if os.path.isdir(os.path.join(ROOT, d))), os.path.join(ROOT, 'sheets'))
src, base = sys.argv[1], sys.argv[2]
MARGIN = sys.argv[3] if len(sys.argv) > 3 else None
LH = sys.argv[4] if len(sys.argv) > 4 else None
FS = sys.argv[5] if len(sys.argv) > 5 else None
FOOT = sys.argv[6] if len(sys.argv) > 6 else None
md = open(src, encoding='utf-8').read()

NB = ' '
MONTHS = r'Jan\.|Feb\.|Mar\.|Apr\.|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.'


def inline(s):
    s = html.escape(s, quote=False)
    # keep a citation label with its number, and a month with its day
    s = re.sub(r'\b(pp?\.|paras?\.|encl\.|P\.L\.|Vols?\.|chs?\.) (?=[\w(])', lambda m: m.group(1) + NB, s)
    s = re.sub(r'\b(H\.R\.|S\.|H\.Rept\.|S\.Rept\.) (?=\d)', lambda m: m.group(1) + NB, s)
    s = re.sub(r'(\d) U\.S\.C\. (?=\d)', lambda m: m.group(1) + NB + 'U.S.C.' + NB, s)
    s = re.sub(r'\b(' + MONTHS + r') (?=\d)', lambda m: m.group(1) + NB, s)
    # never break a designator at its hyphen, slash, or between its parenthesized parts
    s = re.sub(r'(?<![\w>&;-])((?:[A-Z]{1,5}|\d[\w.]*)(?:[-–/]\w[\w.]*)+)(?![\w-])', r'<span class="nw">\1</span>', s)
    s = re.sub(r'(?<![\w>])(§?\d+\w*(?:\([A-Za-z0-9]+\)){2,})', r'<span class="nw">\1</span>', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'\[(\d{1,2})\]', r'<span class="fn">[\1]</span>', s)
    return s


WID = {'money': [30, 15, 24, 31], 'buys': [20, 80], 'oversight': [31, 24, 14, 31]}


def table(rows):
    hdr = [c.strip() for c in rows[0].strip('|').split('|')]
    body = [[c.strip() for c in r.strip('|').split('|')] for r in rows[2:]]
    key = 'money' if hdr[0].startswith('Fund account') else ('buys' if hdr[0].startswith('What the') else 'oversight')
    w = WID[key]
    if hdr[0].startswith('Oversight attached'): w = [23, 19, 15, 43]
    if hdr[0].startswith('Fund account'): w = [27, 14, 27, 32]
    if len(hdr) == 3: w = [13, 43.5, 43.5]
    elif len(hdr) == 2 and not hdr[0].startswith('What the'): w = [78, 22]
    elif len(hdr) == 1: w = [100]
    if hdr[0] == '#': w = [2.2, 33.8, 12, 18, 16, 18]
    if hdr[0] == '#' and len(hdr) == 5: w = [2.2, 33.8, 13, 31, 20]
    if hdr[0] == 'Topic': w = [8, 30, 28, 34]
    if hdr[0] == 'Term': w = [14, 40, 22, 24]
    if hdr[0] == 'Term used': w = [10, 31, 45, 14]
    if hdr[0] == 'Phase': w = [9.5, 28, 37.5, 25]
    if hdr[0] == 'Phase' and hdr[1].startswith('What the governing'): w = [8.5, 19.5, 50, 22]
    if hdr[0] == 'Step' and len(hdr) == 5: w = [3.5, 31, 12.5, 28, 25]
    if hdr[0] == 'Step' and len(hdr) == 4: w = [9.5, 36.5, 40, 14]
    if hdr[0] == 'Action' and len(hdr) == 6: w = [14, 12, 13, 13, 13, 35]
    if hdr[0] == '#' and len(hdr) == 7: w = [2.2, 7.3, 14, 22.5, 27, 9, 18]
    if hdr[0] == '#' and len(hdr) == 6 and hdr[1].startswith('Approved'): w = [2.2, 17, 9, 9, 9, 53.8]
    if hdr[0].startswith('Appropriation line'): w = [60, 14, 26]
    if hdr[0].startswith('Funding box'): w = [24, 76]
    cg = '<colgroup>' + ''.join(f'<col style="width:{x}%">' for x in w) + '</colgroup>'
    h = '<table>' + cg + '<thead><tr>' + ''.join(f'<th>{inline(c)}</th>' for c in hdr) + '</tr></thead><tbody>'
    for b in body:
        h += '<tr>' + ''.join(f'<td>{inline(c)}</td>' for c in b) + '</tr>'
    return h + '</tbody></table>'


lines = md.split('\n'); out = []; i = 0
while i < len(lines):
    l = lines[i]
    if l.startswith('# '):
        out.append(f'<h1>{inline(l[2:])}</h1>'); i += 1; continue
    if l.startswith('|'):
        j = i
        while j < len(lines) and lines[j].startswith('|'): j += 1
        out.append(table(lines[i:j])); i = j; continue
    if l.strip() == '':
        i += 1; continue
    out.append(('<p class="srcs">' if l.startswith('**Sources.**') else '<p>') + f'{inline(l)}</p>'); i += 1
body = '\n'.join(out)
body = re.sub(r'<p>((?:Companion to the crosswalk, a|Reference sheet, a|A|v\d\.\d, a)s of [^\n]+?)</p>\s*<p>(Prepared in a personal capacity[^\n]+?)</p>',
              r'<div class="meta">\1 &nbsp;·&nbsp; \2</div>', body)
css = '''
@page { size: letter; margin: 0.18in 0.28in; }
body { font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; font-size: 10pt; line-height: 1.0; color: #111; margin: 0; }
h1 { font-size: 12.5pt; margin: 0 0 1px 0; }
.meta { font-size: 10pt; color: #333; margin: 0 0 3px 0; padding-bottom: 2px; border-bottom: 1px solid #999; }
p { margin: 0 0 2px 0; }
table { border-collapse: collapse; width: 100%; font-size: 10pt; margin: 1px 0 2px 0; }
th, td { border-bottom: 0.5px solid #bbb; padding: 0 2.5px; vertical-align: top; text-align: left; }
th:first-child, td:first-child { padding-left: 0; }
th { font-weight: 600; border-bottom: 1px solid #555; }
td + td, th + th { border-left: 0.5px solid #ccc; }
.fn { font-size: 10pt; color: #444; }
.nw { white-space: nowrap; }
.srcs { font-size: 0.86em; line-height: 1.06; color: #222; margin-top: 3px; }
.srcs .fn { font-size: 1em; }
'''
if MARGIN: css = re.sub(r'@page \{ size: letter; margin: [^;]+; \}', f'@page {{ size: letter; margin: {MARGIN}; }}', css)
if LH: css = re.sub(r'line-height: [0-9.]+;', f'line-height: {LH};', css)
if FS: css = re.sub(r'font-size: 10pt;', f'font-size: {FS}pt;', css)
css += '\ntr { break-inside: avoid; }\n'
if FOOT:
    css = css.replace('@page {', '@page { @bottom-center { content: "' + FOOT.replace('"', '') +
                      ', page " counter(page) " of " counter(pages); font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; '
                      'font-size: 7.5pt; color: #555; } ', 1)
TITLE = html.escape(next((l[2:] for l in md.split('\n') if l.startswith('# ')), 'Reference sheet'))
doc = f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{TITLE}</title><style>{css}</style></head><body>{body}</body></html>'
htmlp = f'{R}/{base}.html'; pdf = f'{R}/{base}.pdf'
open(htmlp, 'w', encoding='utf-8').write(doc)
CH = os.environ.get('CHROME_BIN', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
prof = tempfile.mkdtemp(prefix='print-profile-')
if os.path.exists(pdf): os.remove(pdf)
proc = subprocess.Popen([CH, '--headless=new', '--disable-gpu', '--no-sandbox', f'--user-data-dir={prof}', '--no-pdf-header-footer',
                         '--timeout=20000', f'--print-to-pdf={pdf}', f'file://{htmlp}'],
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
