#!/usr/bin/env python3
"""San Diego County (SD) build, step 9 (last): Recruit CRM read-only pull-in.
The CRM company list (440 companies, read with list_companies on 2026-12-17; no CRM writes) was matched by normalized name against
the SD firms in the db, then every hit was reviewed by hand. Nothing from the CRM is stored except an 'In CRM' value in
on_hanley_list. No CRM contacts, emails, phones, owners or notes are stored, and the CRM list itself is not saved in the repo.
CRM companies that were not yet SD firms were added (Portfolio only) only where an REB or Registry post already on disk
(work/SD/reb_metro.json, wp_registry.json) names the firm as owner, buyer or developer of a named SD County asset.
Name-match hits rejected on review: Atlas Capital Group vs Atlas Management Group (different firms).
Not added (named in SD posts only as broker, lender, tenant, property manager or in an unrelated phrase): Max Benjamin Partners,
SRS Real Estate Partners, BlackRock (lender), Transwestern (manager), BDO, Viking, Wilshire, Miramar Capital Advisors (posts name
'Miramar Acquisitions', tie not confirmed), CBRE Investment Management / Partners Group / Capital Group (phrase matches only).
Robots AI-disallow (logged, not read): gid.com, iqhq.com."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
M = 'SD'; FB = 'CRM-SD'; W = os.path.join(ROOT, 'work', M)
POSTS = json.load(open(os.path.join(W, 'reb_metro.json'))) + [dict(url=r['url'], date=r['date'], title=r['title']) for r in json.load(open(os.path.join(W, 'wp_registry.json')))]
# name, aliases, business_model, asset_classes, SD city, post title prefix, note
NEW = [
 ('AvalonBay Communities', 'AvalonBay', 'Public REIT', 'Multifamily', 'San Diego', 'Clarion Partners Sells 100-Unit Multifamily Property in San Diego', 'Bought a 100-unit San Diego MF property from Clarion, $51M (2024).'),
 ('Griffis Residential', '', 'Owner-Operator; Fund Manager / PE', 'Multifamily', 'San Diego', 'Griffis Residential Purchases Presidio View', 'Bought Presidio View, Mission Valley, $155.7M (2021).'),
 ('Invesco Real Estate', 'Invesco', 'Fund Manager / PE', 'Multifamily', 'San Diego', 'Invesco Closes on Apartment Development Project Investment in San Diego', 'SD-area apartment development investment, $188M, value-add fund (2021).'),
 ('LaSalle Investment Management', 'LaSalle Investment', 'Fund Manager / PE', 'Multifamily; Industrial', 'San Diego', 'Lowe, LaSalle Investment Divest of IDEA1', 'Co-owner and seller of IDEA1 MF, San Diego, $106M (2022); co-seller of a Carlsbad industrial building with Bixby (2026).'),
 ('Morgan Stanley Real Estate Investing', 'Morgan Stanley', 'Fund Manager / PE', 'Industrial', 'San Diego', '3PL Winner Renews 90,000 SQFT Border Logistics Hub', "Owner of 1224 Exposition Way, Otay Mesa border logistics building (2026)."),
 ('Realterm', '', 'Fund Manager / PE', 'Industrial', 'San Diego', 'Saronic Technologies Leases 83,500 SQFT', 'Landlord of an 83,500 SF San Diego industrial-flex building (2025).'),
 ('STAG Industrial', 'STAG Industrial, Inc.', 'Public REIT', 'Industrial', 'San Diego', 'Rock West Composites Leases 102,000 SQFT', 'Owner of a 102,000 SF Otay Mesa building (2026).'),
 ('SteelWave', '', 'Owner-Operator; Fund Manager / PE', 'Retail', 'Carlsbad', 'Steerpoint Capital & SteelWave Spend $71.5MM', 'Co-buyer of part of The Shoppes at Carlsbad, $71.5M (2025).'),
 ('Sunstone Two Tree', 'Sunstone Two Tree Acquisitions', 'Fund Manager / PE', 'Multifamily', 'El Cajon', 'Sunstone Two Tree Acquisitions Buys 200-Unit', 'Bought a 200-unit garden apartment community, El Cajon, $45M (2025).'),
 ('The Michaels Organization', 'Michaels Organization; Michaels', 'Developer; Owner-Operator', 'Affordable housing; Student housing', 'San Diego', 'San Diego City College Selects The Michaels Organization', 'Selected for San Diego City College 800-unit affordable project (2023); USD Presidio Terrace student housing with Harrison Street (2026).'),
]
# SD firms already in the db that are in the CRM (CRM spelling in comments where it differs)
IN_CRM = ['Affirmed Housing', 'Alexandria Real Estate Equities', 'American Assets Trust', 'Ares Management', 'BH Properties', 'BKM Capital Partners',
 'Baldwin and Sons', 'Barings', 'Bendetti', 'BioMed Realty', 'Breakthrough Properties', 'Brixton Capital', 'Brookfield Properties',
 'Buchanan Street Partners', 'CIRE Equity', 'CapRock Partners', 'Community Preservation Partners', 'DPI Retail', 'Dalfen Industrial',
 'Decron Properties', 'DivcoWest', 'EQT Real Estate', 'Equity Residential', 'GPI Companies', 'Gelt Venture Partners', 'Gerrity Group',
 'Greystar', 'IDS Real Estate Group', 'IQHQ', 'KKR', 'Kilroy Realty', 'LBA Logistics', 'Lincoln Avenue Communities', 'Link Logistics',
 'Pacifica Companies', 'Realty Income', 'Regent Properties', 'Rexford Industrial', 'SENTRE', 'Shapell Properties', 'Steerpoint Capital',
 'StepStone Group Real Estate',  # CRM 'StepStone Group'
 'TPG Angelo Gordon', 'Toll Brothers', 'Unibail-Rodamco-Westfield', 'Virtú Investments', 'Westcore', 'Westport Properties',
 'Harrison Street',  # CRM 'Harrison Street Asset Management'
 'GID Industrial',  # CRM 'GID'
 'BentallGreenOak']  # CRM 'BGO'

def flag(f):
    v = f.get('on_hanley_list') or ''
    if 'In CRM' not in v: f['on_hanley_list'] = (v + '; In CRM') if v else 'In CRM'

firms = hcg.load('firms'); n = 0
for name, al, bm, ac, city, pre, note in NEW:
    p = [q for q in POSTS if q['title'].startswith(pre)]
    if not p: raise SystemExit('no post: ' + pre)
    rec = dict(firm_name=name, aliases=al, metro=M, presence='Portfolio only', locations=city, business_model=bm, asset_classes=ac,
               source_url=p[0]['url'], found_by=FB, notes='SD (CRM check, trade press): ' + note, local_team='No')
    r = hcg.upsert_firm(rec, firms, quiet=True)
    r['metros'][M]['region'] = hcg.METROS[M]['region_unconfirmed'] if city == 'San Diego' else hcg.city_region(city, M)
    flag(r); n += 1
by = {f['firm_name']: f for f in firms}
miss = [x for x in IN_CRM if x not in by or M not in (by[x].get('metros') or {})]
if miss: raise SystemExit('IN_CRM not an SD firm in db: ' + ', '.join(miss))
for x in IN_CRM: flag(by[x])
hcg.save('firms', firms)
sd = [f for f in firms if M in (f.get('metros') or {})]
print('new from CRM pass', n, '| SD firms flagged In CRM', sum(1 for f in sd if 'In CRM' in (f.get('on_hanley_list') or '')), '| SD firms', len(sd))
