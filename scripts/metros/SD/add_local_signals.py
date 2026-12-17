#!/usr/bin/env python3
"""SD step 7b: BD signals from The Registry SoCal headlines (work/SD/wp_registry.json, WP API; robots OK), since 2024-12-16.
Rule (as OC): the headline's subject (first-named SD-list firm, at the start of the title) and the verb set the type. Every row
was reviewed by hand 2026-12-17; DROP / RETYPE / HEAD hold the corrections. Rows already captured from REBusiness (same firm and
type within 30 days) are skipped. Paywalled: headline and excerpt only. Headlines that name a person are rewritten without it.
Dropped: leasing/tenant news, earnings commentary, a lender's listing, ad business, duplicate posts of the same event."""
import json, os, re, sys, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
M = 'SD'; REG = json.load(open(os.path.join(ROOT, 'work', M, 'wp_registry.json'))); FB = 'REG-SD'; SINCE = '2024-12-16'
GEN = {'simon', 'lowe', 'hines', 'bridge', 'eagle', 'core', 'space', 'realm', 'circle vision', 'pgim', 'meta', 'westport', 'wood', 'kore',
       'irvine', 'clear', 'legacy', 'pacifica', 'overland', 'evans', 'integral'}
DROP = ["Oxford Properties’ Lender", 'Simon Property Group Launches Ad', 'StepStone Group Leases', 'MG Properties Relocates',
        "Equity Residential’s Southern California", 'Kilroy Realty Reshapes', 'Kilroy Realty Income Triples', 'Rexford Industrial Seals',
        'Rexford Lands', 'Harrison Street Taps Transwestern', 'Breakthrough Properties, Tishman Speyer Provide',
        'Ambient Communities Secures $66MM for 198', 'Ambient Communities Secures $66MM Financing for 198',   # same loan as 2025-11-26 post
        'Chelsea Investment Breaks Ground on 126-Unit Addison, First',                                     # same groundbreaking as 2026-05-19
        'Sterling Bay, Harrison Street Clinch', 'CEDARst Breaks Ground on $89MM']                         # duplicate posts
DROP_DATED = {('Steel Peak Sells 16,600', '2025-12-17')}
RETYPE = {'Westcore Hires': 'Leadership change', 'BioMed Realty Announces Officer Promotions': 'Leadership change',
          'Fairfield Holds Final Close': 'Capital raise', 'Steel Peak Properties and Tarsadia Investments Target': 'Capital raise',
          'Kilroy Realty Revealed as Buyer': 'Growth', 'Kilroy Realty Completes Sale': 'Exit / Sale',
          'BLT Enterprises Buys': 'Growth', 'Pacific Urban Investors Expands': 'Growth', 'Space Investment Partners Secures $70MM': 'Capital raise',
          'Elevation Land Co. & Crow Holdings Secure': 'Capital raise', 'Sterling Bay, Harrison Street Land': 'Capital raise', 'RAF Pacifica Group, Local Architect Pay': 'Growth'}
HEAD = {'Westcore Hires': 'Westcore hires a new CEO', 'BioMed Realty Announces Officer Promotions': 'BioMed Realty announces senior officer promotions'}
ROLE = [('Capital raise', r'\b(Lands|Secures|Receives|Closes|Obtains|Clinch)\b.*\b(Loan|Financing|Refinanc|Equity|Fund)'), ('Capital raise', r'\bRefinances\b'),
        ('Exit / Sale', r'\b(Sells|Sell|Sale|Divests|Lists|Offloads|Markets|Offers .* for Sale|Hit the Market|on the Block)\b'),
        ('Growth', r'\b(Buys|Acquires|Acquire|Buy|Pays|Purchases|Spends|Spend|Invests|Bets|Lands|Takes|Adds)\b'),
        ('New project', r'\b(Breaks Ground|Break Ground|Groundbreaking|Plans|Plan|Proposes|Unveils|Delivers|Completes|Finish|Launches|Opens|Leads)\b')]
def amount(t):
    m = re.search(r'\$(\d[\d.,]*)\s*(MM|M|B|Million|Billion)\b', t)
    return ('$' + m.group(1) + ('B' if m.group(2)[0] == 'B' else 'M')) if m else ''
def names(f):
    out = set()
    for n in [f['firm_name']] + [a.strip() for a in (f.get('aliases') or '').split(';') if a.strip()]:
        n2 = re.sub(r',? (LLC|Inc\.?|Corp\.?|Company|Co\.|Companies|Group|Partners|Properties|Real Estate|Capital|Investments|Holdings)$', '', n).strip()
        out |= {x for x in (n, n2) if len(x) >= 4 and x.lower() not in GEN}
    return out
firms = hcg.load('firms'); ID = {f['firm_name']: f['firm_id'] for f in firms}
sig = [s for s in hcg.load('signals') if s['found_by'] != FB]
reb = [s for s in sig if s['found_by'] == 'REB-' + M]
def near_reb(fid, typ, d):
    d0 = datetime.date.fromisoformat(d)
    return any(s['firm_id'] == fid and s['signal_type'] == typ and abs((datetime.date.fromisoformat(s['date']) - d0).days) <= 30 for s in reb)
NM = [(f, names(f)) for f in firms if M in (f.get('metros') or {})]
n = skipped = 0; seen = set()
for p in sorted(REG, key=lambda p: p['date']):
    t, d = p['title'], p['date'][:10]
    if d < SINCE or any(t.startswith(x) for x in DROP) or any(t.startswith(a) and d == b for a, b in DROP_DATED): continue
    subj = next((f for f, ns in NM if any(re.match(re.escape(x) + r'(?![A-Za-z])', t) for x in ns)), None)
    if not subj: continue
    typ = next((v for k, v in RETYPE.items() if t.startswith(k)), None) or next((ty for ty, rx in ROLE if re.search(rx, t)), None)
    if not typ: print('no type:', t); continue
    if (subj['firm_id'], typ, t) in seen: continue
    seen.add((subj['firm_id'], typ, t))
    if near_reb(subj['firm_id'], typ, d): skipped += 1; continue
    head = next((v for k, v in HEAD.items() if t.startswith(k)), t)
    hcg.add_signal(dict(firm_id=subj['firm_id'], signal_type=typ, date=d, headline=head, amount=amount(t), source_url=p['url'], found_by=FB), sig, quiet=True); n += 1
# Free pages found by targeted search (2026-12-17). Bot walls, not read: commercialsearch.com (Gildred CEO item), canyonpartners.com.
EXTRA = [('The Broe Group', 'Growth', '2026-10-22', 'Broe Real Estate Group buys 525 Olive, 204-unit Bankers Hill tower, San Diego (first SoCal MF deal)', '',
          'https://broe.com/the-broe-group-enters-southern-california-as-part-of-billion-dollar-multifamily-initiative/')]
for firm, typ, d, head, amt, url in EXTRA:
    hcg.add_signal(dict(firm_id=ID[firm], signal_type=typ, date=d, headline=head, amount=amt, source_url=url, found_by=FB), sig, quiet=True); n += 1
hcg.save('signals', sig); print('Registry signals', n, '| skipped as REB duplicates', skipped)
