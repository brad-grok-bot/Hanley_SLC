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
CODE = sys.argv[1]; MC = metro(CODE); M = MC.get('short', CODE)  # display label, e.g. LAC -> 'LA'
REG = bool(MC.get('regions')); o = 1 if REG else 0  # metros split into sub-regions get a Region column
REGS = list(MC.get('regions') or {}) + ([MC['region_unconfirmed']] if MC.get('region_unconfirmed') else [])  # incl. 'area not confirmed' bucket
DATE = sys.argv[2] if len(sys.argv) > 2 else hcg.TODAY
OUTX = os.path.join(ROOT, 'output', f'HCG_{CODE}_Firm_Database_{DATE}.xlsx')
firms = [f for f in hcg.load('firms') if hcg.presence(f, CODE) != 'None']
keep = {f['firm_id'] for f in firms}
people = [p for p in hcg.load('people') if p['firm_id'] in keep]
signals = [s for s in hcg.load('signals') if s['firm_id'] in keep]
sources = [s for s in hcg.load('sources') if s.get('metro') in (None, '', CODE)]
v1p = os.path.join(ROOT, 'data', 'source_log.json')
v1src = json.load(open(v1p)) if CODE == 'SLC' and os.path.exists(v1p) else []
cut24 = (datetime.date.fromisoformat(DATE) - datetime.timedelta(days=730)).isoformat()
byid = {f['firm_id']: f for f in firms}

ST = MC['state_name']; MN = MC['name']
# v1.3a (Hanley: 'a mix of MF and commercial'): residential rental vs commercial, from the firm's asset classes
MFSET = hcg.ASSET_TABS['Multifamily']
COMSET = {'Office', 'Industrial', 'Retail', 'Hospitality', 'Medical office', 'Self-storage', 'Data center', 'Net lease', 'Mixed-use'}
MIXV = ['MF + Commercial', 'MF only', 'Commercial only', 'Diversified (not broken out)', 'Other']
def mix(f):
    cls = set(hcg.splitset(f['asset_classes'])) | {hcg.primary_asset(f)}
    m, c = bool(cls & MFSET), bool(cls & COMSET)
    if m and c: return MIXV[0]
    if m: return MIXV[1]
    if c: return MIXV[2]
    return MIXV[3] if 'Diversified' in cls else (MIXV[4] if cls - {''} else '')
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

# ---- Firms (v1.1 layout per Hanley: clean asset-class dropdown, his columns first, admin columns grouped/hidden at far right)
FH = ['Firm', f'{M} presence'] + (['Region'] if REG else []) + ['Use for', 'Primary asset class', 'Also invests in', 'MF / Commercial', 'People found', 'Functions found', 'Website',
      'Business model', 'Multifamily focus', 'Size', 'HQ', 'Signals (24 mo)', 'Latest signal', 'On Hanley list',
      'Manages only (no investing)', 'Summary', 'Source', 'Verification', 'Firm ID', 'Last checked']
FW = [34, 22] + ([24] if REG else []) + [12, 20, 30, 18, 9, 34, 30, 30, 12, 18, 20, 9, 60, 9, 12, 60, 40, 11, 11, 11]
ADMIN = 3  # last N columns are admin (Verification, Firm ID, Last checked): grouped and collapsed
frows = []
for f in firms:
    pl = presence_label(f); ss = [s for s in sig_by.get(f['firm_id'], []) if s['date'] >= cut24]
    latest = ss[0] if ss else None; prim = hcg.primary_asset(f)
    also = '; '.join(a for a in hcg.splitset(f['asset_classes']) if a != prim and not (prim == 'Multifamily' and a == 'Affordable housing'))
    if prim == 'Multifamily' and 'Affordable housing' in f['asset_classes']: also = ('Affordable housing; ' + also).strip('; ')
    frows.append([f['firm_name'], pl] + ([hcg.region(f, CODE)] if REG else []) + ['Talent + BD' if hcg.is_local(f, CODE) else 'BD only', prim, also, mix(f),
                  pc.get(f['firm_id'], 0), f['functions_seen'], f['website'], f['business_model'], f['multifamily_focus'],
                  '' if f['size_band'] in ('', 'Unknown') else f['size_band'], ', '.join(x for x in (f['hq_city'], f['hq_state']) if x), len(ss),
                  f"{latest['date']} {latest['signal_type']}: {latest['headline'][:110]}" if latest else '',
                  f['on_hanley_list'] or '', 'Yes' if hcg.manages_only(f) else '', summary(f), f['source_url'],
                  f['verification'], f['firm_id'], f['last_checked']])
