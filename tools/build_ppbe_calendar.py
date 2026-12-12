#!/usr/bin/env python3
"""Builds the PPBE calendar (two pages). Page 1: a fiscal-year chart with a budget-year band, four lanes of
dated events, and a panel of the Fund's apportionments and obligations. Page 2: the numbered legend, each
item with its source. Writes ppbe_calendar_v1.html into the sheets folder; print it with tools/print_page.py.
Each marker sits on the date its legend entry states, or at mid-month where the entry states only a month."""
import html, os, datetime as dt

import sheet_style as ST

ROOT = ST.ROOT
SHEETS = ST.sheets_dir()
OUT = os.path.join(SHEETS, 'ppbe', 'ppbe_calendar_v1.html') if os.path.isdir(os.path.join(SHEETS, 'ppbe')) \
    else os.path.join(SHEETS, 'ppbe_calendar_v1.html')

BLUE, ORANGE = '#2a78d6', '#eb6834'
LIMIT = '#3d4551'          # the apportioned amount: a dashed reference line, not a data series
BAND_EDGE = '#8fa3b8'
INK, MUTED, RULE, TINT, SOFT = ST.INK, ST.MUTED, '#c9cfd6', '#eef3f9', '#f6f7f9'
MONTHS = ['Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep']
FONT = 'Public Sans, Helvetica Neue, Arial, sans-serif'
ABBR = {1: 'Jan.', 2: 'Feb.', 3: 'Mar.', 4: 'Apr.', 5: 'May', 6: 'June', 7: 'July', 8: 'Aug.', 9: 'Sept.', 10: 'Oct.', 11: 'Nov.', 12: 'Dec.'}


def pos(month, day=1):
    """Calendar month and day -> position on the fiscal-year axis (0 = Oct. 1, 12 = Sept. 30)."""
    return (month - 10) % 12 + (day - 1) / 31.0


def esc(s):
    return ST.typo(html.escape(s, quote=False))


def fmt(d):
    return (d.strftime('%b. %-d, %Y').replace('May.', 'May').replace('Jun.', 'June')
            .replace('Jul.', 'July').replace('Sep.', 'Sept.'))


# P.L. 119-60 section 1812(a): not later than 180 days after enactment (Dec. 18, 2025) and every 180 days
# thereafter until Sept. 30, 2027.
D0 = dt.date(2025, 12, 18)
B1812 = [D0 + dt.timedelta(days=180 * k) for k in (1, 2, 3, 4) if D0 + dt.timedelta(days=180 * k) <= dt.date(2027, 9, 30)]

LANES = [['Statute', 'and OMB'], ['OSD and', 'Joint Staff'], ['Department', 'of the Navy'],
         ['Golden Dome', 'Fund: FY2026', 'as it happened']]

