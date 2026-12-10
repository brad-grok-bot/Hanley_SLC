#!/usr/bin/env python3
"""v2: SEC Form D (quarterly data sets 2025Q1-2026Q3, Utah primary issuers).
1) adds Utah sponsors not yet in the database; 2) writes 'Capital raise' signals for mapped firms."""
import json, re, sys, os, collections
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import hcg
fd = json.load(open('/tmp/claude-0/s/499092863914/scratchpad/fd/ut_all_formd.json'))
def url(r): return f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{r['acc'].replace('-', '')}/"
def first(pat):
    for r in fd:
        if re.search(pat, r['name']): return r
NEWF = [
 ('The Cynosure Group', 'Salt Lake City', 'Family Office; Fund Manager / PE', 'Diversified', r'^Cynosure Investment Partners', 'SLC multi-family office (111 S Main Ste 2350); SEC adviser roster: ~$3.5B private-fund assets incl. 3 real estate funds; private credit and co-invest funds. RE strategy not confirmed.'),
 ('TRC Asset Management', 'Draper', 'Fund Manager / PE; Syndicator', 'Diversified', r'^TRC Aria', 'Draper; ~30+ Form D property LLCs (TRC Aria Lake, Bedford, Belmont, Hallmark Station...) for out-of-state assets. Property type not confirmed.'),
 ('Axia Partners', 'Lehi', 'Fund Manager / PE; Developer', 'Diversified', r'^Axia Distressed', 'Lehi; Axia Value Development Fund, Axia Talus Development, Distressed Opportunity Fund III (Form D).'),
 ('Sandlot Partners', 'Orem', 'Fund Manager / PE', 'Diversified', r'^Sandlot LivAway', 'Orem PE/RIA (~$908M private-fund assets, 1 RE fund per SEC roster); Sandlot LivAway Real Estate SPV II. Leading Nu Skin take-private (Dec 2026).'),
 ('Keystone Real Estate', 'Salt Lake City', 'Lender / Debt Fund; Non-traded REIT / DST', 'RE debt', r'^Keystone Real Estate Lending', '60 E South Temple Ste 2100; Keystone Real Estate Investment Trust and Keystone Real Estate Lending Fund (Form D 2025).'),
 ('My Prosper Team', 'Lehi', 'Syndicator', 'Diversified', r'^Prosper RED IX', 'Prosper RED I-IX funds (3200 Club House Dr, Lehi); small (~$37M RE fund assets per SEC roster).'),
 ('West77 Partners', 'Lehi', 'Owner-Operator; Developer', 'Hospitality', r'^West77', 'Lehi; affordable extended-stay hotel portfolios (West77 Economy Extended Stay Portfolio VI).'),
]
rows = hcg.load('firms')
for name, city, bm, ac, pat, note in NEWF:
    r = first(pat)
    hcg.upsert_firm(dict(firm_name=name, slc_presence='HQ', hq_city=city, hq_state='UT', business_model=bm, asset_classes=ac,
                         local_team='Yes', multifamily_focus='Unknown', source_url=url(r), found_by='V2-FORMD', notes='V2 (Form D): ' + note), rows)
hcg.save('firms', rows)
byname = {f['firm_name']: f['firm_id'] for f in rows}
# issuer -> firm mapping (address or name), curated from the address clusters
MAP = [
 (r'SEGO LILY', None, 'Bridge Investment Group'), (r'1245 BRICKYARD', None, 'Cottonwood Communities'),
 (r'FORT UNION', r'^Stellar', 'Stellar Senior Living'), (r'1240 E(AST|\.)? 2100', None, 'Sundance Bay'),
 (r'2600 N(ORTH)? ASHTON', None, 'Reef Capital Partners'), (r'(2[67]00 EXECUTIVE PARKWAY|4376 FORESTDALE)', None, 'Mercatus Partners'),
 (r'2795 EAST COTTONWOOD', None, 'Extra Space Storage'), (r'POWDER RIDGE', None, 'High Boy Ventures'),
 (r'4956 N(ORTH)? 300 W', None, 'Peak Capital Partners'), (r'11820 S(OUTH)? STATE|4655 S 2300 E', r' NR\b', 'NorthRock Companies'),
 (r'TRIUMPH|DIGITAL', r'\b168\b', 'Silver Lands Management'), (r'SUNSET STREAM', None, 'TRC Asset Management'),
 (r'CLUB HOUSE', r'^Prosper', 'My Prosper Team'), (r'60 EAST SOUTH TEMPLE', r'^Keystone', 'Keystone Real Estate'),
 (r'WOODBURY', None, 'Woodbury Corporation'), (r'THANKSGIVING', r'^Axia', 'Axia Partners'),
 (r'.', r'^Sandlot', 'Sandlot Partners'), (r'.', r'^West77', 'West77 Partners'), (r'RIVERWOODS', r'^Wasatch', 'The Wasatch Group'),
 (r'.', r'^Cynosure', 'The Cynosure Group'), (r'.', r'^Peak Multifamily', 'Peak Capital Partners'),
]
sig = hcg.load('signals'); latest = {}
for r in fd:
    if not re.match(r'\d{2}-[A-Z]{3}-20(25|26)', r['date']): continue
    for apat, npat, firm in MAP:
        if re.search(apat, r['street'].upper() + ' ' + r['name'].upper()) and (npat is None or re.search(npat, r['name'])):
            key = (firm, r['name'].lower())
            import datetime
            dt = datetime.datetime.strptime(r['date'], '%d-%b-%Y').date().isoformat()
            if key not in latest or dt > latest[key][0]: latest[key] = (dt, r)
            break
def money(x):
    try: v = float(x)
    except Exception: return x or 'n/a'
    return f'${v/1e9:.2f}B' if v >= 1e9 else f'${v/1e6:.1f}M'
n = 0
per = collections.Counter()
for (firm, _), (dt, r) in sorted(latest.items(), key=lambda x: x[1][0]):
    sold = float(r['sold']) if re.match(r'^[\d.]+$', r['sold'] or '') else 0
    if r['type'] == 'D/A' and sold < 10e6: continue
    if r['type'] == 'D' and sold < 1e6 and not (re.match(r'^[\d.]+$', r['offered'] or '') and float(r['offered']) >= 5e6) and r['offered'] != 'Indefinite':
        continue
    kind = 'new offering' if r['type'] == 'D' else 'amended offering'
    hl = f"Form D {kind}: {r['name']} - offering {money(r['offered'])}, sold to date {money(r['sold'])}"
    hcg.add_signal(dict(firm_id=byname[firm], signal_type='Capital raise', date=dt, headline=hl,
                        amount=money(r['sold']), source_url=url(r), found_by='V2-FORMD'), sig, quiet=True)
    per[firm] += 1; n += 1
hcg.save('signals', sig)
print('signals', n); print(per.most_common())
hcg.save('sources', hcg.load('sources') + [dict(channel='V2-FORMD', source_name='SEC Form D quarterly data sets (2025Q1-2026Q3), Utah primary issuers',
   url_or_query='https://www.sec.gov/data-research/sec-markets-data/form-d-data-sets', pages_reviewed='1,418 UT issuer filings; 279 real-estate-ish; 112 address clusters',
   firms_found=str(len(NEWF)), new_firms=str(len(NEWF)), notes='Address clustering ties SPV issuers to sponsors. Signals = new D filings and D/A with >=$10M sold, latest per issuer. Free, no block.', date=hcg.TODAY)])