frows.sort(key=lambda r: (r[16 + o] == 'Yes', ORDER.get(r[1], 9), -r[13 + o], r[0].lower()))
def links(ws, cols):
    for row in ws.iter_rows(min_row=2):
        for i in cols:
            c = row[i]
            if c.value: c.hyperlink = c.value; c.font = BLUE
def hide_admin(ws, ncols, nadmin):
    for i in range(ncols - nadmin + 1, ncols + 1):
        d = ws.column_dimensions[get_column_letter(i)]; d.outline_level = 1; d.hidden = True
    ws.sheet_properties.outlinePr.summaryRight = False
ws = sheet('Firms', FH, frows, FW); links(ws, (8 + o, 18 + o)); hide_admin(ws, len(FH), ADMIN)
# one tab per asset-class group (a firm appears on every tab whose classes it invests in)
for tab, group in list(hcg.ASSET_TABS.items()) + [('Other assets', None)]:
    allg = set().union(*hcg.ASSET_TABS.values())
    def inn(f):
        cls = set(hcg.splitset(f['asset_classes'])) | {hcg.primary_asset(f)}
        return bool(cls & group) if group else not (cls & allg)
    keep_ids = {f['firm_id'] for f in firms if inn(f)}
    t = sheet(tab, FH, [r for r in frows if r[20 + o] in keep_ids], FW); links(t, (8 + o, 18 + o)); hide_admin(t, len(FH), ADMIN)

# ---- People (v1.1: BD contact tiers; legal/compliance/HR/marketing/tech/construction titles cut; firm context on each row)
PH = ['Firm', f'Firm {M} presence'] + (['Firm region'] if REG else []) + ['Name', 'Title', 'Contact type', 'Function', 'Seniority', 'Firm primary asset class', 'Firm MF / Commercial', 'Firm size',
      'Firm HQ', 'Office (if stated)', 'Source page', 'Last checked', 'Person ID', 'Firm ID']
SEN = {s: i for i, s in enumerate(hcg.SENIORITY)}; CT = {'BD core': 0, 'Key': 1, 'Other': 2}
prows = []
for p in people:
    ct = hcg.contact_type(p['title'])
    if ct == 'Cut': continue
    f = byid[p['firm_id']]
    prows.append([f['firm_name'], presence_label(f)] + ([hcg.region(f, CODE)] if REG else []) + [p['person_name'], p['title'], ct, p['function'], p['seniority'], hcg.primary_asset(f), mix(f),
                  '' if f['size_band'] in ('', 'Unknown') else f['size_band'], ', '.join(x for x in (f['hq_city'], f['hq_state']) if x),
                  p['office'], p['source_url'], p['last_checked'], p['person_id'], p['firm_id']])
prows.sort(key=lambda r: (ORDER.get(r[1], 9), CT.get(r[4 + o], 9), r[0].lower(), SEN.get(r[6 + o], 9)))
ws = sheet('People', PH, prows, [30, 20] + ([24] if REG else []) + [22, 44, 12, 20, 18, 18, 18, 16, 18, 16, 46, 11, 10, 10]); links(ws, (12 + o,)); hide_admin(ws, len(PH), 3)

# ---- Signals
SH = ['Date', 'Firm', 'Signal type', 'Headline', 'Amount', 'Source', f'Firm {M} presence'] + (['Firm region'] if REG else []) + ['Found by', 'Firm ID', 'Signal ID']
srows = sorted([[datetime.date.fromisoformat(s['date']), byid[s['firm_id']]['firm_name'], s['signal_type'], s['headline'], s['amount'], s['source_url'],
                 presence_label(byid[s['firm_id']])] + ([hcg.region(byid[s['firm_id']], CODE)] if REG else []) + [s['found_by'], s['firm_id'], s['signal_id']] for s in signals], key=lambda r: r[0], reverse=True)
ws = sheet('Signals', SH, srows, [11, 30, 16, 90, 10, 46, 20] + ([24] if REG else []) + [12, 10, 10]); links(ws, (5,)); hide_admin(ws, len(SH), 3)
for row in ws.iter_rows(min_row=2): row[0].number_format = 'yyyy-mm-dd'

# ---- Search Recipes (live counts; third-party-manager-only firms excluded)
ws = wb.create_sheet('Search Recipes', 1)
ws['A1'] = 'Search recipes: starting filters for a new search (counts update from the Firms and People tabs)'; ws['A1'].font = TFONT
ws.append([])
hdr = ['Search type', 'Filters to apply (column filter arrows)', f'Local firms (HQ or {M} office)', 'All matching firms', 'People tab filter', 'Named people at local firms']
ws.append(hdr)
for c in ws[3]: c.font, c.fill, c.alignment = HFONT, HFILL, Alignment(wrap_text=True, vertical='center')
LOCAL = [f'"HQ in {M} area"', f'"{M} office"']
def X(c):  # shift a column letter right by the Region column when present (columns after B); '@C' = the Region column itself
    if c.startswith('@'): return c[1:]
    d = c.lstrip('$'); return ('$' if c.startswith('$') else '') + (get_column_letter(ord(d) - 64 + o) if d > 'B' else d)
