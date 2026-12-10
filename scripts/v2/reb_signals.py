#!/usr/bin/env python3
"""v2: deal signals (Growth / Exit / New project / Capital raise / M&A) from Western Real Estate Business Utah posts, 2024+."""
import json, re, sys, os, collections
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import hcg
d = json.load(open('/tmp/claude-0/s/499092863914/scratchpad/v2/reb_ut.json'))
firms = hcg.load('firms'); sig = [x for x in hcg.load('signals') if x['found_by'] != 'V2-REB']
BAD_ALIAS = {'bridge', 'peak', 'domain', 'hines', 'lowe', 'magna', 'colmena', 'vesta', 'crg', 'mcre', 'seg', 'hgi', 'zrp', 'pgim'}
GENERIC = {'wasatch', 'highland', 'summit', 'pacific', 'mountain', 'alpine', 'canyon', 'cottonwood', 'gardner', 'flagship', 'keystone', 'longpoint', 'westcore', 'stellar', 'triton', 'lotus', 'boulder'}
pats = []
for f in firms:
    names = [f['firm_name']] + hcg.splitset(f['aliases'])
    alts = []
    for n in names:
        n2 = re.sub(r'\s*\(.*?\)', '', n).strip()
        n2 = re.sub(r'^The ', '', n2)
        core = re.sub(r'\s+(Inc\.?|LLC|Corp\.?|Corporation|Companies|Company|Cos\.?|Group)$', '', n2)
        for x in {n2, core}:
            generic = len(x.split()) == 1 and x.lower() in GENERIC
            if len(x) >= 5 and x.lower() not in BAD_ALIAS and not generic: alts.append(re.escape(x))
    if alts: pats.append((f, re.compile(r'\b(?:' + '|'.join(sorted(set(alts), key=len, reverse=True)) + r')\b')))
def kind(title, lead):
    t = title
    if re.search(r'Agrees to Acquire|Merges|to Acquire .* for \$[\d.]+B|Acquisition of .*(Group|Inc)', t): return 'M&A'
    if re.search(r'\b(Sells|Divests|Sold|Disposition)\b', t): return 'Exit / Sale'
    if re.search(r'\b(Acquires?|Buys?|Purchases?|Adds)\b', t): return 'Growth'
    if re.search(r'\b(Receives?|Secures?|Obtains?|Closes?)\b.*\b(Financing|Loan|Bonds?|Refinancing|Equity)\b|Equity Placement|Arranges .*(Financing|Loan|Equity)', t): return 'Capital raise'
    if re.search(r'Break(s)? Ground|Develop|Plans|Completes|Opens|Begins|Starts|Launch|Nears Completion|Delivers|Spec', t): return 'New project'
    return None
def role(k, title, zone, name):
    nm = re.escape(name)
    if k not in ('Growth', 'Exit / Sale'): return k
    subj = re.match(r'^(?:[A-Z][\w.&\'-]*,?\s+){0,6}?' + nm, title) and title.find(name) < 40 and re.search(nm + r'[^,]{0,60}\b(Acquires?|Buys?|Purchases?|Sells|Divests|Adds)', title)
    if subj: return 'Exit / Sale' if re.search(nm + r'[^,]{0,60}\b(Sells|Divests)', title) else 'Growth'
    if re.search(r'(seller|sold by|from|divest\w*|disposition)\W+(?:[\w.,&\'-]+\W+){0,8}?' + nm, zone, re.I) or re.search(nm + r'\W+(?:[\w.,&\'-]+\W+){0,8}?(has sold|sold|has completed the sale|divested)', zone, re.I):
        return 'Exit / Sale'
    if re.search(r'(buyer|acquired by|purchased by|to)\W+(?:[\w.,&\'-]+\W+){0,8}?' + nm, zone, re.I) or re.search(nm + r'\W+(?:[\w.,&\'-]+\W+){0,10}?(has acquired|has purchased|acquired|purchased|bought)', zone, re.I):
        return 'Growth'
    return k
FIX = {('Newport National Corp.', '2026-09-02'): 'Growth'}  # reacquisition by JV (manual review)
n = collections.Counter()
for o in d:
    if o['date'] < '2024-01-01': continue
    k = kind(o['title'], o['text'][:600])
    if not k: continue
    zone = o['title'] + ' ' + o['text'][:700]
    for f, p in pats:
        m = p.search(zone)
        if not m: continue
        # in-text mentions must be a principal role, not a broker/lender bystander
        if not p.search(o['title']) and not re.search(r'(seller|buyer|developer|owner|sponsor|borrower|joint venture|partnership|acquired|purchased|based)', zone[max(0, m.start()-160):m.end()+160], re.I):
            continue
        k2 = FIX.get((f['firm_name'], o['date'][:10]), role(k, o['title'], zone, m.group(0)))
        hcg.add_signal(dict(firm_id=f['firm_id'], signal_type=k2, date=o['date'][:10], headline=o['title'], amount=(re.search(r'\$[\d.,]+\s?[MB]', o['title']) or [''])[0],
                            source_url=o['url'], found_by='V2-REB'), sig, quiet=True)
        n[k2] += 1
hcg.save('signals', sig)
print(n)
srcs = [x for x in hcg.load('sources') if x['channel'] != 'V2-REB']
hcg.save('sources', srcs + [dict(channel='V2-REB', source_name='Western Real Estate Business (rebusinessonline.com) WordPress API, Utah posts 2021-2026',
   url_or_query='https://rebusinessonline.com/wp-json/wp/v2/posts/?search=Utah (+Salt Lake, Provo, Ogden, Lehi, Park City)', pages_reviewed='355 Utah posts',
   firms_found='~70', new_firms='57', notes='Best free all-asset-class deal source found. robots.txt allows all. Covers industrial/retail/office/self-storage/seniors/hotel buyers, sellers, developers; signals from 2024+.', date=hcg.TODAY)])
