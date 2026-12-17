#!/usr/bin/env python3
"""OC step 2: Form D address clusters (work/OC/formd_clusters.txt) tied to sponsors; metros/OC_formd_map.json drives formd_signals.
New sponsors are added with an EDGAR filing as source; known firms get the filing address as HQ evidence.
Sites opened 2026-12-17: centerstreetlending.com, wilshirefinancepartners.com, vanamor.com, yourspaceamerica.com, cwscapital.com,
clearviewhotelcapital.com, irvinecompany.com (HQ 550 Newport Center Dr). smartstop.com disallows AI agents (not opened);
koreinvestments.com returned no content.
Unresolved clusters (not firms yet): 18881 Von Karman 'ARC Multifamily / Leila Series', 15635 Alton Pkwy 'B2R investor' LLCs,
18100 Von Karman 'Oxbow Boerne', 19100 Von Karman 'Starboard' DSTs (sponsor site not found), 160 Buckthorn Brea 'VATC',
17853 Santiago Blvd Villa Park storage partners, 20151 SW Birch 'Wisconsin' LLCs, 20280 SW Acacia 'Managed Net Lease',
3200 Bristol 'Fidelity Bridge', 3333 Michelson / 23 Corporate Plaza 'DalCo', 840 Newport Center 'Olympus' DSTs,
610 Newport Center 'Canterbury', 120 Newport Center 'DIV Industrial', 130 Newport Center 'BCT REIT', 15375 Barranca 'BLC',
701 Lido Park 'Harbor Point', 8 Corporate Park 'Realm Capital' (link to Realm Group not shown)."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
fd = json.load(open(os.path.join(ROOT, 'work', 'OC', 'formd_issuers.json')))
def filing(addr, name=None):
    hits = [r for r in fd if re.search(addr, r['street'].upper()) and (not name or re.search(name, r['name'], re.I))]
    if not hits: raise SystemExit('no filing ' + addr)
    r = sorted(hits, key=lambda r: r['date'], reverse=True)[0]
    return f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{r['acc'].replace('-', '')}/", r['name'], len(hits)
# (firm, presence, hq_city, hq_state, address regex, name regex, business_model, asset_classes, website (opened), notes, aliases)
NEW = [
 ('PIMCO', 'HQ', 'Newport Beach', 'CA', '650 NEWPORT CENTER', '(?i)PIMCO.*(REAL ESTATE|MORTGAGE|DATA CENT|HOUSING)|PHFS', 'Fund Manager / PE; Lender / Debt Fund', 'RE debt; Multifamily', '', 'Global asset manager HQ 650 Newport Center Dr; Form D 2025-26: PIMCO Commercial Real Estate Debt Fund III, private income and residential opportunity funds.', 'Pacific Investment Management Company'),
 ('KORE Investments', 'HQ', 'Costa Mesa', 'CA', '3200 PARK CENTER', 'KORE', 'Owner-Operator', 'Office; Retail', '', 'Form D 2025-26: KORE property LLCs (Edgeview, John Carpenter, Maitland Promenade, Westpark) at 3200 Park Center Dr, Costa Mesa. Site returned no content.', 'KORE'),
 ('Strategic Storage Trust', 'HQ', 'Ladera Ranch', 'CA', '10 TERRACE', 'STRATEGIC STORAGE|BLUE DOOR', 'Non-traded REIT / DST', 'Self-storage', '', 'Form D 2025-26: Strategic Storage Trust VI / X, Strategic Storage Growth Trust III and Blue Door Property DSTs at 10 Terrace Rd, Ladera Ranch. Sponsor site (smartstop.com) disallows AI agents: link not confirmed.', 'Strategic Storage Growth Trust'),
 ('Center Street Lending', 'HQ', 'Irvine', 'CA', '18201 VON KARMAN', 'CENTER STREET', 'Lender / Debt Fund', 'RE debt', 'https://www.centerstreetlending.com', 'Private real estate investor lender ($8B+ funded per site); Center Street Lending REIT (Form D). Site: 18201 Von Karman Ave Ste 400, Irvine.', ''),
 ('Wilshire Finance Partners', 'HQ', 'Irvine', 'CA', '2 VENTURE', 'WFP', 'Lender / Debt Fund', 'RE debt; Senior housing', 'https://www.wilshirefinancepartners.com', 'CRE private money lender incl. seniors housing bridge; WFP Income Fund / REIT (Form D). Site: 2 Venture Ste 430, Irvine. SEC ERA.', 'WFP'),
 ('Vanamor', 'HQ', 'Irvine', 'CA', '2372 MORSE', 'VANAMOR', 'Owner-Operator; Syndicator', 'Multifamily', 'https://www.vanamor.com', 'Vertically integrated multifamily investor (site); Vanamor Citrus Run / Cleveland Crossing / North Main Village investments (Form D 2025-26), 2372 Morse Ave, Irvine.', ''),
 ('YourSpace America', 'HQ', 'Ladera Ranch', 'CA', '999 CORPORATE', 'YOURSPACE|YSA', 'Developer; Fund Manager / PE', 'Self-storage', 'https://www.yourspaceamerica.com', 'Self-storage QOZ developer (Las Vegas, Phoenix, Tucson per site); YourSpace America QOF III/IV (Form D) at 999 Corporate Dr, Ladera Ranch.', 'YSA'),
 ('Clearview Capital', 'HQ', 'Newport Beach', 'CA', '3501 JAMBOREE', 'CLEARVIEW', 'Fund Manager / PE', 'Hospitality', 'https://www.clearviewhotelcapital.com', 'Hotel investor; Clearview Hospitality Fund I (Form D) at 3501 Jamboree Rd, Newport Beach.', 'Clearview Hospitality; Clearview Hotel Capital'),
 ('Pacific Sands Real Estate Partners', 'HQ', 'Irvine', 'CA', '60 CORPORATE PARK', 'PACIFIC SANDS', 'Fund Manager / PE', 'Diversified', '', 'Form D 2025-26: Pacific Sands Real Estate Partners LLC and Athens Investments at 60 Corporate Park, Irvine. Strategy not confirmed.', ''),
 ('CWS Capital Partners', 'HQ', 'Newport Beach', 'CA', '14 CORPORATE PLAZA', None, 'Fund Manager / PE; Owner-Operator', 'Multifamily', 'https://www.cwscapital.com', 'Multifamily investment manager and 1031 sponsor (site: 14 Corporate Plaza Ste 210, Newport Beach); SEC RIA, 28 RE funds.', 'CWS; CWS Apartment Homes'),
 ('Goodman Group', 'Office', 'Sydney', 'AU', '3333 MICHELSON', 'GOODMAN', 'Developer; Fund Manager / PE', 'Industrial; Data center', '', 'Goodman US Value Parent REIT LLC (Form D) lists 3333 Michelson Dr, Irvine: US office in OC.', 'Goodman North America'),
]
# known firms: (firm, address regex, name regex, hq_city to fill/override or '', note)
FIX = [
 ('Advanced Real Estate', '15320 BARRANCA', 'ADVANCED', '', 'Advanced X Fund 23/24 (Form D) at 15320 Barranca Pkwy, Irvine.'),
 ('Passco Companies', '2050 MAIN', 'PASSCO', '', 'Passco DSTs (13 Form D filings) at 2050 Main St, Irvine.'),
 ('Shopoff Realty Investments', '18565 JAMBOREE', 'SHOPOFF', '', 'Shopoff entitlement/credit/pref-equity funds (Form D) at 18565 Jamboree Rd, Irvine.'),
 ('Avanath Capital Management', '4 PARK PLAZA', 'AVANATH', '', 'Avanath Affordable Housing Renaissance Fund (Form D) at 4 Park Plaza, Irvine.'),
 ('Kairos Investment Management Company', '18101 VON KARMAN', 'KAIROS', 'Irvine', 'Kairos Real Estate Value Fund IX and Kairos Credit Strategies REIT (Form D 2025-26) and the SEC roster list 18101 Von Karman Ave, Irvine (REB 2022 said Rancho Santa Margarita).'),
 ('Pacific Castle Management', '2601 MAIN', 'PACIFIC CASTLE', '', 'Pacific Castle Fund I (Form D) at 2601 Main St, Irvine.'),
 ('Buchanan Street Partners', '3501 JAMBOREE', 'BSP', '', 'BSP SS Upland (Form D) at 3501 Jamboree Rd, Newport Beach.'),
 ('SB Real Estate Partners', '4790 IRVINE', 'SBREP', '', 'SBREP investor LLCs (Form D) at 4790 Irvine Blvd, Irvine.'),
 ('The Bascom Group', '7 CORPORATE PARK', 'BASCOM', '', 'Bascom Value Added Apartment Investors VI (Form D) at 7 Corporate Park, Irvine.'),
 ('LBA Logistics', '3347 MICHELSON', 'LBA', '', 'LBA Logistics Value Fund X REIT (Form D) at 3347 Michelson Dr, Irvine.'),
 ('Bixby Land Company', '1501 QUAIL', 'BIXBY', '', 'Bixby IF 1/2 REIT (Form D) at 1501 Quail St, Newport Beach.'),
 ('Space Investment Partners', '2600 E(AST)? COAST', 'SPACE', '', 'Space ... Investors LLCs (Form D) at 2600 E Coast Hwy, Corona del Mar.'),
 ('Revitate', '450 NEWPORT CENTER', 'REVITATE', '', 'Revitate Cherry Tree Fund II (Form D) at 450 Newport Center Dr, Newport Beach.'),
 ('CapRock Partners', '1300 DOVE', 'CAPROCK', '', 'CapRock Partners Value-Add Industrial Fund IV (Form D) at 1300 Dove St, Newport Beach.'),
 ('MCA Realty', '1301 DOVE', 'MCA', 'Newport Beach', 'MCA Realty Industrial Growth Fund II (Form D) at 1301 Dove St, Newport Beach.'),
 ('IRA Capital', '3121 MICHELSON', None, '', 'Laurel Clover REIT c/o IRA Capital Partners (Form D) at 3121 Michelson Dr, Irvine.'),
 ('InTrust Property Partners', '5120 BIRCH', 'INTRUST', '', 'InTrust Multifamily Opportunity Fund (Form D) at 5120 Birch St, Newport Beach.'),
 ('Western National Group', '8 EXECUTIVE CIRCLE', 'WNG', '', 'WNG Cow Camp Investors (Form D) at 8 Executive Circle, Irvine.'),
 ('CareTrust REIT', '24901 DANA POINT', None, '', 'CR Red Sub REIT (Form D) at 24901 Dana Point Harbor Dr.'),
]
SITE_FIX = [('Irvine Company', 'HQ', 'Newport Beach', 'https://www.irvinecompany.com/', 'Site: corporate headquarters 550 Newport Center Drive, Newport Beach.')]
MAP = []
firms = hcg.load('firms')
for name, pres, city, st, a, n, bm, ac, web, notes, al in NEW:
    url, iss, k = filing(a, n)
    rec = dict(firm_name=name, metro='OC', presence=pres, hq_city=city, hq_state=st, business_model=bm, asset_classes=ac, aliases=al,
               website=web, source_url=url, other_sources=web, found_by='FORMD-OC', notes=f'OC Form D: {notes} ({k} filings, e.g., {iss}).')
    if pres == 'Office': rec['locations'] = 'Irvine'
    if web: rec['verification'] = 'Verified'
    r = hcg.upsert_firm(rec, firms, quiet=True); MAP.append(dict(address=a, name=n, firm=r['firm_name']))
for name, a, n, city, notes in FIX:
    url, iss, k = filing(a, n); f = hcg.find_firm(firms, dict(firm_name=name))
    if not f: raise SystemExit('missing ' + name)
    rec = dict(firm_name=f['firm_name'], metro='OC', presence='HQ', other_sources=url, found_by='FORMD-OC', notes='OC Form D: ' + notes)
    if city: rec.update(hq_city=city, hq_state='CA', _override=True)
    r = hcg.upsert_firm(rec, firms, quiet=True)
    if city: r['hq_metro'] = 'OC'
    MAP.append(dict(address=a, name=n, firm=f['firm_name']))
for name, pres, city, url, notes in SITE_FIX:
    r = hcg.upsert_firm(dict(firm_name=name, metro='OC', presence=pres, hq_city=city, hq_state='CA', website=url, other_sources=url,
                             found_by='SITE-OC', notes='OC: ' + notes, _override=True), firms, quiet=True)
    r['hq_metro'] = 'OC'; r['verification'] = 'Verified'; r['metros']['OC'].pop('locations', None)
hcg.save('firms', firms)
json.dump(MAP, open(os.path.join(ROOT, 'metros', 'OC_formd_map.json'), 'w'), indent=1)
print('Form D firms:', len(NEW), 'new,', len(FIX), 'address fixes; map', len(MAP))
