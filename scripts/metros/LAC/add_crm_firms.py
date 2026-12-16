#!/usr/bin/env python3
"""LA County (LAC) build, step 9 (last): Recruit CRM read-only pull-in.
The CRM company list (442 companies, read with list_companies on 2026-12-16; no CRM writes) was matched by normalized name
against the db. Nothing from the CRM is stored except an 'In CRM' value in on_hanley_list (existing 'Yes' kept as 'Yes; In CRM').
No CRM contacts, emails, phones, owners or notes are stored. The CRM list itself is not saved in the repo.

CRM companies that were not yet LA firms in the db were added only when a public source opened here confirmed an LA County
HQ or staffed office: the firm's own site (site_find.py --extra / direct page check, robots-checked) or a trade-press post.
Rejected on review (not LA, or not an investor): Woodspear (HQ Denver; Redondo Beach is a manager listing), IEQ Capital (wealth
manager), Takenaka Partners (M&A advisor), Echelon Partners (wealth-management M&A advisor), Huntington Industrial (Englewood CO),
Outrigger (Chicago / Irvine), Clear Height (Oak Brook IL), REDCO (San Francisco), Provender (Newport Beach), 1031 Crowdfunding
(Irvine), plus banks, brokers, accounting firms and national managers with no confirmed LA office.
Unresolved (left out): CommonWealth Partners, Westland Real Estate Group, Sentinel Peak Capital Partners, ETHOS Real Estate,
Kairos Investment Management, Tokyu Land US (no site found / no address on site); robots AI-disallow: frontrange.co,
iqhq.com, maxbenjamin.com, westlakerealty.com, wilshire.com.
Note: CRM 'Lowe Property Group' is the Salt Lake City firm (already in db); LA's Lowe (already in db, lowe-re.com) is not
flagged In CRM. CRM 'BOLOUR' = Bolour Associates (already in db from REB/LABJ, HQ confirmed on its site)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
FB = 'CRM-LAC'
REB = 'https://rebusinessonline.com/'

# (name, presence, hq_city, hq_state, zip, business_model, asset_classes, source_url, website, notes, in_crm, verified)
NEW = [
 ('Rising Realty Partners', 'HQ', 'Los Angeles', 'CA', '90071', 'Owner-Operator; Fund Manager / PE', 'Office; Industrial',
  'https://www.risingrp.com/', 'https://www.risingrp.com/',
  'Site: privately owned RE investment and operating firm headquartered in Los Angeles (601 W 5th St, Ste 215); acquires, develops and manages commercial property nationally.', 1, 1),
 ('Miramar Capital', 'HQ', 'Los Angeles', 'CA', '90025', 'Fund Manager / PE; Developer', 'Diversified',
  'https://www.miramarcapital.com/', 'https://www.miramarcapital.com/',
  'Site: investment firm based in Los Angeles with a Silicon Valley regional office; HQ 11100 Santa Monica Blvd Ste 240. CRM: Miramar Capital Advisors.', 1, 1),
 ('Newport Real Estate Partners', 'HQ', 'Los Angeles', 'CA', '90024', 'Fund Manager / PE; Lender / Debt Fund', 'Diversified; RE debt',
  'https://www.nrepllc.com/', 'https://www.nrepllc.com/',
  'Site: HQ 10960 Wilshire Blvd (Westwood); private equity, credit solutions, tactical opportunities; offices NY, Newport Beach, Bay Area, Seattle, Atlanta.', 1, 1),
 ('Steerpoint Capital', 'HQ', 'Los Angeles', 'CA', '90024', 'Owner-Operator; Fund Manager / PE', 'Diversified',
  'https://www.steerpointcapital.com/', 'https://www.steerpointcapital.com/',
  'Site: commercial real estate strategies, investments and advisory; 10880 Wilshire Blvd Ste 1280 (Westwood).', 1, 1),
 ('Shapell Properties', 'HQ', 'Los Angeles', 'CA', '90025', 'Owner-Operator; Developer', 'Retail; Office; Medical office; Industrial; Multifamily',
  'https://www.shapell.com/', 'https://www.shapell.com/',
  'Site: retail, office, medical office, industrial and residential properties; 1990 S. Bundy Dr Ste 500, Los Angeles.', 1, 1),
 ('Nimes Real Estate', 'HQ', 'Beverly Hills', 'CA', '90212', 'Owner-Operator', 'Multifamily; Student housing',
  'https://www.nimesrealestate.com/', 'https://www.nimesrealestate.com/',
  'Site: multifamily and student housing investor; 9595 Wilshire Blvd Ste 600, Beverly Hills.', 1, 1),
 ('Ocean West Capital Partners', 'HQ', 'El Segundo', 'CA', '90245', 'Fund Manager / PE', 'Diversified',
  'https://www.oceanwestcp.com/', 'https://www.oceanwestcp.com/',
  'Site: real estate investment company; Los Angeles Headquarters 2101 Rosecrans Ave Ste 3270, El Segundo; offices SF, DC, NY.', 1, 1),
 ('Prism Places', 'HQ', 'Santa Monica', 'CA', '90401', 'Owner-Operator; Developer', 'Retail; Mixed-use',
  'https://www.prismplaces.com/', 'https://www.prismplaces.com/',
  'Site: place-making owner/developer; address 395 Santa Monica Place, Santa Monica.', 1, 1),
 ('Alliant Communities', 'HQ', 'Calabasas', 'CA', '91302', 'Developer; Owner-Operator', 'Affordable housing; Multifamily',
  'https://www.alliantcommunities.com/', 'https://www.alliantcommunities.com/',
  'Site: 30-year affordable housing developer (development, preservation, LIHTC); 26050 Mureau Rd Ste 101, Calabasas.', 1, 1),
 ('IDS Real Estate Group', 'HQ', 'Los Angeles', 'CA', '90071', 'Owner-Operator; Property Manager', 'Office; Retail; Industrial',
  'https://www.idsrealestate.com/', 'https://www.idsrealestate.com/',
  'Site: real estate investment management, landlord and tenant services; offices listed LA first (515 S. Figueroa St, 16th Fl) and San Diego.', 1, 1),
 ('CIRE Equity', 'Office', 'San Diego', 'CA', '', 'Fund Manager / PE', 'Diversified',
  'https://www.cireequity.com/', 'https://www.cireequity.com/',
  'Site: vertically integrated RE private equity firm; corporate HQ 630 1st Ave, San Diego; Los Angeles office 7319 Beverly Blvd #7 (90036).', 1, 1),
 ('Hager Pacific Properties', 'Office', 'Newport Beach', 'CA', '', 'Fund Manager / PE; Owner-Operator', 'Industrial',
  'https://www.hagerpacific.com/', 'https://www.hagerpacific.com/',
  'Site: offices Newport Beach (4100 Newport Place, listed first), Los Angeles (8222 Melrose Ave) and San Fernando Valley (15910 Ventura Blvd, Encino); industrial (Bandini Commerce).', 1, 1),
 ('Northwood Investors', 'Office', 'New York', 'NY', '', 'Fund Manager / PE', 'Diversified',
  'https://northwoodinvestors.com/', 'https://northwoodinvestors.com/',
  'Site: Los Angeles office 11355 W. Olympic Blvd Ste 350E (90064); HQ New York.', 1, 1),
 ('QuadReal Property Group', 'Office', 'Vancouver', 'BC', '', 'Institutional Investor', 'Diversified',
  'https://quadreal.com/', 'https://quadreal.com/',
  'Site: Los Angeles office 100 Wilshire Blvd Ste 940, Santa Monica (90401); HQ Vancouver.', 1, 1),
 ('Hunt Capital Partners', 'HQ', 'Los Angeles', 'CA', '', 'Syndicator', 'Affordable housing; Senior housing',
  REB + 'avenue-completes-affordable-housing-project-in-northwest-houston/', '',
  'REB: "Los Angeles-based Hunt Capital Partners" LIHTC equity (2022); $37M LIHTC for Sylmar seniors rehab (2024-09). Site not found. CRM has two records (Hunt Capital Partners / Hunt Capital Partners, LLC).', 1, 0),
 ('Summit Equity Investments', 'HQ', 'Los Angeles', 'CA', '', 'Owner-Operator', 'Multifamily',
  REB + 'colliers-mortgage-provides-8-8m-fannie-mae-loan-for-tindall-park-apartments-in-charlotte/', '',
  'REB: borrower is "Los Angeles-based Summit Equity Investments" (Charlotte apartments, 2022-05). Site not found (summitequity.com is a different firm).', 1, 0),
]
OTHER = {'Hunt Capital Partners': REB + 'hunt-provides-lihtc-financing-for-rehabilitation-expansion-of-seniors-housing-project-in-san-fernando-valley/'}
OFFICE_REGION = {'CIRE Equity': 'Central LA', 'Hager Pacific Properties': 'San Fernando Valley & North County',
                 'Northwood Investors': 'Westside', 'QuadReal Property Group': 'Westside'}
ALIASES = {'Oaktree Capital Management': 'Oaktree Capital Management, L.P.'}

# LAC firms already in the db that are in the CRM (name match reviewed by hand)
IN_CRM = ['Alexandria Real Estate Equities', 'American Realty Advisors', 'Arc Capital Partners', 'Ares Management', 'BH Properties',
 'BKM Capital Partners', 'BLDG Partners', 'Barings', 'Breakthrough Properties', 'Brixton Capital', 'CIM Group', 'CapRock Partners',
 'Carmel Partners', 'Center Capital Partners', 'Cohen Asset Management', 'Cottonwood Group', 'DPI Retail', 'Decron Properties',
 'Dedeaux Properties', 'Entrada Partners', 'ExchangeRight', 'GPI Companies', 'Gelt Venture Partners', 'Hackman Capital Partners',
 'Harbor Group International', 'Hudson Pacific Properties', 'J.P. Morgan Asset Management', 'JRK Property Holdings',
 'Karney Properties', 'Kayne Anderson Real Estate', 'Kilroy Realty', 'Lincoln Avenue Communities', 'MJW Investments', 'Macerich',
 'Marble Partners Management', 'PCCP', 'Panattoni Development', 'Peakstone Realty Trust', 'Prologis', 'Public Storage',
 'Regent Properties', 'Rexford Industrial', 'SoLa Impact', 'Standard Communities', 'Stockbridge', 'Stockdale Capital Partners',
 'Thrive Living', 'Tides Equities', 'Trammell Crow Residential', 'TruAmerica Multifamily', 'Turner Impact Capital',
 'Unibail-Rodamco-Westfield', 'Vivmark Residential', 'Welltower', 'Westwood Financial', 'Oaktree Capital Management',
 'Bolour Associates']  # CRM 'BOLOUR'


def flag(f):
    v = f.get('on_hanley_list') or ''
    if 'In CRM' not in v: f['on_hanley_list'] = (v + '; In CRM') if v else 'In CRM'


def run():
    firms = hcg.load('firms'); n = 0
    for name, pres, city, st, z, bm, ac, src, web, notes, crm, ver in NEW:
        rec = dict(firm_name=name, metro='LAC', presence=pres, hq_city=city, hq_state=st, business_model=bm, asset_classes=ac,
                   source_url=src, other_sources=OTHER.get(name, ''), website=web, found_by=FB, notes='LAC: ' + notes)
        if pres == 'Office': rec['locations'] = 'LA County office'
        r = hcg.upsert_firm(rec, firms, quiet=True); n += 1
        if z:
            r['metros']['LAC']['hq_zip'] = z
            reg = hcg.zip_region(z, 'LAC') or hcg.city_region(city, 'LAC')
            if reg: r['metros']['LAC']['region'] = reg
        elif pres == 'HQ' and hcg.city_region(city, 'LAC'):
            r['metros']['LAC']['region'] = hcg.city_region(city, 'LAC')
        if name in OFFICE_REGION: r['metros']['LAC']['region'] = OFFICE_REGION[name]
        r['verification'] = 'Verified' if ver else 'Partial'
        if crm: flag(r)
    by = {f['firm_name']: f for f in firms}
    for k, a in ALIASES.items(): by[k]['aliases'] = hcg.merge_list(by[k].get('aliases'), a)
    miss = [x for x in IN_CRM if x not in by]
    if miss: raise SystemExit('IN_CRM not in db: ' + ', '.join(miss))
    for x in IN_CRM: flag(by[x])
    hcg.save('firms', firms)
    print('new/updated from CRM pass', n, '| flagged In CRM', sum(1 for f in firms if 'In CRM' in (f.get('on_hanley_list') or '')))


if __name__ == '__main__':
    run()
