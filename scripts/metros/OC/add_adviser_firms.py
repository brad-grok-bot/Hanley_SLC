#!/usr/bin/env python3
"""OC step 3: SEC adviser roster (Dec 2026 IA + ERA files, work/OC/adviser_re.json): 11 real estate fund advisers with main office
in Orange County. Adds AUM (gross private-fund assets) to matched firms; adds FPA Multifamily as an OC office (site lists an Irvine
office at 2082 Michelson Dr among several US offices; HQ not stated -> left blank).
Excluded: Beacon Pointe Advisors (wealth manager; 2 incidental RE funds). LinkedIn/social URLs in the SEC file are never stored."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
A = {a['name']: a for a in json.load(open(os.path.join(ROOT, 'work', 'OC', 'adviser_re.json')))}
SEC = 'https://www.sec.gov/data-research/sec-markets-data/information-about-registered-investment-advisers-exempt-reporting-advisers'
def band(v):
    return 'XL ($10B+ AUM)' if v >= 10e9 else 'L ($2B–10B AUM)' if v >= 2e9 else 'M ($500M–2B AUM)' if v >= 5e8 else 'S (<$500M AUM)'
BAD = ('linkedin', 'facebook', 'instagram', 'x.com', 'twitter', 'pinterest', 'youtube')
MATCH = [('SABAL INVESTMENT ADVISORS, LLC', 'Sabal Investment Holdings'), ('AVANATH CAPITAL MANAGEMENT, LLC', 'Avanath Capital Management'),
         ('CAPROCK PARTNERS MANAGEMENT, INC.', 'CapRock Partners'), ('PRESERVATION EQUITY FUND ADVISORS, LLC', 'Preservation Equity Fund Advisors'),
         ('CWS CAPITAL PARTNERS LLC', 'CWS Capital Partners'), ('KAIROS', 'Kairos Investment Management Company'),
         ('REVITATE FUND ADVISOR LLC', 'Revitate'), ('WILSHIRE FINANCE PARTNERS, INC.', 'Wilshire Finance Partners'),
         ('BUCHANAN STREET PARTNERS, L.P.', 'Buchanan Street Partners')]
firms = hcg.load('firms')
a = A['FPA REAL ESTATE ADVISERS GROUP, LLC']; v = a['gross_private_fund_assets']
hcg.upsert_firm(dict(firm_name='FPA Multifamily', metro='OC', presence='Office', locations='Irvine', website='https://www.fpamultifamily.com',
                     business_model='Fund Manager / PE; Owner-Operator', asset_classes='Multifamily', aliases='FPA Real Estate Advisers Group',
                     size_aum=f"${v/1e6:,.0f}M gross private-fund assets (SEC {a['type']}, Dec 2026)", size_band=band(v), size_source=SEC,
                     source_url='https://www.fpamultifamily.com', other_sources=SEC, found_by='SEC-ADV-OC',
                     notes=f"OC adviser roster: SEC main office Irvine {a['zip']}; site lists Irvine office 2082 Michelson Dr 4th Fl; FPA Apartment Opportunity Trust IX (Form D) same address. {a['re_funds']} RE funds."), firms, quiet=True)
for sec, name in MATCH:
    a = A[sec]; v = a['gross_private_fund_assets']; f = hcg.find_firm(firms, dict(firm_name=name))
    if not f: raise SystemExit('missing ' + name)
    rec = dict(firm_name=f['firm_name'], metro='OC', presence='HQ', found_by='SEC-ADV-OC', other_sources=SEC)
    if not f.get('size_aum') or 'SEC' in f.get('size_aum', ''):
        rec.update(size_aum=f"${v/1e6:,.0f}M gross private-fund assets (SEC {a['type']}, Dec 2026)", size_band=band(v), size_source=SEC)
    w = (a.get('website') or '').lower()
    if w and not f.get('website') and not any(x in w for x in BAD): rec['website'] = w
    hcg.upsert_firm(rec, firms, quiet=True)
    if f.get('verification') != 'Verified': f['verification'] = 'Verified'
hcg.save('firms', firms); print('advisers matched', len(MATCH), '+ FPA Multifamily office')