# (lane, [(position, chart label or None), ...], kind, legend text, source)
# kind: fixed | relative | typical | actual | band | note.  Items are numbered in this order.
E = [
    (0, [(pos(10, 1), 'FY begins')], 'fixed',
     'Oct. 1: the fiscal year begins. If no appropriations act is signed by then, "Congress may pass a Continuing '
     'Resolution" (FMR). FY2027 appropriations run under one through Mar. 19, 2027 (H.R. 1520, signed Dec. 12, 2026).',
     '31 U.S.C. 1102; A-11 §10.5; FMR Vol. 3 §2.2.4'),
    (0, [(pos(2, 2), "President's budget")], 'fixed',
     "Not later than the first Monday in February (the window opens the first Monday in January): the President's "
     'budget; the National Security Strategy is transmitted the same day. The FY2027 budget materials are dated April 2026.',
     '31 U.S.C. 1105(a); 50 U.S.C. 3043(a)(2)'),
    (0, [(pos(2, 12), 'FYDP; unfunded lists')], 'relative',
     'Within 5 and 10 days of the budget: the Future Years Defense Program (FYDP); the unfunded priorities lists, the Missile Defense Agency\'s among '
     'them. 10 U.S.C. 153(c)(1) also sets 25 days for a report of the Chairman of the Joint Chiefs of Staff on combatant command requirements; the Code notes '
     'that this reporting requirement terminated Dec. 31, 2021.',
     '10 U.S.C. 221(a), 222a(a), 5513; 10 U.S.C. 153(c)(1) and note (P.L. 114-328 §1061)'),
    (0, [(pos(6, 15), 'A-11 issued')], 'typical',
     'Typically June, per the A-11 timetable ("The actual timing may vary from the plan"): OMB issues Circular A-11; '
     'agency budget submissions follow in September ("OMB provides specific deadlines for this activity"). The edition '
     'this record cites was issued Nov. 6, 2026.',
     'A-11 §10.5 (PDF pp. 40–41); Transmittal Memorandum No. 100'),
    (0, [(pos(7, 15), 'Mid-Session Review')], 'fixed',
     "Before July 16: the Mid-Session Review of the President's budget.",
     '31 U.S.C. 1106(a); A-11 §10.6'),
    (0, [(pos(8, 21), 'Requests due')], 'fixed',
     'Aug. 1, 8, and 21 (A-11): the apportionment system opens; submissions begin; first requests for the coming year '
     "are due Aug. 21 or within 10 days of enactment. The statute's terms: 40 days before the fiscal year or 15 days "
     'after enactment.',
     'A-11 §§120.23–120.24; 31 U.S.C. 1513(b)(1)'),
    (0, [(pos(9, 10), 'OMB apportions')], 'fixed',
     "Sept. 10 (A-11), or 30 days after enactment: OMB apportions. The statute's terms: 20 days before the fiscal "
     'year or 30 days after enactment.',
     'A-11 §§10.5, 120.40; 31 U.S.C. 1513(b)(2)'),
    (0, [(pos(9, 30), 'FY ends')], 'fixed',
     'Sept. 30: the fiscal year ends; balances cancel on Sept. 30 of the fifth fiscal year after the period of '
     'availability ends.',
     '31 U.S.C. 1552(a); FMR Vol. 3 §12.1.2; A-11 §10.5'),
    (0, [], 'band',
     "Recurring: SF 133 each quarter and at the end of November, July, and August through Treasury's reporting system (GTAS); DD 1415 submissions "
     '"by the 5th workday of the month"; DD 1416 quarterly for Procurement and RDT&E; apportionment review at least '
     'four times a year.',
     'A-11 §130.2(a), (e); FMR Vol. 3 §§6.2.1, 6.4.2 (DoW Components); 31 U.S.C. 1512(d)'),
    (1, [(pos(1, 15), 'NDS')], 'fixed',
     'January, every four years: the National Defense Strategy (the unclassified 2026 strategy is dated January 2026).',
     '10 U.S.C. 113(g)(1)(A)'),
    (1, [(pos(2, 15), 'DPG')], 'fixed',
     'February: the Defense Planning Guidance "shall be produced in February each year." The Commission on PPBE Reform '
     'reported concerns that it "is often delivered too late" and noted that the guidance for the FY2025 budget '
     '"was produced on time in February 2023."',
     '10 U.S.C. 113(g)(2)(B); Commission on PPBE Reform, Final Report (March 2024), p. 177'),
    (1, [(pos(3, 20), 'IAMD priority list')], 'fixed',
     'By Mar. 20: the Joint Staff\'s J-8 delivers the Joint Requirements Oversight Council (JROC)-validated Integrated Air and Missile Defense Portfolio Priority List "to inform '
     '... initial Program Objective Memorandum build" (instruction of Mar. 20, 2024, issued before the Joint Force '
     'Requirements Process).',
     'CJCSI 3295.01B, encl. A, p. A-2'),
    (1, [], 'note',
     'Months not stated: combatant command "mid-year assessments" of execution-year funding; the Chairman\'s Program '
     'Recommendation, submitted before Component POMs.',
     'CJCSI 8501.01C, pp. A-2, A-4, B-2'),
    (1, [(pos(8, 20), 'POM and BES')], 'typical',
     'Typically summer for the program objective memorandum (POM) and August–September for the budget estimate submission (BES). CJCSI 8501.01C has the two "submitted to OSD at the same '
     'time"; the Commission describes the BES as following the POM by about 30 days.',
     'CJCSI 8501.01C, p. B-2; Commission report, pp. 187, 313'),
    (1, [(pos(10, 15), 'Program and budget review'), (pos(9, 15), None)], 'typical',
     "Typically September–December: the program review by Cost Assessment and Program Evaluation (CAPE) and the budget review by the Comptroller (OUSD(C)) and OMB run concurrently; "
     'programmatic decisions "early November," budgetary decisions "late November or early December"; final '
     'submission to OMB in December.',
     'CJCSI 8501.01C, pp. B-2, B-3 (sequence); Commission report, p. 190; CRS R47178, p. 7 (months)'),
    (1, [(pos(4, 4), 'DD 1414 base due')], 'relative',
     'Within 60 days of the appropriations act: the DD 1414 base to the congressional defense committees (FY2026 act '
     'signed Feb. 3, 2026; the FY2026 DD 1414 was transmitted Mar. 4, 2026). The pre-2026 FMR had Components send '
     'inputs to OUSD(C) within 30 days; the FMR crosswalk finds no line for that rule in the September 2026 edition.',
     'P.L. 119-75 div. A §8007(a); FY2026 DD 1414; FMR crosswalk, former Vol. 3 ch. 6 para. 3.2'),
    (1, [(pos(B1812[0].month, B1812[0].day), '§1812 briefing due')], 'relative',
     'Not later than 180 days after Dec. 18, 2025 and every 180 days after, until Sept. 30, 2027: briefings on the '
     'joint requirements reform (by count: ' + '; '.join(fmt(d) for d in B1812) + ').',
     'P.L. 119-60 §1812(a)'),
    (1, [], 'note',
     'Annual, month not stated: the JROC ranks joint operational problems; the Requirements and Resourcing Alignment Board (RRAB) aligns resources during program '
     'and budget review; the Capability Gap Assessment is "an iterative annual process."',
     'CJCSM 5123.01A, pp. A-1, A-19'),
    (2, [(pos(2, 2), 'Shipbuilding plan')], 'relative',
     "With the defense budget materials: the 30-year naval vessel construction plan with the Chief of Naval Operations' (CNO) and the Commandant of the Marine Corps' "
     '"unaltered assessment" (the FY2027 plan is dated May 2026).',
     '10 U.S.C. 231(a); Shipbuilding Plan (May 2026), p. 5'),
    (2, [(pos(2, 12), 'CNO unfunded list')], 'relative',
     "Within 10 days of the budget: the CNO's unfunded priorities, each with line item or program element and FYDP "
     'effect (no FY2027 list was found on navy.mil).',
     '10 U.S.C. 222a(a)–(c)'),
    (2, [(pos(4, 15), 'Justification books')], 'actual',
     'April 2026: the Department of the Navy justification books, dated April 2026 (the P-40 for Standard Missile; the '
     'R-2 for PE 0604366N).',
     'Navy FY2027 Weapons Procurement, Navy justification book, PDF p. 147; Navy FY2027 RDT&E, Navy justification book, vol. 3, PDF p. 709'),
    (2, [(pos(5, 17), 'Posture hearings')], 'actual',
     'May 14–21, 2026: Navy posture statements and hearings (House and Senate Armed Services, House Seapower, and Senate Defense Appropriations); none of the seven '
     'Department of the Navy witness statements retrieved or the May 19 Senate Armed Services transcript contains "Golden Dome" (other '
     'transcripts not retrieved).',
     'statements and transcript, May 14, 19, 20, and 21, 2026'),
    (2, [], 'note',
     'No date in the record: before award of a Standard Missile multiyear contract, the §8010(c) certification and, '
     'where §8010(a) applies, a 30-day notification. The P-40 says the multiyear procurement "begins in FY 2026"; a '
     'Department release of Oct. 1, 2026 (FY2027) announces a Navy award of $24.4 billion for SM-6 production.',
     'P.L. 119-75 div. A §8010(a), (c); Navy FY2027 Weapons Procurement, Navy justification book, PDF p. 147; DoW release, Oct. 1, 2026'),
    (2, [], 'band',
     "Order fixed, months not stated: the Service Chiefs' integrated Naval Planning brief closes planning; the Navy and "
     'Marine Corps develop proposed programs; the Assistant Secretary of the Navy (Financial Management and Comptroller) leads two integration meetings, the first "at least 45 days '
     'prior to delivery of the program to D,CAPE"; budget submitting offices submit budget estimates and the Office of Budget (FMB) reviews '
     'them; after the mid-year review, omnibus reprogramming inputs go to OSD.',
     'SECNAVINST 7000.30 (Aug. 26, 2021), para. 3.a; encl. (3)'),
    (2, [], 'note',
     'No fixed date: a battle force ship assessment and requirement within 180 days of a "covered event" (the May 2026 '
     'plan says an update "will be released in the coming months").',
     '10 U.S.C. 8695(a); Shipbuilding Plan (May 2026), p. 19'),
    (2, [], 'note',
     'Order fixed, months not stated: Board review of issues with resourcing impact "no later than the beginning of '
     'Phase II of the next POM process"; Gate 6 Sufficiency reviews annually, Gate 7 at least every five years.',
     'OPNAVINST 5420.117A, para. 4.e; SECNAVINST 5000.2G, encl. (16), para. 6.e'),
    (3, [(-0.33, 'Before FY2026')], 'actual',
     'July 4, 2025: P.L. 119-21 enacted. Aug. 28 and Sept. 16, 2025: FY2025 apportionments of 5,600.0, then 8,150.0, '
     'nearly all of it apportioned for FY2026.',
     'P.L. 119-21 §20003; apportionments sheet, rows 1–2'),
    (3, [(-0.03, 'Initial apportionment')], 'actual',
     'Sept. 30, 2025: the FY2026 initial apportionment, 8,150.0 (176.0 for FY2026 use; 7,974.0 "Apportioned in FY '
     '2027"). October 2025: initial spend plan to Congress.',
     'apportionments sheet, row 3; allocation plan, letters of May 4, 2026 (PDF pp. 1–4)'),
    (3, [(pos(10, 31), None), (pos(12, 19), 'Three reapportionments')], 'actual',
     "Oct. 31, Dec. 19, and Dec. 23, 2025: reapportionments; Dec. 19 added 344.0 for the Missile Defense Agency's range safety ship "
     '(§20003(b)(5)) and Dec. 23 withdrew it.',
     'apportionments sheet, rows 4–6; footnotes B4, B6'),
    (3, [(pos(2, 6), None), (pos(2, 27), 'Realignments')], 'actual',
     'Feb. 6 and Feb. 27, 2026: reapportionments whose footnotes record realignments, bringing the Fund to 12,102.5, '
     'then 20,102.5, all of it for FY2026 use; February spend-plan update.',
     'apportionments sheet, rows 7–8; allocation plan, letters of May 4, 2026'),
    (3, [(pos(4, 1), 'Reapportionment')], 'actual',
     'Apr. 1, 2026: reapportionment, 21,112.5. Apr. 3: third spend-plan update transmitted. Apr. 27: Senate Armed Services Strategic '
     'Forces hearing.',
     'apportionments sheet, row 9; allocation plan, letters of May 4, 2026; transcript'),
    (3, [(pos(5, 4), 'Allocation plan')], 'actual',
     'May 4–7, 2026: the FY 2026 Mandatory Funding Allocation Plan (letters dated May 4; PDF created May 7) and Dash 1 '
     'workbook (modified May 5) released at comptroller.war.gov; ten of twelve §20003 narratives read "available at a '
     'higher classification," an eleventh in part.',
     'allocation plan, letters (PDF pp. 1–4) and pp. 19–20; workbook properties'),
    (3, [(pos(6, 10), 'Senate committee vote'), (pos(7, 22), 'House passage')], 'actual',
     'June 10, 2026: Senate Armed Services Committee vote on S. 4784 (reported June 15); its §1534 would amend the '
     "§1652 Golden Dome report, and its §§1533 and 1537 concern the space-based missile defense analysis and GAO's "
     'missile defense reviews. July 22: the House passed H.R. 8800. The negotiated text, H.R. 11244, was introduced '
     'Dec. 8, 2026, in FY2027.',
     'S.Rept. 119-127; S. 4784; H.R. 8800; H.R. 11244'),
    (3, [(pos(8, 19), 'Latest reapportionment')], 'actual',
     'Aug. 19, 2026: the latest reapportionment, 21,082.9.',
     'apportionments sheet, row 10'),
    (3, [(pos(9, 30), 'Year-end')], 'actual',
     'Sept. 29, 2026: Senate Armed Services Strategic Forces hearing. Sept. 30: year-end, 21,061.4 obligated of 21,084.0 and 6,989.2 '
     'outlaid (certified Nov. 16, 2026). No FY2027 apportionment for the Fund was posted as of Dec. 12, 2026.',
     'USAspending.gov, FY2026 period 12; OMB SF 133; OMB apportionment listing; transcript'),
    (3, [], 'note',
     'Recurring for the Fund: the §1652 annual report with each budget from FY2027 and quarterly briefings, the first '
     'due by Mar. 18, 2026; quarterly execution updates under the FY2026 explanatory statement.',
     'P.L. 119-60 §1652; explanatory statement, pp. 8–9'),
]
E = [(i + 1,) + e for i, e in enumerate(E)]
N_RECUR = next(e[0] for e in E if e[4].startswith('Recurring: SF 133'))
N_NAVSEQ = next(e[0] for e in E if e[4].startswith("Order fixed, months not stated: the Service"))
N_REVIEW = next(e[0] for e in E if e[4].startswith('Typically September'))

