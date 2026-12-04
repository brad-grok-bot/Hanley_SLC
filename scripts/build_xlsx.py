"""Build the locked v1.a workbook + master JSON from data/*.json.

Usage: python3 scripts/build_xlsx.py YYYY-MM-DD
"""
import json, os, sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE = sys.argv[1] if len(sys.argv) > 1 else '2026-12-04'
VER = sys.argv[2] if len(sys.argv) > 2 else 'v1a'
OUT = os.path.join(ROOT, 'output')
os.makedirs(OUT, exist_ok=True)

def load(n):
    return json.load(open(os.path.join(ROOT, 'data', n + '.json')))

firms, people, leads, src, run = load('firms'), load('people'), load('leads'), load('source_log'), load('run_log')

FIRM_FIELDS = ['firm_id', 'firm_name', 'aliases', 'tier', 'firm_type', 'asset_class', 'multifamily_focus',
               'hq_city', 'hq_state', 'utah_presence', 'utah_locations', 'size_band_units', 'aum', 'size_source',
               'website', 'source_url', 'other_sources', 'found_by', 'status', 'parent_company', 'verification',
               'people_found', 'notes', 'last_checked']
PEOPLE_FIELDS = ['firm_id', 'firm_name', 'person_name', 'title', 'level', 'location', 'source_url', 'notes', 'last_checked']
LEAD_FIELDS = ['firm_name', 'where', 'found_by', 'reason', 'notes', 'last_checked']
SRC_FIELDS = ['channel', 'source_name', 'url_or_query', 'date', 'pages_reviewed', 'firms_found', 'new_firms', 'notes']
RUN_FIELDS = ['phase', 'start', 'end', 'date', 'notes']

TIER_ORDER = {'Tier 1': 1, 'Tier 2': 2, 'Tier 3': 3, 'Adjacent': 4}
firms = sorted(firms, key=lambda x: (TIER_ORDER.get(x['tier'], 9), x['firm_name'].lower()))
people = sorted(people, key=lambda x: (x['firm_name'].lower(), {'Head': 0, 'Stand-in': 1, 'One down': 2}.get(x['level'], 3)))
leads = sorted(leads, key=lambda x: (x.get('reason', ''), x['firm_name'].lower()))

FONT = Font(name='Arial', size=10)
HFONT = Font(name='Arial', size=10, bold=True, color='FFFFFF')
HFILL = PatternFill('solid', fgColor='1F3864')
WIDTHS = {'firm_name': 34, 'aliases': 30, 'notes': 70, 'source_url': 50, 'other_sources': 50, 'website': 32,
          'size_source': 40, 'where': 50, 'url_or_query': 60, 'source_name': 40, 'title': 42, 'person_name': 22,
          'asset_class': 30, 'firm_type': 30, 'reason': 34, 'found_by': 14, 'aum': 28, 'size_band_units': 26,
          'utah_locations': 26, 'parent_company': 26, 'phase': 30, 'start': 20, 'end': 20}

def sheet(wb, name, fields, rows):
    ws = wb.create_sheet(name)
    ws.append(fields)
    for c in ws[1]:
        c.font, c.fill = HFONT, HFILL
        c.alignment = Alignment(vertical='center')
    for r in rows:
        ws.append([r.get(f, '') if r.get(f) is not None else '' for f in fields])
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = FONT
            c.alignment = Alignment(vertical='top', wrap_text=False)
    for i, f in enumerate(fields, 1):
        ws.column_dimensions[get_column_letter(i)].width = WIDTHS.get(f, 16)
    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = f"A1:{get_column_letter(len(fields))}{max(2, ws.max_row)}"
    return ws

wb = Workbook()
rm = wb.active
rm.title = 'Read Me'
sheet(wb, 'Firms', FIRM_FIELDS, firms)
sheet(wb, 'People', PEOPLE_FIELDS, people)
sheet(wb, 'Leads', LEAD_FIELDS, leads)
sheet(wb, 'Source Log', SRC_FIELDS, src)
sheet(wb, 'Run Log', RUN_FIELDS, run)

