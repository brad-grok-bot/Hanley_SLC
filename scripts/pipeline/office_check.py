#!/usr/bin/env python3
"""Step 4: check 'Portfolio only' firms' own sites (home, contact, locations, offices, about) for an office address in the metro.
Prints candidates only; upgrade by hand with hcg.py firm '{"firm_name":..,"metro":CODE,"presence":"Office","_override":true,...}'.
Stops on any bot wall for that site (never retries or evades). Usage: office_check.py METRO [--all]
--all also checks firms with no presence in METRO yet (national firms already in the db from other metros)."""
import re, subprocess, sys, concurrent.futures as cf
from common import hcg, metro, BROWSER_UA
code = sys.argv[1]; m = metro(code)
CITY = '|'.join(re.escape(c) for c in sorted(m['cities'], key=len, reverse=True))
PAT = re.compile(rf"({CITY}),?\s*({m['state']}|{m['state_name']})\b")
ADDR = re.compile(r'office|suite|ste\.?|headquarter|street|st\.|ave|blvd|drive|parkway|\d{3,5} [NSEW]', re.I)
def get(u):
    r = subprocess.run(['curl', '-sL', '-m', '15', '-A', BROWSER_UA, '-o', '-', '-w', '\n%{http_code}', u], capture_output=True, text=True, errors='ignore').stdout
    return r.rsplit('\n', 1)[-1], r
def check(f):
    base = f['website'].rstrip('/'); hits = []
    for p in ['', '/contact', '/contact-us', '/locations', '/offices', '/our-offices', '/about', '/about-us']:
        c, h = get(base + p)
        if c in ('403', '429', '503') or re.search(r'Just a moment|Access denied|Checking your request', h[:3000], re.I): return f, 'BLOCKED', []
        if not c.startswith('2'): continue
        t = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h))
        hits = [(base + p, t[max(0, x.start()-120):x.end()+40]) for x in PAT.finditer(t) if ADDR.search(t[max(0, x.start()-120):x.end()+40])]
        if hits: break
    return f, '', hits[:2]
ALL = '--all' in sys.argv
todo = [f for f in hcg.load('firms') if f['website'] and (hcg.presence(f, code) == 'Portfolio only' or (ALL and hcg.presence(f, code) == 'None'))]
with cf.ThreadPoolExecutor(8) as ex:
    for f, b, h in ex.map(check, todo):
        if b or h: print(f['firm_id'], f['firm_name'], b, h)
print('checked', len(todo), '- property addresses are not offices; confirm before upgrading')