NOPM = f',Firms!{X("$Q")}:{X("$Q")},"<>Yes"'
def cf(crit):
    return '=' + '+'.join('COUNTIFS(Firms!$B:$B,' + loc + NOPM + ''.join(f',Firms!{X(c)}:{X(c)},"{v}"' for c, v in crit) + ')' for loc in LOCAL)
def ca(crit):
    rng = lambda c: f'Firms!{c}$2:{c}$5000'
    return '=COUNTIFS(' + rng('$A') + ',"<>"' + f',{rng(X("$Q"))},"<>Yes"' + ''.join(f',{rng(X(c))},"{v}"' for c, v in crit) + ')'
def cp(alts):  # alts: list of criteria lists, summed; each is ANDed with a local presence
    return '=' + '+'.join('COUNTIFS(People!$B:$B,' + loc + ''.join(f',People!{X(c)}:{X(c)},"{v}"' for c, v in alt) + ')' for loc in LOCAL for alt in alts)
R = [
 ('Business development (owners, CEOs, COOs first)', 'People: Contact type = BD core, then Key. Signals tab: sort by Date for a reason to call', [], [[('$E', 'BD core')], [('$E', 'Key')]], 'Contact type BD core / Key'),
 ('Head of Asset Management - Multifamily', 'Firms or Multifamily tab: Primary asset class = Multifamily; sort by Size / People found', [('$D', 'Multifamily')], [[('$F', 'Asset Management'), ('$H', 'Multifamily')]], 'Function = Asset Management'),
 ('Head of AM - Industrial', 'Industrial tab (or Primary asset class = Industrial)', [('$D', 'Industrial')], [[('$F', 'Asset Management'), ('$H', 'Industrial')]], 'Function = Asset Management'),
 ('CFO (candidate sourcing)', 'People: Title contains CFO / Chief Financial; add Firm primary asset class (e.g. Multifamily)', [], [[('$D', '*Chief Financial*')], [('$D', '*CFO*')]], 'Title contains CFO'),
 ('Controller / FP&A', 'People: Function = Finance / Accounting', [], [[('$F', 'Finance / Accounting')]], 'Function = Finance / Accounting'),
 ('Acquisitions (VP / Director)', 'Business model contains Fund Manager or Owner-Operator; Signals (24 mo) > 0 = active buyers', [('$J', '*Fund Manager*')], [[('$F', 'Acquisitions')]], 'Function = Acquisitions'),
 ('Capital markets / Investor relations', 'Business model contains Syndicator, REIT or Fund Manager; Signal type = Capital raise', [('$J', '*Syndicator*')], [[('$F', 'Capital Markets / IR')]], 'Function = Capital Markets / IR'),
 ('RIA / wealth distribution (retail capital)', 'Business model contains Non-traded REIT / DST or Syndicator', [('$J', '*Non-traded REIT*')], [[('$F', 'Capital Markets / IR')]], 'Function = Capital Markets / IR'),
 ('Mixed MF + commercial operators', 'Firms: MF / Commercial = MF + Commercial (portfolio spans apartments and office/industrial/retail)', [('$F', 'MF + Commercial')], [[('$I', 'MF + Commercial')]], 'Firm MF / Commercial = MF + Commercial'),
 ('Multifamily-only operators', 'Firms: MF / Commercial = MF only', [('$F', 'MF only')], [[('$I', 'MF only')]], 'Firm MF / Commercial = MF only'),
 ('Commercial-only operators', 'Firms: MF / Commercial = Commercial only', [('$F', 'Commercial only')], [[('$I', 'Commercial only')]], 'Firm MF / Commercial = Commercial only'),
]
if REG:
    R += [(f'Local bench in {r}', f'Firms: Region = {r}; then Primary asset class / Business model', [('@C', r)], [[('@C', r)]], f'Firm region = {r}') for r in REGS]
for name, how, crit, alts, pf in R:
    ws.append([name, how, cf(crit), ca(crit), pf, cp(alts)])
for row in ws.iter_rows(min_row=4, max_row=ws.max_row):
    for c in row: c.font = FONT; c.alignment = Alignment(wrap_text=True, vertical='top')
    row[0].font = BOLD
