#!/usr/bin/env python3
"""SD MF + commercial completeness pass (Hanley, 2026-12-17: lists must cover 'a mix of MF and commercial').
Local owners with mixed MF/commercial portfolios and little deal-press flow, found by a targeted search and checked on their own
sites (robots-checked). Only firms with an SD HQ, SD office or named SD asset read off the page are added.
Not added: El Dorado Properties (eldpinc.com: property management and brokerage, ownership not stated), Davlyn (davlyn.com is a
textile maker, not a real estate firm)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
M = 'SD'; FB = 'MIX-SD'
# name, presence, hq_city, hq_state, zip, sd_city, business_model, asset_classes, source_url, website, notes
NEW = [
 ('Floit Properties', 'HQ', 'San Diego', 'CA', '92103', 'San Diego', 'Owner-Operator; Developer', 'Multifamily; Office; Retail; Self-storage; Industrial',
  'https://floit.com/contact-us/', 'https://floit.com/',
  'Site: Floit Properties, Inc., 3565 7th Ave, San Diego 92103; SD investment, development, management; ~20 MF buildings (Bankers Hill, Hillcrest, '
  'North Park, Chula Vista, National City, La Jolla), Centre City Building and Southport Office Park, Pacific Hwy industrial, StorQuest Anaheim.'),
 ('Davisson Enterprises', 'HQ', 'San Diego', 'CA', None, 'San Diego', 'Owner-Operator', 'Industrial; Multifamily; Retail; Office; Land / Master-planned',
  'https://www.davissongroup.com/', 'https://www.davissongroup.com/',
  'Site: locally owned, family-operated SD real estate ownership and management company; portfolio spans industrial, commercial, land '
  'and multifamily (light industrial, residential). Street address not read off the site.'),
 ('Schnitzer Properties', 'Office', 'Portland', 'OR', '92123', 'San Diego', 'Owner-Operator; Developer', 'Industrial; Retail; Office',
  'https://schnitzerproperties.com/contact/', 'https://schnitzerproperties.com/',
  'Site: family-owned since 1950, Portland HQ, 34M+ SF mostly small-bay industrial; San Diego/Utah regional office 5725 Kearny Villa Rd, Suite S, San Diego 92123.'),
]
firms = hcg.load('firms'); n = 0
for name, pres, city, st, z, sdc, bm, ac, src, web, note in NEW:
    rec = dict(firm_name=name, metro=M, presence=pres, hq_city=city, hq_state=st, business_model=bm, asset_classes=ac, source_url=src,
               website=web, found_by=FB, notes='SD (mix pass): ' + note, local_team='Yes', verification='Verified' if z else 'Partial')
    if pres != 'HQ': rec['locations'] = sdc
    r = hcg.upsert_firm(rec, firms, quiet=True)
    if not r: continue
    d = r['metros'][M]
    if pres == 'HQ': r['hq_metro'] = M
    if z: d['region'] = hcg.zip_region(z, M)
    if z and pres == 'HQ': d['hq_zip'] = z
    if not z: d['region'] = hcg.METROS[M]['region_unconfirmed']
    n += 1
hcg.save('firms', firms); print('SD mix firms', n)
