"""The one visual style shared by every sheet of the record: typeface, colors, title block, tables,
citation markers, and the source block. Imported by build_sheet.py and build_ppbe_calendar.py; the
hand-built money page carries the same rules inline."""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))

INK, MUTED, HEAD = '#1b1b1b', '#565c65', '#162e51'
RULE, RULE_STRONG, SHADE, SOFT_INK = '#aeb3b9', '#71767a', '#f0f0f0', '#3d4551'
FAMILY = '"Public Sans", "Helvetica Neue", Arial, sans-serif'

TEXT_PT = 8.05        # tables and running text
LEADING = 1.1
BYLINE_PT = 7.8
SOURCES_PT = 6.7
MARGIN = '0.32in 0.42in 0.25in'            # a one-page sheet
MARGIN_PAGED = '0.32in 0.42in 0.5in'       # a longer sheet: the same frame, with room for the page-number foot


def sheets_dir():
    """sheets/ beside tools/, or crosswalk/ where that exists, or the directory named in SHEETS_DIR."""
    return os.environ.get('SHEETS_DIR') or next(
        (os.path.join(ROOT, d) for d in ('sheets', 'crosswalk') if os.path.isdir(os.path.join(ROOT, d))),
        os.path.join(ROOT, 'sheets'))


def font_face(html_path):
    """@font-face rules for the bundled Public Sans, addressed relative to the HTML file."""
    rel = os.path.relpath(os.path.join(HERE, 'fonts'), os.path.dirname(os.path.abspath(html_path))).replace(os.sep, '/')
    faces = (('Regular', 400, 'normal'), ('Italic', 400, 'italic'), ('SemiBold', 600, 'normal'), ('Bold', 700, 'normal'))
    return '\n'.join(f'@font-face {{ font-family: "Public Sans"; src: url("{rel}/PublicSans-{name}.ttf"); '
                     f'font-weight: {weight}; font-style: {style}; }}' for name, weight, style in faces)


def page_rule(footer=None):
    """The @page rule. A footer label adds "LABEL, page N of M", set high in the bottom margin so that
    it clears the strip at the paper's edge that many printers cannot reach."""
    if not footer:
        return f'@page {{ size: letter; margin: {MARGIN}; }}'
    return ('@page { size: letter; margin: ' + MARGIN_PAGED + '; @bottom-center { content: "' + footer.replace('"', '') +
            ', page " counter(page) " of " counter(pages); vertical-align: top; padding-top: 0.07in; font-family: ' + FAMILY +
            '; font-size: 7pt; color: ' + MUTED + '; } }')


NB = ' '
_MONTHS = r'Jan\.|Feb\.|Mar\.|Apr\.|May|June|July|Aug\.|Sept\.|Oct\.|Nov\.|Dec\.'
_TYPES = (r'DoDD|DoDI|DoWI|CJCSI|CJCSM|OPNAVINST|SECNAVINST|OPNAVSTAFFINST|DTM|E\.O\.|Executive Order|TAFS|PE|LI|SF|DD|FR|BA|'
          r'Part|Table|Gates?|Exhibits?|CRS|FY')
_LABELS = r'lines?|footnotes?|rows?|steps?|period|section|paragraphs?|items?'


def typo(s):
    """Typographic quotation marks and apostrophes for one block of text (a cell, a paragraph, a label).
    Double quotation marks alternate open and close within the block; a single mark opens only after a
    space or an opening mark and before a letter, and is otherwise an apostrophe or a closing mark."""
    out = []
    opened = False
    n = len(s)
    for i, ch in enumerate(s):
        if ch == '"':
            out.append('”' if opened else '“')
            opened = not opened
        elif ch == "'":
            prev = s[i - 1] if i else ' '
            nxt = s[i + 1] if i + 1 < n else ' '
            out.append('‘' if (prev.isspace() or prev in '([{"“/') and nxt.isalpha() else '’')
        else:
            out.append(ch)
    return ''.join(out)


