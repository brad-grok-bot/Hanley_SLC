#!/usr/bin/env python3
"""OC placement pass (run after the add/verify scripts): a firm whose HQ city is an OC city gets hq_metro 'OC'.
Firms first created in another metro's build (e.g. Warmington, Greenlaw from LA's REB pull) carry hq_metro 'CA-other', which
the engine never overwrites, so their OC region fell to 'OC, area not confirmed'. Also: an OC 'HQ' row whose source says
'Orange County-based' with no city (blank hq_city / hq_metro) gets hq_metro 'OC', hq_state 'CA'; the city stays blank and the region
stays 'OC, area not confirmed' (otherwise the workbook counts them as 'HQ elsewhere in California'). Prints every change."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
cities = {c.lower() for c in json.load(open(os.path.join(ROOT, 'metros', 'OC.json')))['cities']}
firms = hcg.load('firms'); n = 0
for f in firms:
    if (f.get('hq_city') or '').strip().lower() in cities and f.get('hq_metro') != 'OC' and (f.get('hq_state') or 'CA') == 'CA':
        print(f['firm_name'], f.get('hq_city'), f.get('hq_metro'), '-> OC', '| OC presence:', hcg.presence(f, 'OC')); f['hq_metro'] = 'OC'; n += 1
    elif (hcg.presence(f, 'OC') == 'HQ' and not (f.get('hq_city') or '').strip() and not f.get('hq_metro')
          and 'OC HQ, city not stated' in (f.get('notes') or '')):
        print(f['firm_name'], '(Orange County-based, city not stated) -> OC'); f['hq_metro'] = 'OC'; f['hq_state'] = 'CA'; n += 1
hcg.save('firms', firms); print('hq_metro set to OC:', n)
