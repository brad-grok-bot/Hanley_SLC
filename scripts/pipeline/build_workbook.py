#!/usr/bin/env python3
"""Step 6: build the reader workbook for one metro from db/*.json (firms with any presence in that metro, their people and signals).
Usage: build_workbook.py METRO YYYY-MM-DD   -> output/HCG_<METRO>_Firm_Database_<date>.xlsx (+ .json). Then run the xlsx skill's recalc.py."""
import json, os, re, sys, datetime
from collections import Counter
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from common import hcg, metro

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CODE = sys.argv[1]; MC = metro(CODE); M = CODE
DATE = sys.argv[2] if len(sys.argv) > 2 else hcg.TODAY
OUTX = os.path.join(ROOT, 'output', f'HCG_{CODE}_Firm_Database_{DATE}.xlsx')
firms = [f for f in hcg.load('firms') if hcg.presence(f, CODE) != 'None']
keep = {f['firm_id'] for f in firms}
people = [p for p in hcg.load('people') if p['firm_id'] in keep]
signals = [s for s in hcg.load('signals') if s['firm_id'] in keep]
sources = hcg.load('sources')
v1p = os.path.join(ROOT, 'data', 'source_log.json')
v1src = json.load(open(v1p)) if CODE == 'SLC' and os.path.exists(v1p) else []
cut24 = (datetime.date.fromisoformat(DATE) - datetime.timedelta(days=730)).isoformat()
byid = {f['firm_id']: f for f in firms}

ST = MC['state_name']; MN = MC['name']
def presence_label(f):
    p = hcg.presence(f, CODE)
    if p == 'HQ': return f'HQ in {M} area' if f['hq_metro'] == CODE else f'HQ elsewhere in {ST}'
    return {'Office': f'{M} office', 'Portfolio only': f'Owns/builds in {M} only', 'None': f'No {M} presence'}.get(p, p)
ORDER = {f'HQ in {M} area': 0, f'{M} office': 1, f'HQ elsewhere in {ST}': 2, f'Owns/builds in {M} only': 3, f'No {M} presence': 4}

def summary(f):
    for part in f['notes'].split(' | '):
        s = re.sub(r'^(V2 \([A-Za-z ]+\):|V2:|V2 readmit[^:]*:|S\d+[^:]{0,40}:|Triage v1\.c:|v1\.c:)\s*', '', part.strip())
        if len(s) > 25 and not s.startswith('MERGED'): return s[:220]
    return f['notes'][:220]

pc = Counter(p['firm_id'] for p in people)
sig_by = {}
for s in signals: sig_by.setdefault(s['firm_id'], []).append(s)
for v in sig_by.values(): v.sort(key=lambda s: s['date'], reverse=True)

FONT = Font(name='Arial', size=10); BOLD = Font(name='Arial', size=10, bold=True)
HFONT = Font(name='Arial', size=10, bold=True, color='FFFFFF'); HFILL = PatternFill('solid', fgColor='1F3864')
TFONT = Font(name='Arial', size=14, bold=True, color='1F3864'); BLUE = Font(name='Arial', size=10, color='0000FF')
wb = Workbook(); wb.remove(wb.active)

def sheet(name, header, rows, widths, wrap=()):
    ws = wb.create_sheet(name); ws.append(header)
    for c in ws[1]: c.font, c.fill, c.alignment = HFONT, HFILL, Alignment(vertical='center', wrap_text=True)
    for r in rows: ws.append(r)
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = FONT; c.alignment = Alignment(vertical='top', wrap_text=(get_column_letter(c.column) in wrap))
    for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = 'B2'; ws.auto_filter.ref = f'A1:{get_column_letter(len(header))}{max(2, ws.max_row)}'
    ws.row_dimensions[1].height = 30
    return ws

# ---- Firms
FH = ['Firm', f'{M} presence', 'Use for', 'Business model', 'Asset classes', 'Multifamily focus', 'Size', 'HQ',
      'People found', 'Functions found', 'Signals (24 mo)', 'Latest signal', 'On Hanley list', 'Summary', 'Website',
      'Source', 'Verification', 'Firm ID', 'Last checked']