# Budget-year band (item A) and execution panel (item B)
LEGEND_A = ('Top band: the budget years in play during FY2026, placed by the numbered items. The two-year offset is the '
            'Commission\'s: the planning guidance "developed to guide the FY 2025 PB was produced on time in February '
            '2023." CRS: "in any given month, multiple phases of the PPBE process are occurring simultaneously for '
            'various fiscal year cycles."',
            'Commission report, p. 177; CRS R47178, p. 11')
LEGEND_B = ('Lower panel, $ billions: the amount apportioned for FY2026 use (line 6011 of each apportionment: 0.2 on '
            'Sept. 30, 2025; 12.1 on Feb. 6; 20.1 on Feb. 27; 21.1 on Apr. 1; 21.08 on Aug. 19, 2026) and cumulative '
            'obligations at each month\'s end (SF 133, line 2190: 0.17 at Mar. 31; 2.94 at May 31; 11.19 at June 30; '
            '19.18 at July 31; 21.06 at Sept. 30).',
            'OMB apportionments, Treasury account (TAFS) 097-2025/2029-3007; OMB SF 133, FY2026 (data updated Oct. 21, 2026)')
# line 6011 ("Lump Sum"), $ millions, by approval date
APPORT = [((9, 30, 2025), 176.0), ((10, 31, 2025), 188.0), ((12, 19, 2025), 513.4), ((12, 23, 2025), 169.4),
          ((2, 6, 2026), 12102.5), ((2, 27, 2026), 20102.5), ((4, 1, 2026), 21112.5), ((8, 19, 2026), 21082.9)]
