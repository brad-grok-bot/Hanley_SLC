#!/usr/bin/env python3
"""OC step 7b: BD signals from The Registry SoCal headlines (work/OC/wp_registry.json, WP API; robots OK), since 2024-12-16.
Rule: the headline's subject (first-named OC firm, at the start of the title) and the verb set the type (Buys/Acquires/Pays ->
Growth; Sells/Lists -> Exit / Sale; Lands/Secures loan or refinancing -> Capital raise; Plans/Proposes/Breaks Ground/Delivers/
Wins approval -> New project). Each row reviewed by hand 2026-12-17; DROP / RETYPE / REFIRM below hold the corrections.
Rows already captured from REBusiness (same firm and type within 30 days) are skipped. Paywalled: headline and excerpt only.
Headlines that name a person are rewritten without the name (people data stays out of the committed db).
Three firms first seen here are added: New Home Co. (Irvine; press-release dateline, acquirer of Landsea Homes), Clearwater
Living (Newport Beach; dateline), Tri Pointe Homes (OC-LA division, Irvine dateline; corporate HQ outside OC: Office)."""
import json, os, re, sys, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
REG = json.load(open(os.path.join(ROOT, 'work', 'OC', 'wp_registry.json'))); FB = 'REG-OC'; SINCE = '2024-12-16'
GEN = {'simon', 'lowe', 'hines', 'bridge', 'eagle', 'core', 'space', 'realm', 'circle vision', 'pgim', 'meta', 'westport', 'wood', 'kore', 'irvine', 'clear', 'legacy'}
DROP = ['Irvine Company Leases 32,000', 'Skyline Construction Opens', 'Irvine Leads Southern California', 'Five Point Posts Q1 Loss',
        'Irvine Buyer Acquires', 'Irvine Hedge Fund TSG', 'OCVIBE Adds Five Kitchens', 'Legacy Automotive Capital', 'Clear Sky Capital',
        'NewMark Merrill Opens 26,000', 'Simon Property Group Launches Ad', 'Samueli Family Office, Waterford Buy',
        'Eagle Real Estate Partners, Vistria Group Acquire', 'Advanced Real Estate Purchases 138 Units', 'Western Realco Pays $40.7MM',
        'CIP Real Estate Buys 200K', 'Wood Investments Opens 150,000']        # non-signals, false name matches, duplicate posts
RETYPE = {'Kelemen Hands Back': 'Exit / Sale', 'Melia Homes Wins Approval': 'New project', 'The Bascom Group Launches New 506(C) Fund': 'Capital raise',
          'Five Point Holdings to Acquire Controlling Interest': 'M&A', 'Cityview Exports L.A.': 'M&A'}
REFIRM = {'Shea Homes Acquires 1-Acre': 'J.F. Shea Co.'}
NEW_FIRMS = [
 dict(firm_name='New Home Co.', metro='OC', presence='HQ', hq_city='Irvine', hq_state='CA', business_model='Homebuilder', asset_classes='For-sale residential',
      aliases='The New Home Company; New Home', source_url='https://theregistrysocal.com/new-home-co-to-acquire-landsea-homes-corporation-for-1-2b/',
      notes='OC (Registry): press release datelined Irvine; agreed to acquire Landsea Homes for $1.2B (2025). HQ from dateline: confirm on firm site.'),
 dict(firm_name='Clearwater Living', metro='OC', presence='HQ', hq_city='Newport Beach', hq_state='CA', business_model='Developer; Owner-Operator',
      asset_classes='Senior housing', source_url='https://theregistrysocal.com/clearwater-living-promotes-danielle-morgan-to-chief-executive-officer/',
      notes='OC (Registry): senior living developer/operator; release datelined Newport Beach; new CEO promoted from president/COO (2025). Clearwater at Tustin Legacy 275u.'),
 dict(firm_name='Tri Pointe Homes', metro='OC', presence='Office', locations='Irvine', business_model='Homebuilder', asset_classes='For-sale residential',
      source_url='https://theregistrysocal.com/tri-pointe-homes-names-scott-pasternak-as-division-president-to-lead-next-era-of-growth-in-orange-county-los-angeles/',
      notes='OC (Registry): Orange County-Los Angeles division; release datelined Irvine (2025). Corporate HQ not taken from this page.'),
]
EXTRA = [  # (firm, type, title prefix ('~' = title contains), headline without personal names)
 ('New Home Co.', 'M&A', 'New Home Co. to Acquire Landsea', 'New Home Co. to acquire Landsea Homes for $1.2B'),
 ('Landsea Homes', 'M&A', 'New Home Co. to Acquire Landsea', 'Landsea Homes to be acquired by New Home Co. for $1.2B'),
 ('Clearwater Living', 'Leadership change', 'Clearwater Living Promotes', 'Clearwater Living promotes its president/COO to CEO; new Chief Revenue Officer'),
 ('Tri Pointe Homes', 'Leadership change', 'Tri Pointe Homes Names', 'Tri Pointe Homes names new Orange County-Los Angeles division president as longtime leader retires'),
 ('Related California', 'Leadership change', 'Related California Announces Executive Succession', 'Related California executive succession: new CEOs of market-rate and affordable divisions; co-founder to chairman emeritus'),
 ('Rancho Mission Viejo', 'Leadership change', '~Named CEO and President of Rancho Mission Viejo', 'Rancho Mission Viejo names new CEO and President'),
 ('Rancho Mission Viejo', 'New project', 'Rancho Mission Viejo Announces 232', None),
]
ROLE = [('Capital raise', r'\b(Lands|Secures|Receives|Closes|Obtains)\b.*\b(Loan|Financing|Refinanc|Equity|Fund)'), ('Capital raise', r'\bRefinances\b'),
        ('Exit / Sale', r'\b(Sells|Divests|Lists)\b'),
        ('Growth', r'\b(Buys|Acquires|Acquire|Buy|Pays|Purchases|Takes|Snaps? Up|Grabs|Adds|Hands Back)\b'),
        ('New project', r'\b(Breaks Ground|Plans|Proposes|Unveils|Files|Wins|Delivers|Completes|Launches|Approval|Opens)\b')]
