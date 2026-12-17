#!/usr/bin/env python3
"""Orange County (OC) build, step 9 (last): Recruit CRM read-only pull-in.
The CRM company list (442 companies, read with list_companies on 2026-12-17; no CRM writes) was matched by normalized name
against the OC firms in the db, then every hit was reviewed by hand. Nothing from the CRM is stored except an 'In CRM' value in
on_hanley_list (an existing 'Yes' is kept as 'Yes; In CRM'). No CRM contacts, emails, phones, owners or notes are stored, and
the CRM list itself is not saved in the repo.

CRM companies that were not yet OC firms were added only where the firm's own site (robots-checked, homepage plus contact page)
showed an OC HQ, an OC office or a named OC asset.
Name-match hits rejected on review (different firms): Alliance Industrial Co. vs Alliance Residential; American Realty
Advisors vs American Healthcare REIT; Center Capital Partners vs Center Street Lending; Clear Height Properties vs Clear Capital;
Lincoln Avenue Communities vs Lincoln Property Co.; Pacific Industrial vs PIMCO; Pacifica Companies vs Pacifica Hotels; Red
Mountain Capital Advisors vs Red Mountain Group; Sunstone Two Tree vs Sunstone Hotel Investors; Wilshire / Wilshire Properties vs
Wilshire Finance Partners; Transwestern / Transwestern Investment Group vs Transwestern Development Company (separate affiliates);
Lowe Property Group (the SLC firm) vs Lowe; Four Peaks Multifamily vs FPA Multifamily.
Checked, not OC: Cahill Equities (Diamond Bar), WPT Capital (Santa Ana Ave is a Fontana asset), Westland's HQ (Long Beach; added
as Portfolio only below), CIRE Equity (San Diego / LA). Robots AI-disallow (skipped): starboardrealtyadvisors.com, talonvest.com
(also a debt/equity advisor, not an investor), gid.com, plus the LAC-logged frontrange.co, iqhq.com, maxbenjamin.com,
westlake-realty.com, wilshire.com. Talonvest, banks, brokers, accounting firms and wealth managers are excluded by rule."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
FB = 'CRM-OC'

# (name, presence, hq_city, hq_state, zip, oc_city, business_model, asset_classes, source_url, website, aliases, notes)
NEW = [
 ('MBK Real Estate', 'HQ', 'Irvine', 'CA', '92614', 'Irvine', 'Developer; Owner-Operator', 'Multifamily; Senior housing; Industrial',
  'https://www.mbk.com/contact/', 'https://www.mbk.com/', 'MBK Real Estate Companies; MBK Rental Living; MBK Real Estate LLC',
  'Site: MBK Real Estate LLC, 4 Park Plaza Ste 1700, Irvine; companies MBK Rental Living, MBK Senior Living, MBK Industrial '
  'Properties; acquisition & development. MBK Rental Living (mbkrentalliving.com) lists the same Irvine address and an Anaheim community.'),
 ('Picerne Group', 'HQ', 'Newport Beach', 'CA', '92660', 'Newport Beach', 'Developer; Owner-Operator', 'Multifamily',
  'https://picernegroup.com/contact', 'https://picernegroup.com/', 'The Picerne Group',
  'Site: 5000 Birch St Ste 600, Newport Beach; investment, development, construction and residential divisions; OC assets One '
  'Uptown Newport (Newport Beach) and Blu (Laguna Niguel).'),
 ('BCT Development', 'HQ', 'Newport Beach', 'CA', '92660', 'Newport Beach', 'Developer', 'Multifamily; For-sale residential',
  'https://bctdevelopment.com/', 'https://bctdevelopment.com/', '',
  'Site: Newport Beach-based multifamily development firm (1400 Newport Center Dr Ste 200); townhome rental communities in '
  'Southern California; strategic partnership with Bain Capital Real Estate.'),
 ('Bluecore Residential', 'HQ', 'Newport Beach', 'CA', '92660', 'Newport Beach', 'Fund Manager / PE; Owner-Operator; Developer',
  'Multifamily', 'https://www.bluecoreresidential.com/', 'https://www.bluecoreresidential.com/', 'Bluecrest Residential',
  'Site: vertically integrated multifamily investment and operating platform; 610 Newport Center Dr Ste 335, Newport Beach. '
  'CRM name Bluecrest Residential: bluecrestresidential.com redirects to bluecoreresidential.com (treated as the same firm; confirm).'),
 ('Outrigger Industrial', 'Office', 'Chicago', 'IL', '', 'Irvine', 'Fund Manager / PE; Owner-Operator', 'Industrial',
  'https://outriggerindustrial.com/contact', 'https://outriggerindustrial.com/', '',
  'Site: HQ 222 S. Riverside Plaza, Chicago; Southern California office 2030 Main St Ste 1300, Irvine.'),
 ('Xebec Realty', 'Office', '', '', '', 'Seal Beach', 'Fund Manager / PE; Developer', 'Industrial',
  'https://xebecrealty.com/contact', 'https://xebecrealty.com/', 'Xebec; Xebec Asset Management',
  'Site: privately held firm investing in bulk logistics, infill/last-mile and light industrial; Xebec Logistics Trust (open-ended '
  'fund). Offices: Dallas, Orange County (3030 Old Ranch Pkwy Ste 260, Seal Beach), Jersey City, Atlanta. HQ not labeled on site.'),
 ('Community Preservation Partners', 'Office', '', '', '', 'Irvine', 'Owner-Operator; Developer', 'Affordable housing',
  'https://cpp-housing.com/', 'https://cpp-housing.com/', 'CPP Housing; CPP',
  'Site: affordable housing preservation owner; West Coast office 17782 Sky Park Circle, Irvine; East Coast office Reston, VA. '
  'HQ not labeled on site.'),
 ('Virtú Investments', 'Portfolio only', '', '', '', 'Laguna Niguel', 'Owner-Operator', 'Multifamily',
  'https://www.virtuinvestments.com/', 'https://www.virtuinvestments.com/', 'Virtu Investments',
  'Site portfolio lists Vilara (Laguna Niguel) among 24,000+ units, mostly California and Las Vegas. No OC office; HQ not on site.'),
 ('Westland Real Estate Group', 'Portfolio only', 'Long Beach', 'CA', '', '', 'Owner-Operator', 'Retail; Multifamily; Manufactured housing',
  'https://www.westlandrealestategroup.com/', 'https://www.westlandrealestategroup.com/', 'Amusement Industry, Inc.',
  'Site: retail properties span 1.4M SF across LA County, Orange County and Inland Empire; apartments and manufactured homes; '
  '520 W. Willow St, Long Beach (Amusement Industry, Inc. dba Westland Real Estate Group). OC asset cities not listed.'),
]

# Registry (theregistrysocal.com WP archive, work/OC/wp_registry.json) headlines for the firms added here; checked on 2026-12-17.
# Skipped: the Xebec 2026-10-13 LA spec-industrial roundup (Xebec not the subject); 'Westland Development' (a different firm).
REG = 'https://theregistrysocal.com/'
SIGNALS = [
 ('MBK Real Estate', 'Exit / Sale', '2026-09-01', 'MBK Rental Living (with Haseko) sells 315-unit Zia Apartments, Anaheim, to TA Realty',
  '$147.5MM', REG + 'ta-realty-buys-mbk-rental-livings-315-unit-zia-apartments-in-anaheim-for-147-5mm/'),
 ('MBK Real Estate', 'New project', '2025-03-20', 'MBK Rental Living opens Solana at Duarte Station (292 units)', '',
  REG + 'mbk-rental-living-opens-solana-at-duarte-station/'),
]

# OC firms already in the db that are in the CRM (name match reviewed by hand; CRM spelling in comments where it differs)
IN_CRM = ['1031 Crowdfunding', '3 Industrial', 'Affinius Capital', 'American Healthcare REIT', 'Ares Management',
 'Artemis Real Estate Partners', 'Avanath Capital Management', 'BH Properties', 'BKM Capital Partners', 'BLDG Partners', 'Barings',
 'Bendetti', 'Bolour Associates',  # CRM 'BOLOUR'
 'Kurv Industrial',  # CRM 'Bridge Industrial' (Kurv is the former Bridge Industrial, per its alias)
 'Bridge Investment Group', 'Buchanan Street Partners', 'Burnham-Ward Properties', 'CapRock Partners',
 'Clear Capital',  # CRM 'Clear Capital, LLC' (the Irvine multifamily investor that bought in Utah)
 'Core Spaces', 'Dedeaux Properties', 'EQT Real Estate', 'Gelt Venture Partners', 'Gerrity Group', 'Greystar',
 'H&S Ventures',  # CRM 'OCVIBE'
 'Hager Pacific Properties', 'Harrison Street', 'IDS Real Estate Group', 'IRA Capital', 'Irvine Company',  # also 'Irvine Company Office'
 'KBS', 'KORE Investments', 'Kairos Investment Management Company', 'LBA Logistics',  # CRM 'LBA' and 'LBA Logistics'
 'Laguna Point Properties', 'Mark IV Capital', 'Newport Real Estate Partners', 'Ocean West Capital Partners', 'PGIM Real Estate',
 'Panattoni Development', 'Prologis', 'Provender Partners', 'Revitate', 'Rexford Industrial', 'Sagard Real Estate',
 'Sares Regis Group', 'Stockbridge', 'TA Realty', 'TPG Angelo Gordon', 'Tailwind Investment Group', 'Terreno Realty',
 'Tishman Speyer', 'Toll Brothers', 'Tri Pointe Homes', 'TruAmerica Multifamily', 'Warmington Properties', 'Western Realco',
 'Westport Properties', 'Westwood Financial']


def flag(f):
    v = f.get('on_hanley_list') or ''
    if 'In CRM' not in v: f['on_hanley_list'] = (v + '; In CRM') if v else 'In CRM'


def run():
    firms = hcg.load('firms'); n = 0
    for name, pres, city, st, z, occity, bm, ac, src, web, al, notes in NEW:
        rec = dict(firm_name=name, metro='OC', presence=pres, hq_city=city, hq_state=st, business_model=bm, asset_classes=ac,
                   source_url=src, website=web, aliases=al, found_by=FB, notes='OC CRM check (site): ' + notes)
        if pres != 'HQ' and occity: rec['locations'] = occity
        r = hcg.upsert_firm(rec, firms, quiet=True); n += 1
        oc = r['metros']['OC']
        if z: oc['hq_zip'] = z
        reg = hcg.city_region(occity, 'OC') if occity else None
        if reg: oc['region'] = reg
        elif not occity: oc['region'] = hcg.METROS['OC']['region_default']  # OC asset named but city not given
        if pres == 'HQ' and st == 'CA' and hcg.city_region(city, 'OC'): r['hq_metro'] = 'OC'
        r['verification'] = 'Verified'
        flag(r)
    by = {f['firm_name']: f for f in firms}
    miss = [x for x in IN_CRM if x not in by or 'OC' not in (by[x].get('metros') or {})]
    if miss: raise SystemExit('IN_CRM not an OC firm in db: ' + ', '.join(miss))
    for x in IN_CRM: flag(by[x])
    hcg.save('firms', firms)
    sig = hcg.load('signals')
    for fname, typ, d, head, amt, url in SIGNALS:
        hcg.add_signal(dict(firm_id=by[fname]['firm_id'], signal_type=typ, date=d, headline=head, amount=amt, source_url=url,
                            found_by='REG-OC'), sig, quiet=True)
    hcg.save('signals', sig)
    oc = [f for f in firms if 'OC' in (f.get('metros') or {})]
    print('new/updated from CRM pass', n, '| OC firms flagged In CRM', sum(1 for f in oc if 'In CRM' in (f.get('on_hanley_list') or '')),
          '| OC firms', len(oc))


if __name__ == '__main__':
    run()
