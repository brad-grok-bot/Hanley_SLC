#!/usr/bin/env python3
"""LAC step 2: Form D address clusters (work/LAC/formd_clusters.txt) tied to sponsors (metros/LAC_formd_map.json).
New sponsors are added with an EDGAR filing as source; known firms get HQ city / region corrections from the filing address.
Unresolved clusters (kept for a later pass, not firms): 269 S Beverly Dr 'Gi Property' LLCs, 700 Micheltorena 'OC/SB ... Investors',
415 N Camden 'ACP', 9250 Wilshire 'UP ... Holdings', 9595 Wilshire 'NRE ... Investors', 703 Pier Ave 'GCG', 24 N Marengo,
11661 San Vicente, 1922 N Curson 'Island Green', 2015 Manhattan Beach Blvd 'Primrose/Riverhawk'."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
fd = json.load(open(os.path.join(ROOT, 'work', 'LAC', 'formd_issuers.json')))
def filing(addr, name=None):
    for r in fd:
        if re.search(addr, r['street'].upper()) and (not name or re.search(name, r['name'], re.I)):
            return f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{r['acc'].replace('-', '')}/", r['name']
    raise SystemExit('no filing ' + addr)
# (firm, hq_city, region override, address regex, name regex, business_model, asset_classes, notes)
NEW = [
 ('Griffin Capital Company', 'El Segundo', None, '266 KANSAS', 'GRIFFIN|GCDP', 'Non-traded REIT / DST; Fund Manager / PE', 'Diversified; Net lease; Industrial', '57 Form D filings 2025-26 from Griffin Capital Plaza, El Segundo (DSTs, GCDP II REIT).'),
 ('Cove Capital Investments', 'Torrance', None, '2958 COLUMBIA', 'COVE', 'Non-traded REIT / DST; Fund Manager / PE', 'Net lease; Industrial; Multifamily', '36 Form D filings 2025-26 (Cove income funds and DSTs) from 2958 Columbia St, Torrance.'),
 ('Artes Capital', 'Westlake Village', None, '2829 TOWNSGATE', 'ARTES', 'Fund Manager / PE', 'Diversified', 'Artes Capital Fund I / REIT I / SMA filings (2025-26).'),
 ('William Warren Group', 'Santa Monica', None, '100 WILSHIRE', 'WILLIAM WARREN', 'Owner-Operator; Fund Manager / PE', 'Self-storage', 'Self-storage income funds (Form D 2025-26), 100 Wilshire Blvd, Santa Monica.'),
 ('Alexandria Real Estate Equities', 'Pasadena', None, '26 N', 'ALEXANDRIA', 'Public REIT', 'Office', 'NYSE: ARE. Life science REIT; Form D filings list 26 N. Euclid Ave, Pasadena.'),
 ('Arixa Capital', 'Los Angeles', 'Westside', '10960 WILSHIRE', 'ARIXA', 'Lender / Debt Fund', 'RE debt', 'Arixa Secured Income / Enhanced Income funds (Form D), 10960 Wilshire Blvd (Westwood).'),
 ('DealPoint Merrill', 'Woodland Hills', None, '21800 BURBANK', 'DEALPOINT', 'Developer; Fund Manager / PE', 'Self-storage', 'DealPoint Merrill Self-Storage Growth & Income Fund (Form D 2025).'),
 ('Benedict Canyon Equity', 'Los Angeles', 'Westside', '10100 SANTA MONICA', 'BCE', 'Fund Manager / PE', 'Multifamily', 'BCE Multifamily Opportunity Fund V (Form D 2026), Century City.'),
 ('AECOM Capital', 'Los Angeles', 'Westside', '1900 AVENUE', 'AECOM', 'Developer; Fund Manager / PE', 'Mixed-use; Multifamily', 'AECOM Capital Real Estate Fund II (Form D 2025), 1900 Avenue of the Stars.'),
]
FIX = [  # (firm, hq_city or '', region, evidence address regex, name regex)
 ('Champion Real Estate', 'Santa Monica', 'Westside', '3201 WILSHIRE', None), ('Stockdale Capital Partners', '', 'Westside', '11601 WILSHIRE', 'SCP'),
 ('TruAmerica Multifamily', '', 'Westside', '10100 SANTA MONICA', 'TRUAMERICA'), ('Oaktree Capital Management', '', 'Central LA', '333 S', 'OAKTREE'),
 ('Kayne Anderson Real Estate', '', 'Westside', '2121 AVENUE', 'KAREP'), ('NAS Investment Solutions', '', 'Westside', '5901 W', None),
 ('BLDG Partners', 'Beverly Hills', 'Westside', '139 S', 'BLDG'), ('Mesa West Capital', '', 'Westside', '11755 WILSHIRE', 'MESA'),
 ('American Realty Advisors', '', 'Central LA', '515 S', 'ARA|AMERICAN'), ('AndMark Management Co.', '', 'Westside', '12916 EVANSTON', None),
 ('Hyperion Realty Capital', 'Pasadena', 'San Gabriel Valley & East', '301 N\.? LAKE', 'HYPERION'), ('Cottonwood Group', '', 'Central LA', '333 S(OUTH)? HOPE', 'COTTONWOOD'),
 ('Cityview', '', 'Westside', '1901 AVENUE', 'CITYVIEW'),
]
firms = hcg.load('firms')
for name, city, reg, a, n, bm, ac, notes in NEW:
    url, iss = filing(a, n)
    rec = dict(firm_name=name, metro='LAC', presence='HQ', hq_city=city, hq_state='CA', business_model=bm, asset_classes=ac,
               source_url=url, found_by='FORMD-LAC', notes='LAC Form D: ' + notes + f' (e.g., {iss}).')
    if reg: rec['region'] = reg
    hcg.upsert_firm(rec, firms)
for name, city, reg, a, n in FIX:
    url, iss = filing(a, n)
    rec = dict(firm_name=name, metro='LAC', presence='HQ', region=reg, other_sources=url, found_by='FORMD-LAC', _override=True,
               notes=f'Form D issuer address ({iss}) places the firm in {reg}.')
    if city: rec.update(hq_city=city, hq_state='CA')
    hcg.upsert_firm(rec, firms)
hcg.save('firms', firms)