for i, w in enumerate([38, 70, 16, 14, 26, 16], 1): ws.column_dimensions[get_column_letter(i)].width = w
ws.append([]); ws.append(['Firm counts leave out third-party managers that do not invest (Manages only = Yes). CFO rows count titles, because CFOs sit under Function = C-suite.'])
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
 (f'2. On Firms (or an asset-class tab: Multifamily, Industrial, Office & Medical, Retail & Hospitality, Other assets), filter {M} presence and Primary asset class (one value per firm, clean dropdown), then Business model and Size.', None),
 ('3. On People, filter Contact type (BD core = owners/founders/CEO/President/COO; Key = Head of AM, CFO, CIO, Head of Acquisitions), Function, or Firm primary asset class. On Signals, sort by Date for reasons to call.', None),
 ('   Admin columns (Verification, IDs, dates) sit at the far right, collapsed: click the + above the column letters to show them.', None),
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
      ('On Hanley list', f'=COUNTIF(Firms!{X("P")}:{X("P")},"Yes*")'),
      *([('In Recruit CRM (read-only match)', f'=COUNTIF(Firms!{X("P")}:{X("P")},"*In CRM*")')] if any('In CRM' in (f.get('on_hanley_list') or '') for f in firms) else []), ('Third-party managers only (bottom of Firms)', f'=COUNTIF(Firms!{X("Q")}:{X("Q")},"Yes")'),
      ('Named people', '=COUNTA(People!A:A)-1'), ('  BD core (owners, founders, CEO/President, COO)', f'=COUNTIF(People!{X("E")}:{X("E")},"BD core")'),
      ('  Key (Head of AM, CFO, CIO, Head of Acquisitions)', f'=COUNTIF(People!{X("E")}:{X("E")},"Key")'), ('Signals', '=COUNTA(Signals!A:A)-1'),
      (f'Signals since {cut24}', '=COUNTIF(Signals!A:A,">="&DATE(%s,%s,%s))' % tuple(int(x) for x in cut24.split('-')))]
KC += [('Local firms by MF / Commercial mix (HQ or office)', '')] + [(f'  {v}', '=' + '+'.join(f'COUNTIFS(Firms!B:B,{loc},Firms!{X("F")}:{X("F")},"{v}")' for loc in LOCAL)) for v in MIXV]
if REG:
    KC += [('Local firms by region (HQ or office)', '')] + [(f'  {r}', '=' + '+'.join(f'COUNTIFS(Firms!B:B,{loc},Firms!C:C,"{r}")' for loc in LOCAL))
                                                       for r in REGS]
for k, v in KC:
    ws.append([k, v]); ws.cell(ws.max_row, 1).font = FONT; ws.cell(ws.max_row, 2).font = BOLD
ws.append([])
for t in ['Column guide (Firms)', f'{M} presence: HQ in {M} area / {M} office / HQ elsewhere in {ST} / Owns/builds in {M} only.',
          f'Use for: "Talent + BD" when the firm has staff in the {M} area; "BD only" when it only owns or builds there.',
          'Primary asset class: the main one (affordable rolls into Multifamily); Also invests in: the rest. Asset-class tabs include every firm active in that class.',
          'MF / Commercial: MF + Commercial = invests in both rental housing (incl. affordable, senior, student) and commercial (office, industrial, retail, hotel, storage, mixed-use); MF only; Commercial only; Diversified = says diversified without naming classes; Other = land, for-sale, debt only.',
          'Manages only (no investing) = third-party property managers; kept at the bottom and left out of Search Recipes counts.',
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
def _srow(s):  # two schemas: SLC (source_name/pages_reviewed/notes) and later metros (what/yield/verdict/blocked)
    notes = s.get('notes') or ' '.join(x for x in [s.get('verdict'), ('Blocked/skipped: ' + s['blocked']) if s.get('blocked') else ''] if x)
    return ['v2', s.get('channel'), s.get('source_name') or s.get('what'), s.get('url_or_query'), s.get('pages_reviewed') or s.get('yield'), s.get('firms_found'), s.get('new_firms'), notes, s.get('date')]
srows = [_srow(s) for s in sources]
srows += [['v1', s.get('channel'), s.get('source_name'), s.get('url_or_query'), s.get('pages_reviewed'), s.get('firms_found'), s.get('new_firms'), s.get('notes'), s.get('date')] for s in v1src]
sheet('Sources', SRH, srows, [7, 12, 40, 60, 30, 10, 10, 80, 11])

wb.save(OUTX)
json.dump(dict(built=DATE, firms=firms, people=people, signals=signals, sources=sources),
          open(OUTX.replace('.xlsx', '.json'), 'w'), indent=1, ensure_ascii=False)
print(OUTX)