# SF 133 line 2190, cumulative, $ millions, at month end (the report has no October column)
OBLIG = [((11, 30), 0.4), ((12, 31), 8.4), ((1, 31), 18.6), ((2, 28), 88.3), ((3, 31), 166.3), ((4, 30), 1327.2),
         ((5, 31), 2940.3), ((6, 30), 11186.3), ((7, 31), 19180.1), ((8, 31), 19974.1), ((9, 30), 21061.4)]

# ---------------------------------------------------------------- geometry (SVG units; 1 unit prints at about 0.55 pt)
W = 1000
X0, X1 = 128, 992
PRE = 0.55                      # width, in months, of the strip before Oct. 1
MW = (X1 - X0) / (12 + PRE)
F_LABEL, F_NUM, F_MONTH, F_LANE, F_BAND = 11.8, 11.8, 13.2, 12.4, 11.8
R_MARK = 10.2
ROW = 26


def x(p):
    return X0 + (p + PRE) * MW


def tw(s, size):
    """Rough text width in the sheet typeface."""
    w = 0.0
    for ch in s:
        if ch in "iljtf.,;:'()|! ":
            w += 0.29
        elif ch in 'mwMW':
            w += 0.84
        elif ch.isupper() or ch in '§&':
            w += 0.68
        elif ch.isdigit():
            w += 0.556
        else:
            w += 0.52
    return w * size * 1.07


def wrap(s, size, width):
    """Break text into lines no wider than width."""
    lines, cur = [], ''
    for word in s.split(' '):
        trial = (cur + ' ' + word).strip()
        if cur and tw(trial, size) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


out = []
A = out.append
# header: years and months
y = 13
A(f'<text x="{x(-PRE / 2):.1f}" y="{y}" font-size="{F_BAND}" fill="{MUTED}" text-anchor="middle">before</text>')
A(f'<text x="{x(1.5):.1f}" y="{y}" font-size="{F_BAND}" fill="{MUTED}" text-anchor="middle">2025</text>')
A(f'<text x="{x(7.5):.1f}" y="{y}" font-size="{F_BAND}" fill="{MUTED}" text-anchor="middle">2026</text>')
A(f'<line x1="{x(0.05):.1f}" y1="{y - 4}" x2="{x(1.2):.1f}" y2="{y - 4}" stroke="{RULE}" stroke-width="0.8"/>')
A(f'<line x1="{x(1.8):.1f}" y1="{y - 4}" x2="{x(2.95):.1f}" y2="{y - 4}" stroke="{RULE}" stroke-width="0.8"/>')
A(f'<line x1="{x(3.05):.1f}" y1="{y - 4}" x2="{x(7.2):.1f}" y2="{y - 4}" stroke="{RULE}" stroke-width="0.8"/>')
A(f'<line x1="{x(7.8):.1f}" y1="{y - 4}" x2="{x(11.95):.1f}" y2="{y - 4}" stroke="{RULE}" stroke-width="0.8"/>')
y = 30
A(f'<text x="{x(-PRE / 2):.1f}" y="{y}" font-size="{F_BAND}" fill="{MUTED}" text-anchor="middle">Oct. 1</text>')
for i, m in enumerate(MONTHS):
    A(f'<text x="{x(i + 0.5):.1f}" y="{y}" font-size="{F_MONTH}" fill="{INK}" text-anchor="middle" font-weight="600">{m}</text>')