def keep_together(s):
    """On HTML-escaped text: keep a citation label with its number, a document type with its number, a
    section with its law, and a month with its day; and never break a designator (P-40, 119-60,
    §20003(b)(5)) at its hyphen, slash, or parentheses."""
    s = re.sub(r'\b(pp?\.|paras?\.|encls?\.|P\.L\.|Vols?\.|chs?\.|div\.) (?=[\w(])', lambda m: m.group(1) + NB, s)
    s = re.sub(r'\b(H\.R\.|S\.|H\.Rept\.|S\.Rept\.) (?=\d)', lambda m: m.group(1) + NB, s)
    s = re.sub(r'(\d) U\.S\.C\. (?=\d)', lambda m: m.group(1) + NB + 'U.S.C.' + NB, s)
    s = re.sub(r'(\d) FR (?=\d)', lambda m: m.group(1) + NB + 'FR' + NB, s)
    s = re.sub(r'\b(' + _MONTHS + r') (?=\d)', lambda m: m.group(1) + NB, s)
    s = re.sub(r'\b(' + _TYPES + r') (?=[\dIVX(]|[A-Z]{1,2}\d)', lambda m: m.group(1) + NB, s)
    s = re.sub(r'\b(' + _LABELS + r') (?=\d|[A-Z]\d)', lambda m: m.group(1) + NB, s)
    s = re.sub(r'\bApp\. (?=[A-Z]\b)', 'App.' + NB, s)
    s = re.sub(r'\bPDF (?=pp?\.)', 'PDF' + NB, s)
    s = re.sub(r'(?<=[\dA-Z)]) (?=§)', NB, s)
    s = re.sub(r'(?<![\w>&;-])((?:[A-Z]{1,5}|\d[\w.]*)(?:[-–/]\w[\w.]*)+)(?![\w-])', r'<span class="nw">\1</span>', s)
    s = re.sub(r'(?<![\w>])(§?\d+\w*(?:\([A-Za-z0-9]+\)){2,})', r'<span class="nw">\1</span>', s)
    return s


BASE_CSS = f'''
:root {{ --ink: {INK}; --muted: {MUTED}; --head: {HEAD}; --rule: {RULE}; --rule-strong: {RULE_STRONG}; --shade: {SHADE}; }}
html, body {{ margin: 0; padding: 0; background: #fff; }}
body {{ font-family: {FAMILY}; font-size: {TEXT_PT}pt; line-height: {LEADING}; color: var(--ink); }}
p, td, th, li, .deck, .byline, .sources {{ text-wrap: pretty; }}
.src {{ font-size: 0.8em; color: var(--muted); white-space: nowrap; }}
.nw {{ white-space: nowrap; }}

/* Title block */
h1 {{ font-size: 15pt; line-height: 1.12; margin: 1px 0 0; color: var(--head); font-weight: 700; }}
.deck {{ font-size: 10.5pt; line-height: 1.22; margin: 0 0 3px; color: var(--ink); }}
.byline {{ font-size: {BYLINE_PT}pt; line-height: 1.22; color: var(--muted); padding-bottom: 4px; border-bottom: 2px solid var(--head); }}

/* Text */
p {{ margin: 0 0 3px; }}
p.lede {{ margin: 4px 0 3px; color: {SOFT_INK}; }}
p.sec {{ margin: 3px 0 3px; break-after: avoid; }}
p.sec > b:first-child, h2 {{ color: var(--head); font-weight: 700; }}
h2 {{ font-size: 10pt; margin: 8px 0 3px; break-after: avoid; }}

/* Tables */
table {{ border-collapse: collapse; width: 100%; margin: 3px 0 4px; }}
th, td {{ text-align: left; vertical-align: top; padding: 1.2px 5px 1.2px 4px; border-bottom: 0.75pt solid var(--rule); }}
thead th {{ font-weight: 600; background: var(--shade); border-bottom: 1px solid var(--rule-strong); padding-top: 2px; padding-bottom: 2px; }}
td.key {{ font-weight: 600; }}
td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; padding-right: 8px; }}
tr {{ break-inside: avoid; }}

/* Sources */
.sources {{ margin-top: 4px; padding-top: 3px; border-top: 1px solid var(--rule-strong); font-size: {SOURCES_PT}pt; line-height: 1.2; color: {SOFT_INK}; }}
table + .sources {{ margin-top: 8px; }}
.sources b:first-child {{ font-size: 7.6pt; color: var(--ink); margin-right: 3px; }}
.sources .src {{ font-size: 1em; color: inherit; }}
'''
