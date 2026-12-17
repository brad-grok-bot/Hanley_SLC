#!/usr/bin/env python3
"""SD step 2: Form D address clusters (work/SD/formd_clusters.txt) and the SEC adviser roster (work/SD/adviser_re.json, Dec 2026
file) tied to sponsors; writes metros/SD_formd_map.json, which drives formd_signals.py SD.
New sponsors are added with an EDGAR filing (or the SEC adviser list) as source; known firms get the filing address as HQ evidence
and, where the street places it, their region (La Jolla Village Dr / Executive Sq / Towne Centre / Sorrento / El Camino Real in
Carmel Valley -> La Jolla, UTC, Del Mar & North City; B St / 1st Ave downtown -> Central SD & Coronado).
Sites opened 2026-12-17: diversyfund.com (contact page 404), lljventures.com (750 B Street Ste 3020, SD 92101),
homefedcorporation.com (1903 Wright Pl Ste 220, Carlsbad 92008), missiondrivenfinance.com, stepstonegroup.com.
caltier.com is behind a bot wall (not retried); CoastEdge lists only social links as its site on the SEC roster (not stored).
Unresolved clusters (not firms yet): 11710 El Camino Real 'United Legacy / *TRE' LLCs, 9255 Towne Centre 'Home Love Series Fund',
7020 Whitewater Carlsbad 'Ocean Park Ventures', 512 Via de la Valle 'Miramar Lending' LLCs, 14271 Danielson Poway single assets,
550 W B St 'AZI' LPs, 991 Lomas Santa Fe 'IPG Cassia', 2081 N Marshall El Cajon MHC LLCs, 3790 Via de la Valle 'SPRE' LLCs,
312 S Cedros 'FCA' GP investors; lenders not added: TaliMar Income Fund (16880 W Bernardo)."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
fd = json.load(open(os.path.join(ROOT, 'work', 'SD', 'formd_issuers.json')))
ADV = 'https://www.sec.gov/data-research/sec-markets-data/information-about-registered-investment-advisers-exempt-reporting-advisers'
NC, CEN = 'La Jolla, UTC, Del Mar & North City', 'Central SD & Coronado'


def filing(addr, name=None):
    hits = [r for r in fd if re.search(addr, r['street'].upper()) and (not name or re.search(name, r['name'], re.I))]
    if not hits: raise SystemExit('no filing ' + addr)
    r = sorted(hits, key=lambda r: r['date'], reverse=True)[0]
    return f"https://www.sec.gov/Archives/edgar/data/{int(r['cik'])}/{r['acc'].replace('-', '')}/", r['name'], len(hits)


# (firm, hq_city, address regex, name regex, business_model, asset_classes, website (opened) , region, notes, aliases)
NEW = [
 ('DiversyFund', 'San Diego', '750 B.? ST', 'DIVERSYFUND', 'Syndicator; Owner-Operator', 'Multifamily', 'https://www.diversyfund.com', CEN,
  'Online MF investment sponsor ($300M+ acquired since 2016, per site); DiversyFund, Inc. Form D at 750 B St, San Diego.', ''),
 ('LLJ Ventures', 'San Diego', '750 B.? ST', 'LLJ', 'Fund Manager / PE', 'Multifamily; Retail', 'https://www.lljventures.com', CEN,
  'Real estate private equity arm of LM Group (founded 1983 in San Diego); office 750 B Street Ste 3020, San Diego 92101 (site); LLJ Escondido / Multifamily Ventures LLCs (Form D).', 'LLJ'),
 ('CoastEdge Partners', 'San Diego', '4655 EXECUTIVE|888 PROSPECT', 'COASTEDGE REAL ESTATE', 'Fund Manager / PE', '', '', NC,
  'Multi-strategy alternatives manager (PE, credit, VC, real estate); SEC-registered adviser, San Diego 92121, 1 RE fund ($381M gross); CoastEdge Real Estate LLC Form D at 4655 Executive Dr.', 'CoastEdge Real Estate'),
 ('CalTier Realty', 'Poway', '14269 DANIELSON', 'CALTIER', 'Non-traded REIT / DST', '', '', '',
  'CalTier REIT I, Inc. Form D at 14269 Danielson St, Poway. Site behind a bot wall (not opened).', 'CalTier REIT'),
]
# SEC adviser roster only (no Form D cluster): (firm, city, zip, bm, ac, website opened, region, notes, aliases)
ADVISERS = [
 ('StepStone Group Real Estate', 'La Jolla', '92037', 'Fund Manager / PE', 'Diversified', 'https://www.stepstonegroup.com', NC,
  'SEC-registered adviser, principal office La Jolla 92037: StepStone Group Real Estate LP, 59 RE funds ($17.2B gross private-fund assets); parent StepStone Group LP.', 'StepStone Group; StepStone Real Estate'),
 ('Mission Driven Finance', 'San Diego', '92110', 'Lender / Debt Fund; Fund Manager / PE', 'RE debt', 'https://www.missiondrivenfinance.com', CEN,
  'SEC exempt reporting adviser, San Diego 92110, 3 RE funds ($139M); impact real estate fund for child-care facilities (site).', ''),
]
# known firms: (firm, address regex, name regex, hq_city override or '', region, note)
FIX = [
 ('Pathfinder Partners', '4380 LA JOLLA VILLAGE|4225 EXECUTIVE SQ|3990 OLD TOWN', 'PATHFINDER', '', NC, 'Form D: Pathfinder Partners Income Fund and property LLCs at 4380 La Jolla Village Dr.'),
 ('Fairfield Residential', '5355 MIRA SORRENTO', 'FAIRFIELD', '', NC, 'Form D: Fairfield CP III REIT, Affordable Housing Preservation Fund and others at 5355 Mira Sorrento Pl; SEC adviser Fairfield Realty Advisors, San Diego 92121 (9 RE funds, $2.8B).'),
 ('MG Properties', '10505 SORRENTO VALLEY', '^MG ', '', NC, 'Form D: MG Citron / Ovation / Parkside investment LPs at 10505 Sorrento Valley Rd.'),
 ('CIRE Equity', '530 B STREET|630 1ST AVE', 'CIRE', '', CEN, 'Form D: CIRE Real Estate Investment Trust and CIRE OpCo I at 530 B Street / 630 1st Ave, downtown San Diego.'),
 ('Realty Income', '11995 EL CAMINO REAL', 'REALTY INCOME', '', NC, 'Form D: Realty Income U.S. Core Plus Fund (REIT) at 11995 El Camino Real, San Diego (Carmel Valley).'),
 ('Westcore', 'WESTCORE', None, '', NC, 'Form D: c/o Westcore Realty, 4350 La Jolla Village Dr.'),
 ('Brixton Capital', 'BRIXTON MANAGER', None, 'Solana Beach', NC, 'Form D: c/o Brixton Manager LLC, 120 S Sierra Ave, Solana Beach.'),
]


def run():
    firms = hcg.load('firms'); MAP = []
    for name, city, a, n, bm, ac, web, reg, notes, al in NEW:
        url, iss, k = filing(a, n)
        rec = dict(firm_name=name, metro='SD', presence='HQ', hq_city=city, hq_state='CA', business_model=bm, asset_classes=ac, aliases=al,
                   website=web, source_url=url, other_sources=web, found_by='FORMD-SD', notes=f'SD Form D: {notes} ({k} filings, e.g., {iss}).')
        if reg: rec['region'] = reg
        if web: rec['verification'] = 'Verified'
        r = hcg.upsert_firm(rec, firms, quiet=True); MAP.append(dict(address=a, name=n, firm=r['firm_name']))
    for name, city, z, bm, ac, web, reg, notes, al in ADVISERS:
        rec = dict(firm_name=name, metro='SD', presence='HQ', hq_city=city, hq_state='CA', business_model=bm, asset_classes=ac, aliases=al,
                   website=web, source_url=ADV, other_sources=web, found_by='ADV-SD', region=reg, notes='SD adviser roster: ' + notes)
        r = hcg.upsert_firm(rec, firms, quiet=True); r['metros']['SD']['hq_zip'] = z
    for name, a, n, city, reg, notes in FIX:
        url, iss, k = filing(a, n); f = hcg.find_firm(firms, dict(firm_name=name))
        if not f: raise SystemExit('missing ' + name)
        rec = dict(firm_name=f['firm_name'], metro='SD', presence='HQ', other_sources=url, found_by='FORMD-SD', region=reg, notes='SD ' + notes)
        if city: rec.update(hq_city=city, hq_state='CA', _override=True)
        hcg.upsert_firm(rec, firms, quiet=True)
        MAP.append(dict(address=a, name=n, firm=f['firm_name']))
    hcg.save('firms', firms)
    json.dump(MAP, open(os.path.join(ROOT, 'metros', 'SD_formd_map.json'), 'w'), indent=1); print('map rows', len(MAP))


if __name__ == '__main__':
    run()
