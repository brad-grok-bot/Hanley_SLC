#!/usr/bin/env python3
"""Step 2c: SEC EDGAR public filers (REITs and real estate SICs) whose business address is in the metro.
Uses the browse-edgar company lists (State=<state>, SIC 6798/6500/6510/6512/6513/6531/6552; cached Atom XML in work/_edgar) and
each CIK's submissions JSON (data.sec.gov, cached), keeping filers with a 10-K/10-Q/20-F/N-2 since --since and a business address city
in the metro. Generic SEC UA only. Review every row: brokers, mortgage lenders and shells are excluded by hand.
Usage: edgar_filers.py METRO [--since 2025-01-01]   -> work/METRO/edgar_<metro>.json"""
import json, os, re, subprocess, sys, time
from common import metro, wdir, WORK, SEC_UA
code = sys.argv[1]; m = metro(code); since = sys.argv[sys.argv.index('--since') + 1] if '--since' in sys.argv else '2025-01-01'
st = m['state']; ed = os.path.join(WORK, '_edgar'); os.makedirs(ed, exist_ok=True)
SICS = ['6798', '6500', '6510', '6512', '6513', '6531', '6552']
FORMS = {'10-K', '10-Q', '20-F', '40-F', 'N-2', '10-K405', 'S-11'}


def get(url, fn):
    if not os.path.exists(fn) or os.path.getsize(fn) < 200:
        subprocess.run(['curl', '-s', '-m', '40', '-A', SEC_UA, '-o', fn, url]); time.sleep(0.15)
    return open(fn, encoding='latin-1').read()


ciks = {}
for sic in SICS:
    for start in range(0, 2000, 100):
        x = get(f'https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&State={st}&SIC={sic}&type=&dateb=&owner=include&start={start}&count=100&output=atom',
                os.path.join(ed, f'{st}_sic{sic}_{start}.xml'))
        found = re.findall(r'<cik>(\d+)</cik>\s*<name>(.*?)</name>', x)
        for c, n in found: ciks[c] = (n, sic)
        if len(found) < 100: break
cities = {c.lower() for c in m['cities']}
out = []
for c, (n, sic) in sorted(ciks.items()):
    try: j = json.loads(get(f'https://data.sec.gov/submissions/CIK{c}.json', os.path.join(ed, f'CIK{c}.json')))
    except Exception: continue
    a = (j.get('addresses') or {}).get('business') or {}
    if (a.get('city') or '').strip().lower() not in cities or (a.get('stateOrCountry') or '') != st: continue
    r = j.get('filings', {}).get('recent', {})
    last = max([d for f, d in zip(r.get('form', []), r.get('filingDate', [])) if f in FORMS] or [''])
    if last < since: continue
    out.append(dict(cik=c, name=j.get('name') or n, sic=j.get('sicDescription') or sic, street=a.get('street1') or '', city=a.get('city'),
                    zip=(a.get('zipCode') or '')[:5], last=last, tickers=j.get('tickers') or [], website=j.get('website') or ''))
json.dump(out, open(os.path.join(wdir(code), f'edgar_{code.lower()}.json'), 'w'), indent=1)
for o in out: print(f"{o['cik']} {o['name'][:45]:45} {o['city']:16} {o['zip']} {o['last']} {','.join(o['tickers'])} {o['sic'][:30]}")
print(len(ciks), 'CA RE filers checked |', len(out), 'in', code, 'with periodic filings since', since)