def amount(t):
    m = re.search(r'\$(\d[\d.,]*)\s*(MM|M|B|Million|Billion)\b', t)
    return ('$' + m.group(1) + ('B' if m.group(2)[0] == 'B' else 'M')) if m else ''
def names(f):
    out = set()
    for n in [f['firm_name']] + [a.strip() for a in (f.get('aliases') or '').split(';') if a.strip()]:
        n2 = re.sub(r',? (LLC|Inc\.?|Corp\.?|Company|Co\.|Companies|Group|Partners|Properties|Real Estate|Capital|Investments|Holdings)$', '', n).strip()
        out |= {x for x in (n, n2) if len(x) >= 4 and x.lower() not in GEN}
    return out
firms = hcg.load('firms')
for rec in NEW_FIRMS: hcg.upsert_firm(dict(rec, found_by=FB), firms, quiet=True)
hcg.save('firms', firms)
by = {f['firm_name']: f for f in firms}; ID = {f['firm_name']: f['firm_id'] for f in firms}
sig = [s for s in hcg.load('signals') if s['found_by'] != FB]
reb = [s for s in sig if s['found_by'] == 'REB-OC']
def near_reb(fid, typ, d):
    d0 = datetime.date.fromisoformat(d)
    return any(s['firm_id'] == fid and s['signal_type'] == typ and abs((datetime.date.fromisoformat(s['date']) - d0).days) <= 30 for s in reb)
NM = [(f, names(f)) for f in firms if 'OC' in (f.get('metros') or {})]
n = skipped = 0
for p in REG:
    t, d = p['title'], p['date'][:10]
    if d < SINCE or any(t.startswith(x) for x in DROP): continue
    subj = None
    for f, ns in NM:
        if any(re.match(re.escape(x) + r'(?![A-Za-z])', t) for x in ns): subj = f; break
    if not subj: continue
    typ = next((v for k, v in RETYPE.items() if t.startswith(k)), None) or next((ty for ty, rx in ROLE if re.search(rx, t)), None)
    if not typ: continue
    fname = next((v for k, v in REFIRM.items() if t.startswith(k)), subj['firm_name'])
    if near_reb(ID[fname], typ, d): skipped += 1; continue
    hcg.add_signal(dict(firm_id=ID[fname], signal_type=typ, date=d, headline=t, amount=amount(t), source_url=p['url'], found_by=FB), sig, quiet=True); n += 1
for firm, typ, pre, head in EXTRA:
    p = [q for q in REG if (pre[1:] in q['title'] if pre.startswith('~') else q['title'].startswith(pre))]
    if len(p) != 1: raise SystemExit(f'{pre!r}: {len(p)} posts')
    p = p[0]; hcg.add_signal(dict(firm_id=ID[firm], signal_type=typ, date=p['date'][:10], headline=head or p['title'], amount=amount(p['title']),
                                  source_url=p['url'], found_by=FB), sig, quiet=True); n += 1
hcg.save('signals', sig); print('Registry signals', n, '| skipped as REB duplicates', skipped)
