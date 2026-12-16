#!/usr/bin/env python3
"""LAC step 3: SEC adviser roster (Dec 2026 IA + ERA files) -> new real estate fund managers with main office in LA County, plus
AUM (gross private-fund assets) and ZIP-based region for matched firms. Sites checked 2026-12-16 (brasacap.com, lscapital.com and
ifcadvisors.com bot-walled -> not opened; LinkedIn/social URLs in the SEC file are never stored).
Excluded: wealth managers (Pasadena Private Wealth, HCR, Matrix Planning, Golden K, Muse, Arrowroot, GK Private Investment, Audent),
credit/PE firms with one incidental RE fund (Beach Point, Oakmont Corp, Corbel), Range Summit (site says Denver), unresolved (ICG
Advisors, Clairmont, IFC, LS Capital, Inceptiv, Belay, Olive Street, MetWest Realty Advisors, RCLCO Fund Advisors)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
A = {a['name']: a for a in json.load(open(os.path.join(ROOT, 'work', 'LAC', 'adviser_re.json')))}
SEC = 'https://www.sec.gov/data-research/sec-markets-data/information-about-registered-investment-advisers-exempt-reporting-advisers'
def band(v):
    return 'XL ($10B+ AUM)' if v >= 10e9 else 'L ($2B–10B AUM)' if v >= 2e9 else 'M ($500M–2B AUM)' if v >= 5e8 else 'S (<$500M AUM)'
# (SEC name, firm_name, city, website (opened), business_model, asset_classes, notes, aliases)
NEW = [
 ('WHITMAN/PETERSON, LLC', 'Whitman Peterson', 'Westlake Village', 'http://whitmanpeterson.com/', 'Fund Manager / PE', 'Diversified; Land / Master-planned', 'Real estate private equity; partners with operating platforms. Site: 3075 Townsgate Rd, Westlake Village.', ''),
 ('BREAKTHROUGH PROPERTIES', 'Breakthrough Properties', 'Los Angeles', 'http://btprop.com/', 'Developer; Owner-Operator', 'Office', 'Life science R&D developer/owner; JV of Tishman Speyer and Bellco Capital (site).', ''),
 ('BRASA CAPITAL MANAGEMENT', 'Brasa Capital Management', 'Los Angeles', '', 'Fund Manager / PE', 'Diversified', 'RE private equity per SEC roster (5 RE funds). Site brasacap.com bot-walled (not opened).', ''),
 ('CENTER CAPITAL PARTNERS LLC', 'Center Capital Partners', 'Beverly Hills', 'https://www.centercp.com/', 'Fund Manager / PE', 'Diversified', 'Platform investor; $600M+ GAV, 10.6M+ gross SF (site, 06/2026).', ''),
 ('ELDRIDGE ACRE PARTNERS, LP', 'Eldridge Acre Partners', 'Los Angeles', 'https://www.eldridgeacre.com', 'Fund Manager / PE; Developer', 'Diversified', 'Real estate investment manager with in-house development (site).', 'EAP'),
 ('OAKHURST ADVISORS', 'Oakhurst Advisors', 'Los Angeles', 'https://www.oakhurstfunds.com/', 'Fund Manager / PE', 'Diversified; RE debt', 'RE debt and equity funds; 40+ funds launched, $1.8B+ deployed (site).', ''),
 ('CMR CAPITAL MANAGEMENT, LLC', 'CMR Capital Group', 'Pasadena', 'http://www.cmrcap.com', 'Fund Manager / PE', 'Diversified', 'Private RE fund manager (site).', 'CMR Capital Management'),
 ('INTEGRATED CAPITAL MANAGEMENT', 'Integrated Capital Management', 'El Segundo', 'http://www.integratedcm.com', 'Fund Manager / PE', 'Diversified', 'Institutional CRE for private wealth (site). SEC main office ZIP 90245.', ''),
 ('RESMARK EQUITY PARTNERS, LLC', 'The Resmark Companies', 'Los Angeles', 'https://www.resmark.com', 'Fund Manager / PE', 'Multifamily; For-sale residential', 'Residential investment specialists since 1995 (site); 18 RE funds.', 'Resmark Equity Partners; Resmark'),
 ('EAGLE GROUP FINANCE LOAN CORP.', 'iBorrow', 'Los Angeles', '', 'Lender / Debt Fund', 'RE debt', 'Private CRE lender (SEC ERA as Eagle Group Finance Loan Corp.); REB: Standard Hotel WeHo acquisition loan.', 'Eagle Group Finance Loan Corp.'),
]
# matched firms: (SEC name, firm_name, hq_city override or '')
MATCH = [('ARES MANAGEMENT LLC', 'Ares Management', ''), ('ARES COMMERCIAL REAL ESTATE MANAGEMENT LLC', 'Ares Management', ''),
         ('PCCP, LLC', 'PCCP', ''), ('ASCENDANT CAPITAL PARTNERS LP', 'Ascendant Capital Partners', ''),
         ('HACKMAN CAPITAL PARTNERS, LLC', 'Hackman Capital Partners', 'Culver City'), ('CITYVIEW MANAGEMENT SERVICES, LLC', 'Cityview', ''),
         ('ARC CAPITAL PARTNERS', 'Arc Capital Partners', ''), ('CALMWATER CAPITAL', 'Calmwater Capital', ''),
         ('PRIMESTOR INVESTMENT MANAGEMENT, LLC', 'Primestor Development', 'Culver City'), ('BLACK IMPACT GROUP, LLC', 'SoLa Impact', ''),
         ('TRYPERION MANAGER LLC', 'Tryperion Holdings', 'Beverly Hills'), ('GREENLAKE ASSET MANAGEMENT LLC', 'GreenLake Asset Management', 'South Pasadena'),
         ('SDS REAL ESTATE ADVISORS', None, '')]
firms = hcg.load('firms')
for sec, name, city, web, bm, ac, notes, al in NEW:
    a = A[sec]; v = a['gross_private_fund_assets']
    hcg.upsert_firm(dict(firm_name=name, metro='LAC', presence='HQ', region=hcg.city_region(city, 'LAC') if city != 'Los Angeles' else hcg.zip_region(a['zip'], 'LAC'),
                         hq_city=city, hq_state='CA', website=web, business_model=bm, asset_classes=ac, aliases=al,
                         size_aum=f"${v/1e6:,.0f}M gross private-fund assets (SEC {a['type']}, Dec 2026)", size_band=band(v), size_source=SEC,
                         source_url=web or SEC, other_sources=SEC if web else '', found_by='SEC-ADV-LAC',
                         notes=f"LAC adviser roster: {notes} RE funds {a['re_funds']}, main office ZIP {a['zip']}."), firms)
for sec, name, city in MATCH:
    if not name: continue
    a = A[sec]; v = a['gross_private_fund_assets']; f = hcg.find_firm(firms, dict(firm_name=name))
    rec = dict(firm_name=f['firm_name'], metro='LAC', presence='HQ', found_by='SEC-ADV-LAC', other_sources=SEC,
               region=hcg.city_region(city, 'LAC') if city else hcg.zip_region(a['zip'], 'LAC'), _override=True)
    if 'ARES COMMERCIAL' in sec: rec['aliases'] = 'Ares Commercial Real Estate'
    if city: rec.update(hq_city=city, hq_state='CA')
    if not f.get('size_aum') or 'SEC' in f.get('size_aum', ''):
        if 'ARES COMMERCIAL' not in sec: rec.update(size_aum=f"${v/1e6:,.0f}M gross private-fund assets (SEC {a['type']}, Dec 2026)", size_band=band(v), size_source=SEC)
    w = a.get('website', '')
    if w and not f.get('website') and not any(x in w.lower() for x in ('linkedin', 'facebook', 'instagram', 'x.com', 'twitter')): rec['website'] = w.lower()
    hcg.upsert_firm(rec, firms)
hcg.save('firms', firms)