frows = []
for f in firms:
    pl = presence_label(f); ss = [s for s in sig_by.get(f['firm_id'], []) if s['date'] >= cut24]
    latest = ss[0] if ss else None
    frows.append([f['firm_name'], pl, 'Talent + BD' if hcg.is_local(f, CODE) else 'BD only', f['business_model'], f['asset_classes'],
                  f['multifamily_focus'], '' if f['size_band'] in ('', 'Unknown') else f['size_band'],
                  ', '.join(x for x in (f['hq_city'], f['hq_state']) if x), pc.get(f['firm_id'], 0), f['functions_seen'], len(ss),
                  f"{latest['date']} {latest['signal_type']}: {latest['headline'][:110]}" if latest else '',
                  f['on_hanley_list'] or '', summary(f), f['website'], f['source_url'], f['verification'], f['firm_id'], f['last_checked']])
frows.sort(key=lambda r: (ORDER.get(r[1], 9), -r[10], r[0].lower()))
ws = sheet('Firms', FH, frows, [34, 22, 12, 30, 30, 12, 18, 20, 9, 34, 9, 60, 9, 60, 30, 40, 11, 11, 11], wrap=())
for row in ws.iter_rows(min_row=2):
    for c in (row[14], row[15]):
        if c.value: c.hyperlink = c.value; c.font = BLUE

# ---- People
PH = ['Firm', f'Firm {M} presence', 'Name', 'Title', 'Function', 'Seniority', 'Office (if stated)', 'Source page', 'Last checked', 'Person ID', 'Firm ID']
SEN = {s: i for i, s in enumerate(hcg.SENIORITY)}
prows = sorted([[byid[p['firm_id']]['firm_name'], presence_label(byid[p['firm_id']]), p['person_name'], p['title'], p['function'],
                 p['seniority'], p['office'], p['source_url'], p['last_checked'], p['person_id'], p['firm_id']] for p in people],
               key=lambda r: (ORDER.get(r[1], 9), r[0].lower(), SEN.get(r[5], 9)))
ws = sheet('People', PH, prows, [30, 20, 22, 44, 20, 18, 16, 46, 11, 10, 10])
for row in ws.iter_rows(min_row=2):
    if row[7].value: row[7].hyperlink = row[7].value; row[7].font = BLUE

# ---- Signals
SH = ['Date', 'Firm', 'Signal type', 'Headline', 'Amount', 'Source', f'Firm {M} presence', 'Found by', 'Firm ID', 'Signal ID']
srows = sorted([[datetime.date.fromisoformat(s['date']), byid[s['firm_id']]['firm_name'], s['signal_type'], s['headline'], s['amount'], s['source_url'],
                 presence_label(byid[s['firm_id']]), s['found_by'], s['firm_id'], s['signal_id']] for s in signals], key=lambda r: r[0], reverse=True)
ws = sheet('Signals', SH, srows, [11, 30, 16, 90, 10, 46, 20, 12, 10, 10])
for row in ws.iter_rows(min_row=2):
    row[0].number_format = 'yyyy-mm-dd'
    if row[5].value: row[5].hyperlink = row[5].value; row[5].font = BLUE

# ---- Search Recipes (live counts)
ws = wb.create_sheet('Search Recipes', 1)
ws['A1'] = 'Search recipes: starting filters for a new search (counts update from the Firms and People tabs)'; ws['A1'].font = TFONT
ws.append([])
hdr = ['Search type', 'Firms tab filters (apply with the column filter arrows)', f'Local firms (HQ or {M} office)', 'All matching firms', 'People tab: function to filter', 'Named people at local firms']
ws.append(hdr)
for c in ws[3]: c.font, c.fill, c.alignment = HFONT, HFILL, Alignment(wrap_text=True, vertical='center')
LOCAL = [f'"HQ in {M} area"', f'"{M} office"']
def cf(crit):  # COUNTIFS over Firms for each local presence label, summed
    parts = []
    for loc in LOCAL:
        parts.append('COUNTIFS(Firms!$B:$B,' + loc + ''.join(f',Firms!{col}:{col},"{v}"' for col, v in crit) + ')')
    return '=' + '+'.join(parts)
