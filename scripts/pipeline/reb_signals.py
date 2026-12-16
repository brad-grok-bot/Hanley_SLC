#!/usr/bin/env python3
"""Step 5a: deal signals (Growth / Exit / New project / Capital raise / M&A) from the metro's REB posts since --since.
Matches every firm in the database (any metro). Manual role fixes: metros/METRO_signal_fixes.json {"Firm|YYYY-MM-DD": "Growth"} ("DROP" removes the row).
Usage: reb_signals.py METRO [--since 2024-01-01]"""
import json, os, re, sys, collections
from common import hcg, metro, wdir, ROOT
code = sys.argv[1]; since = sys.argv[sys.argv.index('--since') + 1] if '--since' in sys.argv else '2024-01-01'
metro(code); d = json.load(open(os.path.join(wdir(code), 'reb_metro.json')))
fx = os.path.join(ROOT, 'metros', f'{code}_signal_fixes.json'); FIX = json.load(open(fx)) if os.path.exists(fx) else {}
TAG = f'REB-{code}'
firms = hcg.load('firms'); sig = [x for x in hcg.load('signals') if x['found_by'] != TAG]
BAD_ALIAS = {'bridge', 'peak', 'domain', 'hines', 'lowe', 'magna', 'colmena', 'vesta', 'crg', 'mcre', 'seg', 'hgi', 'zrp', 'pgim'}
GENERIC = {'wasatch', 'highland', 'summit', 'pacific', 'mountain', 'alpine', 'canyon', 'cottonwood', 'gardner', 'flagship', 'keystone',
           'longpoint', 'westcore', 'stellar', 'triton', 'lotus', 'boulder', 'irvine', 'austin', 'orange', 'newport', 'capitol', 'lone star',
           'welcome', 'relevant', 'champion', 'element', 'positive', 'universe'}
pats = []
for f in firms:
    alts = []
    for n in [f['firm_name']] + hcg.splitset(f['aliases']):
        n2 = re.sub(r'^The ', '', re.sub(r'\s*\(.*?\)', '', n).strip())
        core = re.sub(r'\s+(Inc\.?|LLC|Corp\.?|Corporation|Companies|Company|Cos\.?|Group)$', '', n2)
        for x in {n2, core}:
            if len(x) >= 5 and x.lower() not in BAD_ALIAS and not (len(x.split()) == 1 and x.lower() in GENERIC): alts.append(re.escape(x))
    if alts: pats.append((f, re.compile(r'\b(?:' + '|'.join(sorted(set(alts), key=len, reverse=True)) + r')\b')))
def kind(t):
    if re.search(r'Agrees to Acquire|Merges|to Acquire .* for \$[\d.]+B', t): return 'M&A'
    if re.search(r'\b(Sells|Divests|Sold|Disposition)\b', t): return 'Exit / Sale'
    if re.search(r'\b(Acquires?|Buys?|Purchases?|Adds)\b', t): return 'Growth'
    if re.search(r'\b(Receives?|Secures?|Obtains?|Closes?)\b.*\b(Financing|Loan|Bonds?|Refinancing|Equity)\b|Equity Placement|Arranges .*(Financing|Loan|Equity)', t): return 'Capital raise'
    if re.search(r'Break(s)? Ground|Develop|Plans|Completes|Opens|Begins|Starts|Launch|Nears Completion|Delivers|Spec', t): return 'New project'
def role(k, title, zone, name):
    nm = re.escape(name)
    if k not in ('Growth', 'Exit / Sale'): return k
    if title.find(name) < 40 and re.search(nm + r'[^,]{0,60}\b(Acquires?|Buys?|Purchases?|Sells|Divests|Adds)', title):
        return 'Exit / Sale' if re.search(nm + r'[^,]{0,60}\b(Sells|Divests)', title) else 'Growth'
    if re.search(r"(seller|sold by|from|divest\w*|disposition)\W+(?:[\w.,&'-]+\W+){0,8}?" + nm, zone, re.I) or re.search(nm + r"\W+(?:[\w.,&'-]+\W+){0,8}?(has sold|sold|has completed the sale|divested)", zone, re.I): return 'Exit / Sale'
    if re.search(r"(buyer|acquired by|purchased by|to)\W+(?:[\w.,&'-]+\W+){0,8}?" + nm, zone, re.I) or re.search(nm + r"\W+(?:[\w.,&'-]+\W+){0,10}?(has acquired|has purchased|acquired|purchased|bought)", zone, re.I): return 'Growth'
    return k
n = collections.Counter()
for o in d:
    if o['date'] < since: continue
    k = kind(o['title'])
    if not k: continue
    zone = o['title'] + ' ' + o['text'][:700]
    for f, p in pats:
        mm = p.search(zone)
        if not mm: continue
        if not p.search(o['title']) and not re.search(r'(seller|buyer|developer|owner|sponsor|borrower|joint venture|partnership|acquired|purchased|based)', zone[max(0, mm.start()-160):mm.end()+160], re.I): continue
        k2 = FIX.get(f"{f['firm_name']}|{o['date'][:10]}", role(k, o['title'], zone, mm.group(0)))
        if k2 == 'DROP': continue  # reviewed: firm only named as lender, PM, prior owner or a false name match
        hcg.add_signal(dict(firm_id=f['firm_id'], signal_type=k2, date=o['date'][:10], headline=o['title'],
                            amount=(re.search(r'\$[\d.,]+\s?[MB]', o['title']) or [''])[0], source_url=o['url'], found_by=TAG), sig, quiet=True)
        n[k2] += 1
hcg.save('signals', sig); print(code, dict(n), '-> review Growth/Exit rows by hand; put corrections in', fx)