TOP = 38

# budget-year band (item A)
BY = [('FY2026', 0.0, 12.0, 'in execution, Oct. 1, 2025 to Sept. 30, 2026'),
      ('FY2027', 0.0, 12.0, 'review to Dec. (typical); budget due first Monday in Feb., materials dated April 2026; then Congress'),
      ('FY2028', pos(2, 1), 12.0, 'planning guidance (Feb.); POM and estimates (to Sept., typical); review begins')]
by0 = TOP
BYP = 19
for i, (fy, a, b, txt) in enumerate(BY):
    yy = by0 + i * BYP
    A(f'<rect x="{x(a):.1f}" y="{yy}" width="{x(b) - x(a):.1f}" height="16" rx="2" fill="{BLUE}" fill-opacity="{0.20 - 0.04 * i:.2f}" stroke="{BAND_EDGE}" stroke-width="0.6"/>')
    A(f'<text x="{x(a) + 5:.1f}" y="{yy + 12}" font-size="{F_BAND}" fill="{INK}"><tspan font-weight="700">{fy}</tspan>  {esc(txt)}</text>')
A(f'<text x="{X0 - 8}" y="{by0 + 13}" font-size="{F_LANE}" fill="{INK}" text-anchor="end" font-weight="600">Budget year</text>')
A(f'<text x="{X0 - 8}" y="{by0 + 27}" font-size="{F_LANE}" fill="{INK}" text-anchor="end" font-weight="600">served</text>')
A(f'<circle cx="{X0 - 17}" cy="{by0 + 43}" r="{R_MARK - 1}" fill="#fff" stroke="{INK}" stroke-width="1.1"/>'
  f'<text x="{X0 - 17}" y="{by0 + 47.2}" font-size="{F_NUM}" fill="{INK}" text-anchor="middle" font-weight="700">A</text>')
LANE_TOP = by0 + 3 * BYP + 6

# lanes
ROWS = [3, 3, 2, 3]
NOTE_W = x(12) - x(0) - 34
NOTE_RECUR = wrap('Recurring: SF 133 quarterly and for Nov., July, Aug.; DD 1415 by the 5th workday; DD 1416 quarterly; '
                  'apportionment review four or more times a year', F_BAND, NOTE_W)
NOTE_NAVY = wrap('Order fixed, months not stated: (1) Naval Planning brief; (2) Navy and Marine Corps program proposals; '
                 '(3) two integration meetings, the first at least 45 days before the program goes to D,CAPE; '
                 '(4) budget estimates and FMB review; (5) mid-year review, then omnibus reprogramming inputs', F_BAND, NOTE_W)
NOTE_LINE = 13.6


def note_h(lines):
    return 5 + NOTE_LINE * len(lines)


EXTRA = [note_h(NOTE_RECUR) + 6, 6, note_h(NOTE_NAVY) + 6, 4]     # room under the marker rows for a note band
LH = [10 + ROWS[i] * ROW + EXTRA[i] for i in range(4)]
ly = [LANE_TOP + sum(LH[:i]) for i in range(5)]
for li, lane in enumerate(LANES):
    if li % 2 == 0:
        A(f'<rect x="{X0}" y="{ly[li]}" width="{X1 - X0}" height="{LH[li]}" fill="{TINT}"/>')
    mid = ly[li] + LH[li] / 2 - (len(lane) - 1) * 7
    for k, part in enumerate(lane):
        A(f'<text x="{X0 - 8}" y="{mid + k * 14.5 + 4:.1f}" font-size="{F_LANE}" fill="{INK}" text-anchor="end" font-weight="600">{esc(part)}</text>')
A(f'<rect x="{X0}" y="{LANE_TOP}" width="{PRE * MW:.1f}" height="{sum(LH)}" fill="{SOFT}"/>')
PANEL_TOP = ly[4] + 8
PANEL_H = 164
for i in range(13):
    A(f'<line x1="{x(i):.1f}" y1="{LANE_TOP}" x2="{x(i):.1f}" y2="{PANEL_TOP + PANEL_H}" stroke="{RULE}" stroke-width="{1.2 if i in (0, 12) else 0.6}"/>')
for li in range(1, 5):
    A(f'<line x1="{X0}" y1="{ly[li]}" x2="{X1}" y2="{ly[li]}" stroke="{RULE}" stroke-width="0.6"/>')