def ca(crit):
    return '=COUNTIFS(' + ','.join(f'Firms!{col}:{col},"{v}"' for col, v in crit) + ')' if crit else '=COUNTA(Firms!A:A)-1'
def cp(func):
    return '=' + '+'.join(f'COUNTIFS(People!$B:$B,{loc},People!$E:$E,"{func}")' for loc in LOCAL)
R = [
 ('Head of Asset Management - Multifamily', 'Asset classes contains "Multifamily"; Business model Owner-Operator / Fund Manager / Developer; sort by Size', [('$E', '*Multifamily*')], 'Asset Management'),
 ('Head of AM - Industrial / Office / Retail', 'Asset classes contains "Industrial", "Office" or "Retail" (run each)', [('$E', '*Industrial*')], 'Asset Management'),
 ('Acquisitions (VP / Director)', 'Business model contains "Fund Manager" or "Owner-Operator"; Signals (24 mo) > 0 = active buyers', [('$D', '*Fund Manager*')], 'Acquisitions'),
 ('CFO / Controller / FP&A', 'Business model contains "Fund Manager", "REIT" or "Developer"; Size L or XL for CFO', [('$D', '*Fund Manager*')], 'Finance / Accounting'),
 ('C-suite (CEO / COO / CIO)', 'Any local firm; Size column to set level', [], 'C-suite'),
 ('Capital markets / Investor relations', 'Business model contains "Syndicator", "REIT" or "Fund Manager"; Signal type "Capital raise"', [('$D', '*Syndicator*')], 'Capital Markets / IR'),
 ('RIA / wealth distribution (retail capital)', 'Business model contains "Non-traded REIT / DST" or "Syndicator"', [('$D', '*Non-traded REIT*')], 'Capital Markets / IR'),
 ('Business development (who to call now)', 'Signals tab: sort by Date; filter Signal type (Capital raise, Growth, M&A, Leadership change, Hiring)', [], 'C-suite'),
]
for name, how, crit, func in R:
    ws.append([name, how, cf(crit) if crit else '=' + '+'.join(f'COUNTIFS(Firms!$B:$B,{l})' for l in LOCAL), ca(crit), func, cp(func)])
for row in ws.iter_rows(min_row=4, max_row=ws.max_row):
    for c in row: c.font = FONT; c.alignment = Alignment(wrap_text=True, vertical='top')
    row[0].font = BOLD
for i, w in enumerate([34, 70, 16, 14, 22, 16], 1): ws.column_dimensions[get_column_letter(i)].width = w
ws.append([]); ws.append(['Counts use wildcards, so "*Industrial*" matches any firm tagged Industrial among several asset classes. The Industrial row counts Industrial only; filter Office/Retail separately.'])
ws.cell(ws.max_row, 1).font = Font(name='Arial', size=9, italic=True)

# ---- Start Here
ws = wb.create_sheet('Start Here', 0)
lines = [
 (f'HCG Firm Database - {MN}', TFONT),
 (f'Built {DATE}. One database, many lists: filter it for any search instead of building a new list each time.', BOLD),
 ('', None),
 ('What is in it', BOLD),
 (f'Firms: real estate investment firms tied to the {MN} area, all asset classes (multifamily, industrial, office, retail, self-storage, hotels, debt funds, family offices).', None),
 ('People: named people found on public pages, by function (C-suite, asset management, acquisitions, finance, capital markets / IR). Names and titles only, no contact details. Augment in LinkedIn Recruiter.', None),
 ('Signals: dated news per firm for business development: capital raises (SEC Form D), acquisitions and sales, new projects, M&A, leadership changes, hiring.', None),
 ('', None),
 ('How to start a new search', BOLD),
 ('1. Open Search Recipes and pick the closest search type; it shows how many local firms and people match.', None),
 (f'2. On Firms, filter {M} presence (HQ in {M} area / {M} office = local talent; "Owns/builds in {M} only" = no local staff, BD only), then Business model, Asset classes and Size.', None),
 ('3. On People, filter Function and Seniority for names to look up; on Signals, sort by Date for reasons to call.', None),
 ('4. Copy the firm names into LinkedIn Recruiter (current company) to see the full bench at each firm.', None),
 ('', None),
 ('Key counts', BOLD),
]
for t, fnt in lines:
    ws.append([t]);
    if fnt: ws.cell(ws.max_row, 1).font = fnt
    else: ws.cell(ws.max_row, 1).font = FONT
