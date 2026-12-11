#!/usr/bin/env python3
"""v2: executive officers named on each mapped sponsor's latest Form D (SEC RELATEDPERSONS), for firms with <3 people.
Stores name + 'Executive Officer (SEC Form D)' + filing URL. Never stores the related-person street address."""
import csv, glob, json, os, re, sys, collections
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import hcg
FD = '/tmp/claude-0/s/499092863914/scratchpad/fd'
sig = hcg.load('signals'); firms = {f['firm_id']: f for f in hcg.load('firms')}
people = hcg.load('people'); cnt = collections.Counter(p['firm_id'] for p in people)
latest = {}
for s in sig:
    if s['found_by'] == 'V2-FORMD' and (s['firm_id'] not in latest or s['date'] > latest[s['firm_id']]['date']): latest[s['firm_id']] = s
want = {}
for fid, s in latest.items():
    if cnt[fid] >= 3 or hcg.presence(firms[fid], 'SLC') != 'HQ': continue
    acc = s['source_url'].rstrip('/').split('/')[-1]
    want[acc[:10] + '-' + acc[10:12] + '-' + acc[12:]] = (fid, s['source_url'])
rel = collections.defaultdict(list)
for f in glob.glob(FD + '/*/*/RELATEDPERSONS.tsv'):
    for r in csv.DictReader(open(f, encoding='latin-1'), delimiter='\t'):
        if r['ACCESSIONNUMBER'] in want: rel[r['ACCESSIONNUMBER']].append(r)
added = 0
for acc, (fid, url) in want.items():
    for r in rel.get(acc, []):
        roles = ' '.join([r['RELATIONSHIP_1'], r['RELATIONSHIP_2'], r['RELATIONSHIP_3']])
        if 'Executive Officer' not in roles: continue
        nm = ' '.join(x.strip().title() for x in (r['FIRSTNAME'], r['LASTNAME']) if x.strip() and x.strip().upper() != 'N/A')
        if not re.match(r"^[A-Za-z'\-. ]{4,40}$", nm) or len(nm.split()) < 2: continue
        hcg.upsert_person(dict(firm_id=fid, person_name=nm, title='Executive Officer (SEC Form D)', function='C-suite',
                               seniority='Founder / Principal', source_url=url, notes='V2 Form D related person; title per filing role only'), people, quiet=True)
        added += 1
hcg.save('people', people)
print('form D executive officers added', added, 'across', len({v[0] for v in want.values()}), 'firms')