def numdot(cx, cy, n, kind, title=None):
    fill = {'fixed': BLUE, 'relative': '#ffffff', 'typical': '#ffffff', 'actual': ORANGE, 'band': '#ffffff', 'note': '#ffffff'}[kind]
    stroke = {'fixed': BLUE, 'relative': BLUE, 'typical': '#6b7685', 'actual': ORANGE, 'band': INK, 'note': INK}[kind]
    tcol = '#ffffff' if kind in ('fixed', 'actual') else {'relative': '#1c5fb0', 'typical': '#4d5764'}.get(kind, INK)
    dash = ' stroke-dasharray="2.6 1.9"' if kind == 'typical' else ''
    g = '<g>' + (f'<title>{esc(title)}</title>' if title else '')
    if kind == 'actual':   # square: shape, not color alone, separates what happened from the rules
        s = R_MARK * 1.86
        g += (f'<rect x="{cx - s / 2 - 1.6:.1f}" y="{cy - s / 2 - 1.6:.1f}" width="{s + 3.2:.1f}" height="{s + 3.2:.1f}" rx="3.4" fill="#fff"/>'
              f'<rect x="{cx - s / 2:.1f}" y="{cy - s / 2:.1f}" width="{s:.1f}" height="{s:.1f}" rx="2.4" fill="{fill}"/>')
    else:
        g += (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R_MARK + 1.6}" fill="#fff"/>'
              f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R_MARK}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{dash}/>')
    g += f'<text x="{cx:.1f}" y="{cy + 3.8:.1f}" font-size="{F_NUM}" fill="{tcol}" text-anchor="middle" font-weight="700">{n}</text></g>'
    A(g)


# note bands inside lanes: a tinted, outlined bar with a black-ringed number
def note_band(ytop, lines, n):
    h = note_h(lines)
    A(f'<rect x="{x(0):.1f}" y="{ytop:.1f}" width="{x(12) - x(0):.1f}" height="{h:.1f}" rx="2" fill="{BLUE}" fill-opacity="0.12" stroke="{BAND_EDGE}" stroke-width="0.6"/>')
    for k, line in enumerate(lines):
        A(f'<text x="{x(0) + 27:.1f}" y="{ytop + 12.4 + k * NOTE_LINE:.1f}" font-size="{F_BAND}" fill="{INK}">{esc(line)}</text>')
    numdot(x(0) + 13, ytop + h / 2, n, 'band')


note_band(ly[0] + 10 + ROWS[0] * ROW, NOTE_RECUR, N_RECUR)
note_band(ly[2] + 10 + ROWS[2] * ROW, NOTE_NAVY, N_NAVSEQ)
# program and budget review, Sept. to Dec. (drawn behind the two dashed markers)
REV_ROW = 2
yr = ly[1] + 10 + REV_ROW * ROW + ROW / 2 - 2
for a, b in ((0.0, 2.97), (11.0, 12.0)):
    A(f'<rect x="{x(a):.1f}" y="{yr - 8:.1f}" width="{x(b) - x(a):.1f}" height="16" rx="2" fill="{BLUE}" fill-opacity="0.12" stroke="{BAND_EDGE}" stroke-width="0.6"/>')

# markers: each label goes right of its marker unless that collides, then left; rows are filled first-fit
items = {0: [], 1: [], 2: [], 3: []}
for n, lane, pts, kind, legend, src in E:
    for p, label in pts:
        items[lane].append((x(p), n, kind, label, legend))
for lane, its in items.items():
    occ = [[] for _ in range(ROWS[lane])]     # per row: (lo, hi, item number, has label)
    fixed_row = {}
    for xx, n, kind, label, legend in sorted(its, key=lambda t: t[0]):
        w = tw(label, F_LABEL) + 5 if label else 0
        half = R_MARK + 2.5
        choices = []
        rows = [REV_ROW] if (lane == 1 and n == N_REVIEW) else range(ROWS[lane])
        sides = ('left', 'right') if xx > x(8.0) else ('right', 'left')
        for r in rows:
            for side in sides:
                lo, hi = (xx - half, xx + half + w) if side == 'right' else (xx - half - w, xx + half)
                if side == 'right' and hi > X1 - 1:
                    continue
                if side == 'left' and lo < X0 + 1 and label:
                    continue
                def clear(a, b, m, haslab):
                    if m == n and not haslab:      # an unlabeled marker of the same item: allow them to touch
                        return (xx + half + w if side == 'right' else xx + half) < a + half or xx - 6 > a + half
                    return hi < a - 3 or lo > b + 3
                if all(clear(*o) for o in occ[r]):
                    choices.append((r, side, lo, hi))
        if not choices:
            print('WARNING: no free slot for item', n, label)
            r, side, lo, hi = 0, 'right', xx - half, xx + half + w
        else:
            # keep markers of one item in one row where possible
            pref = [c for c in choices if c[0] == fixed_row.get(n, c[0])]
            r, side, lo, hi = (pref or choices)[0]
        fixed_row.setdefault(n, r)
        occ[r].append((lo, hi, n, bool(label)))
        cy = ly[lane] + 10 + r * ROW + ROW / 2 - 2
        numdot(xx, cy, n, kind, legend)
        if label:
            if side == 'right':
                A(f'<text x="{xx + half + 1:.1f}" y="{cy + 4:.1f}" font-size="{F_LABEL}" fill="{INK}">{esc(label)}</text>')
            else:
                A(f'<text x="{xx - half - 1:.1f}" y="{cy + 4:.1f}" font-size="{F_LABEL}" fill="{INK}" text-anchor="end">{esc(label)}</text>')

# execution panel (item B): one y-axis, $ billions
PT, PB = PANEL_TOP + 12, PANEL_TOP + PANEL_H - 6
YMAX = 22.0


def py(v):  # v in $ millions
    return PB - (v / 1000.0) / YMAX * (PB - PT)