KC = [('Firms in database', '=COUNTA(Firms!A:A)-1'),
      (f'  HQ in {M} area', f'=COUNTIF(Firms!B:B,"HQ in {M} area")'), (f'  {M} office (national/regional firms)', f'=COUNTIF(Firms!B:B,"{M} office")'),
      (f'  HQ elsewhere in {ST}', f'=COUNTIF(Firms!B:B,"HQ elsewhere in {ST}")'), (f'  Owns/builds in {M} only (BD only)', f'=COUNTIF(Firms!B:B,"Owns/builds in {M} only")'),
      ('On Hanley list', '=COUNTIF(Firms!M:M,"Yes")'), ('Named people', '=COUNTA(People!A:A)-1'), ('Signals', '=COUNTA(Signals!A:A)-1'),
      (f'Signals since {cut24}', '=COUNTIF(Signals!A:A,">="&DATE(%s,%s,%s))' % tuple(int(x) for x in cut24.split('-')))]
for k, v in KC:
    ws.append([k, v]); ws.cell(ws.max_row, 1).font = FONT; ws.cell(ws.max_row, 2).font = BOLD
ws.append([])
for t in ['Column guide (Firms)', f'{M} presence: HQ in {M} area / {M} office / HQ elsewhere in {ST} / Owns/builds in {M} only.',
          f'Use for: "Talent + BD" when the firm has staff in the {M} area; "BD only" when it only owns or builds there.',
          'Size: units or AUM band where a public source gave one; blank = not found.', 'Signals (24 mo): count of dated news items in the last two years; Latest signal shows the newest.',
          'Verification: Verified = HQ/presence confirmed on the firm site or a primary record; Partial = from news or filings only.',
          '', 'Rules this was built under', 'Public sources only (no LinkedIn, CoStar, paid data tools); sites that block automated access were skipped, not bypassed. Nothing written to the CRM.',
          'Every firm has a source link that was opened. People rows hold names and titles only.',
          '', 'Known gaps', 'People coverage is thin below VP level and for firms without team pages (several JS or blocked sites). Leadership-change and hiring signals are light; they grow with each refresh.',
          f'Out-of-market firms are included only when tied to {M} deals or a local office; national feeder firms from other metros are not in this file.']:
    ws.append([t]); ws.cell(ws.max_row, 1).font = BOLD if t in ('Column guide (Firms)', 'Rules this was built under', 'Known gaps') else FONT
ws.column_dimensions['A'].width = 120; ws.column_dimensions['B'].width = 12

# ---- Sources
SRH = ['Version', 'Channel', 'Source', 'URL or query', 'Pages reviewed', 'Firms found', 'New firms', 'Notes', 'Date']
srows = [['v2', s.get('channel'), s.get('source_name'), s.get('url_or_query'), s.get('pages_reviewed'), s.get('firms_found'), s.get('new_firms'), s.get('notes'), s.get('date')] for s in sources]
srows += [['v1', s.get('channel'), s.get('source_name'), s.get('url_or_query'), s.get('pages_reviewed'), s.get('firms_found'), s.get('new_firms'), s.get('notes'), s.get('date')] for s in v1src]
sheet('Sources', SRH, srows, [7, 12, 40, 60, 30, 10, 10, 80, 11])

wb.save(OUTX)
json.dump(dict(built=DATE, firms=firms, people=people, signals=signals, sources=sources),
          open(OUTX.replace('.xlsx', '.json'), 'w'), indent=1, ensure_ascii=False)
print(OUTX)
