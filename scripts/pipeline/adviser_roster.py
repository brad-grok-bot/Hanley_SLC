#!/usr/bin/env python3
"""Step 3: SEC investment-adviser roster (registered IA + exempt reporting advisers) -> advisers whose main office is in the
metro and who report real estate private funds. Gives new fund-manager firms and an AUM size proxy (gross private-fund assets).
Usage: adviser_roster.py METRO MMDDYY      (e.g. 120126 = the Dec 2026 monthly file; see the SEC 'Information about Registered
Investment Advisers and Exempt Reporting Advisers' page for the latest)   Out: work/METRO/adviser_re.json; prints matches vs database."""
import csv, glob, json, os, re, subprocess, sys
from common import hcg, metro, wdir, WORK, SEC_UA
code, mmddyy = sys.argv[1], sys.argv[2]; m = metro(code); cities = {c.lower() for c in m['cities']}
d = os.path.join(WORK, '_adviser'); os.makedirs(d, exist_ok=True)
BASE = 'https://www.sec.gov/files/investment/data/other/information-about-registered-investment-advisers-exempt-reporting-advisers/'
out = []
for kind in (f'ia{mmddyy}', f'ia{mmddyy}-exempt'):
    z = os.path.join(d, kind + '.zip')
    if not os.path.exists(z): subprocess.run(['curl', '-s', '-A', SEC_UA, '-o', z, BASE + kind + '.zip'])
    subprocess.run(['unzip', '-oq', z, '-d', os.path.join(d, kind)])
    for f in glob.glob(os.path.join(d, kind, '*.[cC][sS][vV]')):
        rd = csv.reader(open(f, encoding='latin-1')); h = next(rd); ix = {k: h.index(k) for k in h}
        for r in rd:
            if r[ix['Main Office State']] != m['state'] or r[ix['Main Office City']].strip().lower() not in cities: continue
            if r[ix['Any Real Estate Funds']].strip().upper() not in ('Y', 'YES'): continue
            try: gross = float(re.sub(r'[^0-9.]', '', r[ix['Total Gross Assets of Private Funds']]) or 0)
            except ValueError: gross = 0
            out.append(dict(type='ERA' if 'exempt' in kind else 'RIA', name=r[ix['Primary Business Name']], legal=r[ix['Legal Name']],
                            city=r[ix['Main Office City']], zip=r[ix['Main Office Postal Code']][:5], website=r[ix['Website Address']] if 'Website Address' in ix else '', re_funds=r[ix['Total number of Real Estate funds']], gross_private_fund_assets=gross))
out.sort(key=lambda x: -x['gross_private_fund_assets'])
json.dump(out, open(os.path.join(wdir(code), 'adviser_re.json'), 'w'), indent=1)
firms = hcg.load('firms')
for a in out:
    hit = hcg.find_firm(firms, dict(firm_name=a['name'].title(), aliases=a['legal'].title()))
    print(f"{a['type']} {a['name'][:40]:40} {a['city'][:16]:16} {a.get('zip','')} {a.get('website','')[:40]:40} RE funds {a['re_funds']:>3}  ${a['gross_private_fund_assets']/1e6:>9,.0f}M  ->", hit['firm_name'] if hit else 'NEW? check site, then add')
print(len(out), 'advisers with RE funds in', code, '| source page: https://www.sec.gov/data-research/sec-markets-data/information-about-registered-investment-advisers-exempt-reporting-adv')