A(f'<rect x="{X0}" y="{PANEL_TOP}" width="{PRE * MW:.1f}" height="{PANEL_H}" fill="{SOFT}"/>')
for v in (0, 5, 10, 15, 20):
    A(f'<line x1="{X0}" y1="{py(v * 1000):.1f}" x2="{X1}" y2="{py(v * 1000):.1f}" stroke="{RULE}" stroke-width="{1.0 if v == 0 else 0.6}"/>')
    A(f'<text x="{X0 - 8}" y="{py(v * 1000) + 3.8:.1f}" font-size="{F_BAND}" fill="{MUTED}" text-anchor="end">{v}</text>')
for k, part in enumerate(['The Fund in', 'FY2026,', '$ billions']):
    A(f'<text x="{X0 - 34}" y="{PANEL_TOP + 62 + k * 14.5:.1f}" font-size="{F_LANE}" fill="{INK}" text-anchor="end" font-weight="600">{part}</text>')
A(f'<circle cx="{X0 - 44}" cy="{PANEL_TOP + 112}" r="{R_MARK - 1}" fill="#fff" stroke="{INK}" stroke-width="1.1"/>'
  f'<text x="{X0 - 44}" y="{PANEL_TOP + 115.8}" font-size="{F_NUM}" fill="{INK}" text-anchor="middle" font-weight="700">B</text>')
# apportioned for FY2026 use: a dashed step line (the limit on obligations), told from the data line without color
pts = []
for (m, d, yr_), v in APPORT:
    p = -0.03 if (m, d, yr_) == (9, 30, 2025) else pos(m, d)
    if pts:
        pts.append((x(p), pts[-1][1]))
    pts.append((x(p), py(v)))
pts.append((x(12), pts[-1][1]))
A('<polyline points="' + ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts) + f'" fill="none" stroke="{LIMIT}" stroke-width="2" stroke-dasharray="7 4" stroke-linejoin="round"/>')
# cumulative obligations: a solid line with an open dot at each month's end
op = [(x(0), py(0))] + [(x(pos(m, d) + 1 / 31.0), py(v)) for (m, d), v in OBLIG]
A('<polyline points="' + ' '.join(f'{a:.1f},{b:.1f}' for a, b in op) + f'" fill="none" stroke="{ORANGE}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>')
for ((m, d), v), (a, b) in zip(OBLIG, op[1:]):
    A(f'<g><title>{ABBR[m]} {d}: {v:,.1f} obligated (cumulative, $ millions)</title>'
      f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4.2" fill="#fff" stroke="{ORANGE}" stroke-width="1.8"/></g>')
# direct labels (sparing); text in ink, never in the series color
def lab(xp, yp, s, anchor='start', weight='400'):
    A(f'<text x="{xp:.1f}" y="{yp:.1f}" font-size="{F_LABEL}" fill="{INK}" text-anchor="{anchor}" font-weight="{weight}">{esc(s)}</text>')
lab(x(0.12), py(176.0) - 9, '0.2 to 0.5 for FY2026 use until Feb. 6')
lab(x(pos(2, 6)) - 6, py(12102.5) + 4, '12.1 on Feb. 6', 'end')
lab(x(pos(2, 27)) - 6, py(20102.5) + 4, '20.1 on Feb. 27', 'end')
lab(x(pos(4, 1)) + 8, py(21112.5) - 7, 'Apportioned for FY2026 use: 21.1 on Apr. 1; 21.08 on Aug. 19', 'start', '600')
lab(x(pos(3, 31) + 0.03) - 3, py(166.3) - 9, '0.17, Mar. 31', 'end')
lab(x(pos(5, 31) + 0.03) - 8, py(2940.3) - 6, '2.9, May 31', 'end')
lab(x(pos(6, 30) + 0.03) - 9, py(11186.3) + 1, '11.2, June 30', 'end')
lab(x(pos(7, 31) + 0.03) - 10, py(19180.1) + 2, '19.2, July 31', 'end')
lab(x(12) - 5, py(13300.0), 'Obligated: 21.06 at Sept. 30', 'end', '600')

# key: every mark on the chart
ky = PANEL_TOP + PANEL_H + 18
kx = X0
KP = 19


def key_circle(cx, cy, kind):
    fill = {'fixed': BLUE, 'relative': '#fff', 'typical': '#fff', 'band': '#fff'}[kind]
    stroke = {'fixed': BLUE, 'relative': BLUE, 'typical': '#6b7685', 'band': INK}[kind]
    dash = ' stroke-dasharray="2.6 1.9"' if kind == 'typical' else ''
    A(f'<circle cx="{cx}" cy="{cy}" r="6.6" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{dash}/>')


def key_text(xp, cy, s):
    A(f'<text x="{xp}" y="{cy + 4.2}" font-size="{F_BAND}" fill="{INK}">{esc(s)}</text>')


key_circle(kx + 7, ky, 'fixed'); key_text(kx + 19, ky, 'date fixed by statute, circular, or instruction')
key_circle(kx + 300, ky, 'relative'); key_text(kx + 312, ky, 'fixed relative to another event')
key_circle(kx + 510, ky, 'typical'); key_text(kx + 522, ky, 'typical month, not fixed (OMB, Commission, or CRS)')
ky2 = ky + KP
A(f'<rect x="{kx + 0.5}" y="{ky2 - 6.5}" width="13" height="13" rx="2" fill="{ORANGE}"/>'); key_text(kx + 19, ky2, 'what happened in FY2026')
key_circle(kx + 300, ky2, 'band'); key_text(kx + 312, ky2, 'recurring or undated item (tinted bar)')
A(f'<circle cx="{kx + 568}" cy="{ky2}" r="6.6" fill="#fff" stroke="{INK}" stroke-width="1.1"/>'
  f'<text x="{kx + 568}" y="{ky2 + 3.7}" font-size="9.6" fill="{INK}" text-anchor="middle" font-weight="700">A</text>')
key_text(kx + 580, ky2, 'A, B: the top band and the lower panel')
ky3 = ky2 + KP
A(f'<line x1="{kx}" y1="{ky3}" x2="{kx + 26}" y2="{ky3}" stroke="{LIMIT}" stroke-width="2" stroke-dasharray="7 4"/>'); key_text(kx + 32, ky3, 'apportioned for FY2026 use (OMB)')
A(f'<line x1="{kx + 300}" y1="{ky3}" x2="{kx + 326}" y2="{ky3}" stroke="{ORANGE}" stroke-width="2.6" stroke-linecap="round"/>'
  f'<circle cx="{kx + 313}" cy="{ky3}" r="4.2" fill="#fff" stroke="{ORANGE}" stroke-width="1.8"/>'); key_text(kx + 332, ky3, 'cumulative obligations at month-end (SF 133)')
H = ky3 + 14

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" font-family="{FONT}" role="img" '
       f'aria-label="Fiscal-year calendar of PPBE and execution events in four lanes, with a panel of the Fund\'s '
       f'apportionments and obligations">\n' + '\n'.join(out) + '\n</svg>')

