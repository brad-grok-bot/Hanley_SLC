#!/usr/bin/env python3
"""Step 5b: Form D 'Capital raise' signals (and, with --people, executive officers for thin local firms) using the curated
map metros/METRO_formd_map.json: [{"address": regex, "name": regex or null, "firm": exact firm_name}, ...].
Rule: new D filings (sold >= $1M or offering >= $5M/Indefinite) and D/A with >= $10M sold; latest filing per issuer.
Usage: formd_signals.py METRO [--people]"""
import csv, datetime, glob, json, os, re, sys, collections
from common import hcg, metro, wdir, WORK, ROOT
code = sys.argv[1]; m = metro(code)
fd = json.load(open(os.path.join(wdir(code), 'formd_issuers.json')))
MAP = json.load(open(os.path.join(ROOT, m['formd']['map_file'])))
firms = hcg.load('firms'); byname = {f['firm_name']: f['firm_id'] for f in firms}
miss = [x['firm'] for x in MAP if x['firm'] not in byname]
if miss: raise SystemExit('Map names not in database: ' + ', '.join(miss))
url = lambda r: f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{r['acc'].replace('-', '')}/"
def money(x):
    try: v = float(x)
    except Exception: return x or 'n/a'
    return f'${v/1e9:.2f}B' if v >= 1e9 else f'${v/1e6:.1f}M'
latest = {}
for r in fd:
    try: dt = datetime.datetime.strptime(r['date'], '%d-%b-%Y').date().isoformat()
    except ValueError: continue
    for x in MAP:
        if re.search(x['address'], r['street'].upper() + ' ' + r['name'].upper()) and (not x.get('name') or re.search(x['name'], r['name'])):
            k = (x['firm'], r['name'].lower())
            if k not in latest or dt > latest[k][0]: latest[k] = (dt, r)
            break
TAG = f'FORMD-{code}'; sig = [x for x in hcg.load('signals') if x['found_by'] != TAG]; per = collections.Counter()  # rerun replaces this metro's Form D rows
for (firm, _), (dt, r) in sorted(latest.items(), key=lambda x: x[1][0]):
    sold = float(r['sold']) if re.match(r'^[\d.]+$', r['sold'] or '') else 0
    off = float(r['offered']) if re.match(r'^[\d.]+$', r['offered'] or '') else 0
    if r['type'] == 'D/A' and sold < 10e6: continue
    if r['type'] == 'D' and sold < 1e6 and off < 5e6 and r['offered'] != 'Indefinite': continue
    hl = f"Form D {'new' if r['type'] == 'D' else 'amended'} offering: {r['name']} - offering {money(r['offered'])}, sold to date {money(r['sold'])}"
    hcg.add_signal(dict(firm_id=byname[firm], signal_type='Capital raise', date=dt, headline=hl, amount=money(r['sold']), source_url=url(r), found_by=TAG), sig, quiet=True)
    per[firm] += 1
hcg.save('signals', sig); print('capital-raise signals by firm:', per.most_common())
if '--people' in sys.argv:  # executive officers on the latest filing, local HQ firms with < 3 people; names only, never addresses
    people = hcg.load('people'); cnt = collections.Counter(p['firm_id'] for p in people); fmap = {f['firm_id']: f for f in firms}
    best = {}
    for (firm, _), (dt, r) in latest.items():
        fid = byname[firm]
        if cnt[fid] >= 3 or hcg.presence(fmap[fid], code) != 'HQ': continue
        if fid not in best or dt > best[fid][0]: best[fid] = (dt, r['acc'])
    accs = {acc: fid for fid, (dt, acc) in best.items()}; added = 0
    for f in glob.glob(os.path.join(WORK, '_formd', '*', '*', 'RELATEDPERSONS.tsv')):
        for r in csv.DictReader(open(f, encoding='latin-1'), delimiter='\t'):
            if r['ACCESSIONNUMBER'] not in accs or 'Executive Officer' not in ' '.join([r['RELATIONSHIP_1'], r['RELATIONSHIP_2'], r['RELATIONSHIP_3']]): continue
            nm = ' '.join(x.strip().title() for x in (r['FIRSTNAME'], r['LASTNAME']) if x.strip() and x.strip().upper() != 'N/A')
            if not re.match(r"^[A-Za-z'\-. ]{4,40}$", nm) or len(nm.split()) < 2: continue
            a = r['ACCESSIONNUMBER']; cik = [x['cik'] for x in fd if x['acc'] == a][0]
            hcg.upsert_person(dict(firm_id=accs[a], person_name=nm, title='Executive Officer (SEC Form D)', function='C-suite', seniority='Founder / Principal',
                                   source_url=f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{a.replace('-', '')}/", notes=f'Form D related person ({code})'), people, quiet=True)
            added += 1
    hcg.save('people', people); print('executive officers added', added)