nF = len(firms) + 1
col = {f: get_column_letter(i + 1) for i, f in enumerate(FIRM_FIELDS)}
B = Font(name='Arial', size=10, bold=True)
lines = [
    (f'HCG SLC Multifamily Head of Asset Management - Target Firm List ({VER}, blind build)', None),
    ('Client', 'Huntley Consulting Group (Hanley Holcomb)'),
    ('Date locked', DATE),
    ('What this is', 'Exhaustive list of firms whose people are targets for a Head of Asset Management, Multifamily, Salt Lake City area search. Built only from public web sources (no CRM, no LinkedIn, no paid data). Every Firms row has at least one opened source URL.'),
    ('Search brief', 'Role: Head of AM (VP/SVP/Director), multifamily. Pool: AM Directors/VPs/senior AMs at MF owners, operators, investors, developers; regional AMs at national firms. Geography: Salt Lake, Utah, Davis, Weber, Summit counties. All sizes.'),
    ('', None),
    ('Tier definitions (as applied after checkpoint review)', None),
    ('Tier 1', 'MF owner/operator/investor/developer headquartered in the 5 counties (incl. syndicators, family offices, for-profit affordable developers; develop-to-sell developers kept per review).'),
    ('Tier 2', 'National/regional firm with an office or AM team in the area (incl. Bridge, acquired by Apollo, team remains).'),
    ('Tier 3', 'Out-of-area owner with a meaningful Utah MF portfolio and no local office. Bar tightened at review: 2+ Utah MF assets held or in development. Single-asset owners are on Leads.'),
    ('Adjacent', 'Third-party-only PMs, lenders with a local office, LIHTC syndicators, senior/student-only and BTR owners, and (per review) public/nonprofit affordable owners - kept but not a focus.'),
    ('', None),
    ('Counts', None),
    ('Firms (total)', f'=COUNTA(Firms!A2:A{nF})'),
]
for t in ['Tier 1', 'Tier 2', 'Tier 3', 'Adjacent']:
    lines.append((t, f'=COUNTIF(Firms!{col["tier"]}2:{col["tier"]}{nF},"{t}")'))
lines += [('People rows', f'=COUNTA(People!A2:A{len(people)+1})'),
          ('Leads rows', f'=COUNTA(Leads!A2:A{len(leads)+1})'),
          ('Firms Verified', f'=COUNTIF(Firms!{col["verification"]}2:{col["verification"]}{nF},"Verified")'),
          ('Firms Partial', f'=COUNTIF(Firms!{col["verification"]}2:{col["verification"]}{nF},"Partial")'),
          ('', None), ('Counts by firm type (contains)', None)]
for t in ['Owner-Operator', 'Developer', 'Fund Manager/PE', 'Syndicator', 'Family Office', 'Public REIT', 'Non-traded REIT',
          'Affordable Owner/Developer', 'Lender/Servicer', 'Property Manager', 'LIHTC Syndicator', 'Public/Nonprofit']:
    lines.append((t, f'=COUNTIF(Firms!{col["firm_type"]}2:{col["firm_type"]}{nF},"*{t}*")'))
lines += [('', None), ('Counts by found_by channel (contains)', None)]
for c in ['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'S10']:
    pat = f'"*{c}*"' if c != 'S1' else '"*S1"'  # S1 would also match S10
    if c == 'S1':
        lines.append((c, f'=COUNTIF(Firms!{col["found_by"]}2:{col["found_by"]}{nF},"*S1;*")+COUNTIF(Firms!{col["found_by"]}2:{col["found_by"]}{nF},"*S1")'))
    else:
        lines.append((c, f'=COUNTIF(Firms!{col["found_by"]}2:{col["found_by"]}{nF},{pat})'))
lines += [('', None),
          ('Tabs', 'Firms (sorted tier, then name - use in Recruiter), People, Leads (unconfirmed + notable rejects + single-asset owners), Source Log, Run Log.'),
          ('Notes', 'Size and AUM only where the firm publishes them (no estimates). "Partial" = some field came from a search snippet or is unconfirmed. Supporting files: data/s9_slco_apartment_parcel_owners.json (parcel sample), data/demoted_tier3.json.')]
for i, (a, b) in enumerate(lines, 1):
    rm.cell(i, 1, a).font = B if (b is None or i == 1) else FONT
    if b is not None:
        c = rm.cell(i, 2, b)
        c.font = FONT
        c.alignment = Alignment(wrap_text=True, vertical='top')
rm.column_dimensions['A'].width = 42
rm.column_dimensions['B'].width = 120

xlsx = os.path.join(OUT, f'HCG_SLC_Multifamily_AM_Firms_{VER}_{DATE}.xlsx')
wb.save(xlsx)
master = {'locked': DATE, 'firms': firms, 'people': people, 'leads': leads, 'source_log': src, 'run_log': run}
json.dump(master, open(os.path.join(OUT, f'HCG_SLC_Multifamily_AM_Firms_{VER}_{DATE}.json'), 'w'), indent=1, ensure_ascii=False)
print(xlsx)
