#!/usr/bin/env python3
"""Step 2b: SEC Form D quarterly data sets -> real-estate issuers in the metro, clustered by street address (to tie SPVs to sponsors).
Usage: formd_pull.py METRO      (quarters and states come from metros/METRO.json; zips are cached in work/_formd and shared by all metros)
Out: work/METRO/formd_issuers.json (all metro issuers, any industry) and formd_clusters.txt (real-estate address clusters to review)."""
import csv, glob, json, os, re, subprocess, collections
import sys
from common import metro, wdir, WORK, SEC_UA
code = sys.argv[1]; m = metro(code); out = wdir(code); fd = os.path.join(WORK, '_formd'); os.makedirs(fd, exist_ok=True)
for q in m['formd']['quarters']:
    z = os.path.join(fd, f'{q}_d.zip')
    if not os.path.exists(z) or os.path.getsize(z) < 1_000_000:
        for base in ('structureddata', 'datastandardsinnovation'):  # SEC moved the path in 2026
            subprocess.run(['curl', '-s', '-A', SEC_UA, '-o', z, f'https://www.sec.gov/files/{base}/data/form-d-data-sets/{q}_d.zip'])
            if os.path.getsize(z) > 1_000_000: break
        subprocess.run(['unzip', '-oq', z, '-d', os.path.join(fd, q)])
cities = {c.lower() for c in m['cities']}; states = set(m['formd']['states'])
RE_IG = {'Other Real Estate', 'REITS and Finance', 'Commercial', 'Residential', 'Construction'}
RE_NAME = re.compile(r'real estate|realty|propert|apartment|residential|multifamily|housing|industrial|land|REIT|DST|opportunity zone|QOZ|income fund|development|storage|hotel|hospitality', re.I)
rows = []
for d in sorted(glob.glob(os.path.join(fd, '*', '*') + '/')):
    if not os.path.exists(d + 'ISSUERS.tsv'): continue
    sub = {r['ACCESSIONNUMBER']: r for r in csv.DictReader(open(d + 'FORMDSUBMISSION.tsv', encoding='latin-1'), delimiter='\t')}
    off = {r['ACCESSIONNUMBER']: r for r in csv.DictReader(open(d + 'OFFERING.tsv', encoding='latin-1'), delimiter='\t')}
    for r in csv.DictReader(open(d + 'ISSUERS.tsv', encoding='latin-1'), delimiter='\t'):
        if r['IS_PRIMARYISSUER_FLAG'] != 'YES' or r['STATEORCOUNTRY'] not in states: continue
        if not m['formd'].get('all_cities_in_state') and r['CITY'].strip().lower() not in cities: continue
        o = off.get(r['ACCESSIONNUMBER'], {}); s = sub.get(r['ACCESSIONNUMBER'], {})
        rows.append(dict(acc=r['ACCESSIONNUMBER'], cik=r['CIK'], name=r['ENTITYNAME'], street=(r['STREET1'] + ' ' + r['STREET2']).strip(), city=r['CITY'],
                         ig=o.get('INDUSTRYGROUPTYPE', ''), date=s.get('FILING_DATE', ''), type=s.get('SUBMISSIONTYPE', ''),
                         offered=o.get('TOTALOFFERINGAMOUNT', ''), sold=o.get('TOTALAMOUNTSOLD', '')))
json.dump(rows, open(f'{out}/formd_issuers.json', 'w'), indent=0)
re_rows = [r for r in rows if r['ig'] in RE_IG or (r['ig'] == 'Pooled Investment Fund' and RE_NAME.search(r['name']))]
g = collections.defaultdict(list)
for r in re_rows:
    key = re.sub(r'\W+', ' ', re.split(r' STE| SUITE|#', r['street'].upper())[0]).strip() + ' | ' + r['city'].upper()
    g[key].append(r)
with open(f'{out}/formd_clusters.txt', 'w') as fh:
    for k, v in sorted(g.items(), key=lambda x: -len(x[1])):
        fh.write(f"{len(v):3d}  {k} :: " + ' / '.join(sorted({x['name'] for x in v})[:6])[:300] + '\n')
print(f'{code}: {len(rows)} metro issuers, {len(re_rows)} real-estate, {len(g)} address clusters -> {out}/formd_clusters.txt')