legend = ''.join(f'<p><b class="n">{n}</b> {ST.keep_together(esc(t))} <span class="srcl">Source: {ST.keep_together(esc(s))}.</span></p>'
                 for n, _, _, _, t, s in E)
legend += ''.join(f'<p><b class="n">{k}</b> {ST.keep_together(esc(t))} <span class="srcl">Source: {ST.keep_together(esc(s))}.</span></p>'
                  for k, (t, s) in (('A', LEGEND_A), ('B', LEGEND_B)))
H1, DECK = 'The PPBE Year', "With the Golden Dome Fund's FY2026 laid over it"
BYLINE = ('As of Dec. 12, 2026 \u00b7 Prepared in a personal capacity; not funded, directed, or endorsed by any employer, agency, or '
          'organization. All sources public. Tristan Brennan, brennantm1026@gmail.com; corrections with a public source welcome.')
LEDE = ('A fiscal-year calendar (October to September) of the planning, programming, budgeting, and execution dates, each '
        "traced in the legend to the statute, circular, regulation, or instruction that sets it, with the Golden Dome for America "
        "Fund's FY2026 on the same axis. Figures in $ millions unless stated. Pages are printed pages unless marked PDF. "
        'No conclusions are drawn.')
READING = ("<b>Reading the calendar.</b> The top band shows which budget year each part of FY2026 served. The three lanes under it are "
           "the rules, with two Navy events of FY2026 in orange; the fourth lane and the panel are one year of one account. "
           "The Fund's year began before the fiscal year did: the statute was enacted July 4, 2025 and the money was first "
           "apportioned on Aug. 28, 2025, five weeks before the Oct. 1 the calendar shows. In FY2026 an initial apportionment on "
           "Sept. 30, 2025 was followed by seven reapportionments: three in the first quarter (Oct. 31, Dec. 19, Dec. 23), two in "
           "February whose footnotes record realignments, and one each in April and August. Where a document fixes an order but not "
           "a month, the legend says so and no marker is placed, or a black ring marks the item; months taken "
           "from OMB's timetable, the Commission on PPBE Reform, or CRS carry the dashed marker.")
css = (ST.font_face(OUT) + '\n' + ST.page_rule('The PPBE Year') + ST.BASE_CSS + f'''
svg {{ display: block; margin: 5px 0 2px; }}
.legend {{ column-count: 2; column-gap: 18px; font-size: {ST.BYLINE_PT}pt; }}
.legend p {{ margin: 0 0 2px; break-inside: avoid; }}
.legend b.n {{ display: inline-block; min-width: 15px; }}
.legend .srcl {{ color: {ST.MUTED}; }}
h2 .h2n {{ font-size: {ST.TEXT_PT}pt; font-weight: 400; color: {ST.SOFT_INK}; margin-left: 4px; }}
.closing {{ margin-top: 5px; padding-top: 3px; border-top: 1px solid {ST.RULE_STRONG}; font-size: {ST.SOURCES_PT}pt; color: {ST.SOFT_INK}; }}
''')
page = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{esc(H1)}: {esc(DECK)}</title><style>
{css}</style></head><body>
<h1>{esc(H1)}</h1>
<div class="deck">{esc(DECK)}</div>
<div class="byline">{esc(BYLINE)}</div>
<p class="lede">{esc(LEDE)}</p>
{svg}
<p class="sec">{ST.typo(READING)}</p>
<h2>Legend and sources<span class="h2n">Numbers match the markers on the chart. A black ring marks a recurring or undated item; an item with no marker has no date in its governing document.</span></h2>
<div class="legend">{legend}</div>
<div class="closing">Terms are defined on the glossary sheet. Dataset and source list available on request.</div>
</body></html>'''
open(OUT, 'w', encoding='utf-8').write(page)
print('wrote', os.path.relpath(OUT, ROOT), '| items:', len(E), '| §1812 dates by count:', ', '.join(fmt(d) for d in B1812))
