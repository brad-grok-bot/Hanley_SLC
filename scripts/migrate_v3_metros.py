#!/usr/bin/env python3
"""One-time, idempotent: move SLC-only presence fields (slc_presence, slc_locations, local_team) into firm['metros']['SLC']."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hcg
rows = hcg.load('firms'); n = 0
for r in rows:
    if 'slc_presence' in r:
        d = {'presence': r.pop('slc_presence'), 'locations': r.pop('slc_locations', ''), 'local_team': r.pop('local_team', '')}
        if not d['local_team']: d['local_team'] = 'Yes' if d['presence'] in ('HQ', 'Office') else 'No'
        r['metros'] = {'SLC': {k: v for k, v in d.items() if v}}; n += 1
    r.setdefault('metros', {})
    r['hq_metro'] = hcg.presence_metro(r.get('hq_city'), r.get('hq_state'))
    for k in list(r):
        if k not in hcg.FIRM_FIELDS: print('extra field', r['firm_id'], k)
hcg.save('firms', [{k: r.get(k, '') for k in hcg.FIRM_FIELDS} for r in rows])
print('migrated', n, 'firms to metros{}')
