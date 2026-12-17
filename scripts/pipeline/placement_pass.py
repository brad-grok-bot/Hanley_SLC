#!/usr/bin/env python3
"""Placement pass for any metro (generic form of scripts/metros/OC/placement_pass.py; run after the add/verify scripts):
a firm whose HQ city is one of the metro's cities (same state) gets hq_metro = METRO. Firms first created in another metro's build
carry e.g. hq_metro 'CA-other', which the engine never overwrites. Prints every change.
Usage: placement_pass.py METRO"""
import sys
from common import hcg, metro
code = sys.argv[1]; m = metro(code)
cities = {c.lower() for c in m['cities']}
firms = hcg.load('firms'); n = 0
for f in firms:
    if (f.get('hq_city') or '').strip().lower() in cities and f.get('hq_metro') != code and (f.get('hq_state') or m['state']) == m['state']:
        print(f['firm_name'], f.get('hq_city'), f.get('hq_metro'), '->', code, '|', code, 'presence:', hcg.presence(f, code)); f['hq_metro'] = code; n += 1
hcg.save('firms', firms); print(f'hq_metro set to {code}:', n)
