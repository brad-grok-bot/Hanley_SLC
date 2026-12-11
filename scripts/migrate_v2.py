#!/usr/bin/env python3
"""One-time migration: v1c store (data/) -> v2 HCG Firm Database (db/). v1c files stay untouched."""
import json, os, re, sys, csv
sys.path.insert(0, os.path.dirname(__file__))
import hcg

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
v1 = json.load(open(os.path.join(ROOT, 'data', 'firms.json')))
v1p = json.load(open(os.path.join(ROOT, 'data', 'people.json')))

BM = [(r'non-traded reit', 'Non-traded REIT / DST'), (r'lihtc syndicator', 'Syndicator'), (r'syndicator', 'Syndicator'),
      (r'fund manager|investment manager|private equity', 'Fund Manager / PE'), (r'lender|servicer', 'Lender / Debt Fund'),
      (r'family office', 'Family Office'), (r'property manager', 'Property Manager'), (r'homebuilder', 'Homebuilder'),
      (r'public/nonprofit|nonprofit', 'Public / Nonprofit'), (r'owner-operator|investor/owner|investor/operator|owner/developer', 'Owner-Operator'),
      (r'developer', 'Developer')]
AC = [(r'affordable|lihtc|noah|workforce', 'Affordable housing'), (r'student', 'Student housing'), (r'senior', 'Senior housing'),
      (r'single-family rental|\bsfr\b|btr|build-to-rent|townhome rental|rental townhomes', 'SFR / BTR'),
      (r'manufactured', 'Manufactured housing'), (r'for-sale|condo|homebuilding', 'For-sale residential'),
      (r'master-planned|residential development', 'Land / Master-planned'), (r'medical office', 'Medical office'),
      (r'(?<!medical )office', 'Office'), (r'industrial', 'Industrial'), (r'retail', 'Retail'), (r'hospitality|hotel', 'Hospitality'),
      (r'mixed-use|mixed residential', 'Mixed-use'), (r'data center', 'Data center'), (r're debt', 'RE debt'),
      (r'diversified|commercial(?! re debt)', 'Diversified'),
      (r'multifamily|apartment|missing-middle|studios|residential|townhomes', 'Multifamily')]


def tags(s, table):
    out = []
    for part in hcg.splitset(s):
        p = part.lower()
        for rx, tag in table:
            if re.search(rx, p) and tag not in out: out.append(tag)
    return '; '.join(out)


def num(s):
    m = re.findall(r'(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)\s*(k|,000)?', s or '')
    return m


def size_band(units, aum):
    u = (units or '').lower(); a = (aum or '').lower()
    if '15k+' in u: return 'XL (15k+ units)'
    if '5–15k' in u or '5-15k' in u: return 'L (5k–15k units)'
    if '1–5k' in u or '1-5k' in u: return 'M (1k–5k units)'
    m = re.search(r'\$\s*~?([\d.]+)\s*([bm])', a.replace('~', ''))
    if m:
        v = float(m.group(1)) * (1000 if m.group(2) == 'b' else 1)
        if v >= 10000: return 'XL ($10B+ AUM)'
        if v >= 2000: return 'L ($2B–10B AUM)'
        if v >= 500: return 'M ($500M–2B AUM)'
        return 'S (<$500M AUM)'
    m = re.search(r'(\d[\d,]*)\s*units', u)
    if m:
        v = int(m.group(1).replace(',', ''))
        return 'S (<1k units)' if v < 1000 else 'M (1k–5k units)' if v < 5000 else 'L (5k–15k units)'
    return 'Unknown'


hanley = {}
for r in csv.DictReader(open(os.path.join(ROOT, 'output', 'v1b2_Hanley_list_comparison_2026-12-10.csv'))):
    hanley[r['hanley_firm']] = r
HANLEY_V1 = {'Larry H. Miller Real Estate', 'Bridge Investment Group', 'Silver Lands Management', 'Peak Capital Partners',
             'Lowe Property Group', 'NorthRock Companies', 'Restore Utah', 'Greystar', 'Six Ridge Partners',
             'Redstone Residential', 'PEG Companies', 'Hines', 'TruAmerica Multifamily'}

rows = []
idmap = {}
for i, f in enumerate(v1, 1):
    pres = f['utah_presence'] if f['utah_presence'] in hcg.PRESENCE else 'Portfolio only'
    bm = tags(f['firm_type'], BM)
    ac = tags(f['asset_class'], AC)
    if 'Affordable housing' in ac and 'Multifamily' not in ac and re.search(r'multifamily', f['asset_class'], re.I):
        ac = 'Multifamily; ' + ac
    r = {k: '' for k in hcg.FIRM_FIELDS}
    r.update(firm_id=f'HCG-{i:04d}', firm_name=f['firm_name'], aliases=f['aliases'], website=f['website'],
             parent_company=f['parent_company'], hq_city=re.sub(r'\s*\(.*\)', '', f['hq_city']), hq_state=f['hq_state'],
             metros={'SLC': dict(presence=pres, locations=f['utah_locations'], local_team='Yes' if pres in ('HQ', 'Office') else 'No')},
             business_model=bm, asset_classes=ac,
             multifamily_focus={'Primary': 'Primary', 'Significant': 'Primary', 'Secondary': 'Secondary', 'Partial': 'Secondary', 'Minor': 'Minor'}.get(f['multifamily_focus'], ''),
             size_units=f['size_band_units'] if f['size_band_units'] not in ('Unknown', '') else '', size_aum=f['aum'],
             size_band=size_band(f['size_band_units'], f['aum']), size_source=f['size_source'],
             on_hanley_list='Yes' if f['firm_name'] in HANLEY_V1 else '', v1_id=f['firm_id'], v1_tier=f['tier'], added_in='v1c',
             verification=f['verification'], source_url=f['source_url'], other_sources=f['other_sources'],
             found_by=f['found_by'], notes=f['notes'], last_checked=f['last_checked'])
    r['hq_metro'] = hcg.presence_metro(r['hq_city'], r['hq_state'])
    hcg.check_vocab(r)
    rows.append(r); idmap[f['firm_id']] = r['firm_id']
hcg.save('firms', rows)

people = []
for p in v1p:
    hcg.upsert_person(dict(firm_id=idmap[p['firm_id']], person_name=p['person_name'], title=p['title'],
                           office=p.get('location', ''), source_url=p['source_url'], notes=p.get('notes', ''),
                           last_checked=p['last_checked']), people, quiet=True)
hcg.save('people', people)
# functions_seen
for r in rows:
    fs = sorted({p['function'] for p in people if p['firm_id'] == r['firm_id']})
    r['functions_seen'] = '; '.join(fs)
hcg.save('firms', rows)
json.dump(idmap, open(os.path.join(ROOT, 'db', 'v1_id_map.json'), 'w'), indent=0)
hcg.save('signals', []); hcg.save('sources', [])
print('migrated', len(rows), 'firms,', len(people), 'people')
