#!/usr/bin/env python3
"""v2 universe expansion from Western Real Estate Business (rebusinessonline.com) Utah posts, 2021-2026.
Article indexes refer to the date-desc sort of the Utah-filtered corpus (see reb_review.txt)."""
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import hcg
d = json.load(open('/tmp/claude-0/s/499092863914/scratchpad/v2/reb_ut.json'))
d.sort(key=lambda o: o['date'], reverse=True)
U = lambda *ix: [d[i]['url'] for i in ix]
T = lambda i: d[i]['title']
FB = 'V2-REB'
# (name, presence, hq_city, hq_state, business_model, asset_classes, idx, notes, extra)
NEW = [
 ('Extra Space Storage', 'HQ', 'Salt Lake City', 'UT', 'Public REIT; Owner-Operator', 'Self-storage', [213, 109, 214], 'NYSE: EXR. Salt Lake City-based self-storage REIT; acquired Life Storage ($12.7B, 2023). Large corporate AM/acquisitions/finance teams in SLC.', {'size_band': 'XL ($10B+ AUM)'}),
 ('Fort Street Partners', 'HQ', 'Salt Lake City', 'UT', 'Developer; Owner-Operator', 'Medical office; Office', [116, 64, 106, 139], 'SLC-based; $150M programmatic JV with Chestnut Healthcare RE (2025); bought Daybreak Corporate Center (177k SF, 2025) and Lehi Spectrum. On Hanley list.', {'on_hanley_list': 'Yes'}),
 ('Shamrock Communities', 'HQ', 'Salt Lake City', 'UT', 'Owner-Operator; Developer', 'Multifamily', [47], 'Article (Dec 2025) calls it Salt Lake City-based; sold 312-unit Indiana portfolio. v1 lead said Plainfield IN - HQ conflict, verify.', {}),
 ('Reef Capital Partners', 'HQ', 'Lehi', 'UT', 'Developer; Fund Manager / PE', 'Hospitality; Mixed-use', [16], 'Lehi-based resort/hospitality developer (Black Desert, Coco Palms HI $431M financing 2026). NAIOP Utah Developer of the Year (per news).', {}),
 ('Ceifa Capital', 'HQ', '', 'UT', 'Owner-Operator', 'Multifamily', [19], 'Utah-based buyer of $52.4M Virginia multifamily (2026). Utah city not stated.', {}),
 ('Surge Investment Group', 'HQ', '', 'UT', 'Owner-Operator', 'Multifamily', [59], 'Utah-based owner of Zoe Apartments (Waco, 214u).', {}),
 ('Arete Collective', 'HQ', '', 'UT', 'Developer', 'Land / Master-planned; Hospitality', [117], 'Utah-based developer; Thomas Ranch (TX) master plan with Wasatch Group ($106M bonds, 2024).', {'aliases': 'Areté Collective'}),
 ('Trinnium Equity Group', 'HQ', '', 'UT', 'Owner-Operator; Syndicator', 'Multifamily', [228, 272], 'Utah-based buyer of Texas multifamily (2022-23).', {}),
 ('GreenLight Equity Group', 'HQ', 'Salt Lake City', 'UT', 'Owner-Operator', 'Multifamily', [310], 'SLC-based; bought 192 units in Oklahoma City (2021).', {}),
 ('TM Equities', 'HQ', 'Salt Lake City', 'UT', 'Owner-Operator', 'Multifamily', [354], 'SLC-based; bought Watermark at Gilbert Place ($84.3M, 2021).', {}),
 ('MCRE', 'HQ', 'Salt Lake City', 'UT', 'Owner-Operator', 'Multifamily; Hospitality', [291], 'SLC-based investment firm; hotel-to-residential conversion in Houston (2022).', {}),
 ('OZ Impact Funds', 'HQ', 'Salt Lake City', 'UT', 'Fund Manager / PE', 'Manufactured housing', [350], 'SLC-based; bought $100M five-state manufactured housing portfolio (2021).', {}),
 ('Bridge Founders Group', 'HQ', 'Sandy', 'UT', 'Owner-Operator', 'SFR / BTR', [251], 'Sandy-based; bought $30.1M SFR community in Phoenix (2022).', {}),
 ('The Ninigret Group', 'HQ', 'Salt Lake City', 'UT', 'Developer; Owner-Operator', 'Industrial', [339], 'SLC-based industrial developer/owner; $13M Colorado facility (2021).', {}),
 ('Novva Data Centers', 'HQ', '', 'UT', 'Developer; Owner-Operator', 'Data center', [105], 'Regional operator of 100-acre SLC data center campus; $2B financing with CIM Group (2025).', {}),
 ('Smith Entertainment Group', 'HQ', 'Salt Lake City', 'UT', 'Developer', 'Mixed-use; Retail', [135], 'SEG bought The Shops at South Town (Sandy) for NHL practice facility; downtown sports/entertainment district developer.', {'aliases': 'SEG'}),
 # out-of-state, active in SLC area (Portfolio only) - business development
 ('Brixton Capital', 'Portfolio only', 'San Diego', 'CA', 'Owner-Operator; Fund Manager / PE', 'Retail', [1, 274, 292], 'Saratoga Crossroads $31.6M (2026), American Fork Center, Provo Towne Centre.', {}),
 ('Clarion Partners', 'Portfolio only', 'New York', 'NY', 'Fund Manager / PE', 'Industrial', [10, 155, 249], 'Capital partner on SLC spec industrial with Seefried (265k SF, 2026) and ViaWest (340k SF).', {}),
 ('Seefried Industrial Properties', 'Portfolio only', 'Atlanta', 'GA', 'Developer', 'Industrial', [10], '265k SF spec project, SLC (2026).', {}),
 ('ViaWest Group', 'Portfolio only', 'Phoenix', 'AZ', 'Developer; Owner-Operator', 'Industrial', [51, 155, 247, 288, 115], 'Multiple SLC/WVC spec industrial developments 2022-2025 (470k SF with GEM).', {}),
 ('GEM Realty Capital', 'Portfolio only', 'Chicago', 'IL', 'Fund Manager / PE', 'Industrial; Multifamily', [49, 51], 'Equity partner, 470k SF WVC industrial park (2025).', {}),
 ('Asana Partners', 'Portfolio only', 'Charlotte', 'NC', 'Fund Manager / PE', 'Retail', [17, 323], 'Foothill Village ($51M) + $25M redevelopment (2026).', {}),
 ('Manova Partners', 'Portfolio only', '', '', 'Owner-Operator', 'Office', [34], 'Bought 60 Park Ave, 143,806 SF Class A office, Sugar House (2026).', {}),
 ('CRG', 'Portfolio only', 'St. Louis', 'MO', 'Developer', 'Student housing', [35], '693-bed Chapter Salt Lake City with Cole West (2026).', {}),
 ('OCC Industrial', 'Portfolio only', '', '', 'Developer', 'Industrial', [30], '94-acre Northpoint Innovation Park, SLC, JV with Xcel Development (2026).', {}),
 ('PGIM Real Estate', 'Portfolio only', 'Newark', 'NJ', 'Institutional Investor; Fund Manager / PE; Lender / Debt Fund', 'Industrial; Multifamily', [45, 171], 'JV with Dakota Pacific, 450k SF SLC spec industrial (2026); mezz loan Layton. On Hanley list (was v1 lead).', {'on_hanley_list': 'Yes', 'aliases': 'PGIM'}),
 ('Ziff Real Estate Partners', 'Portfolio only', '', '', 'Owner-Operator', 'Retail', [46], 'Riverdale Shopping Center $20M (Dec 2025).', {'aliases': 'ZRP'}),
 ('Westcore', 'Portfolio only', 'San Diego', 'CA', 'Owner-Operator', 'Industrial', [215, 60], 'Raceway Commerce Center WVC $52.2M (2023); sold Utah facility (2025).', {}),
 ('Cowley Companies', 'Portfolio only', '', 'AZ', 'Owner-Operator', 'Industrial', [57], '212,685 SF Spanish Fork warehouse (2025).', {'aliases': 'Cowley Cos.'}),
 ('Longpoint', 'Portfolio only', 'Boston', 'MA', 'Fund Manager / PE', 'Industrial', [66], '1 MSF across two SLC industrial portfolios (2025).', {}),
 ('Stos Partners', 'Portfolio only', '', 'CA', 'Owner-Operator', 'Industrial', [136], '279,233 SF SLC industrial complex (2024).', {}),
 ('Hyde Development', 'Portfolio only', '', '', 'Developer; Owner-Operator', 'Industrial', [122], 'Nine-building SLC industrial portfolio with Mortenson Properties (2024).', {}),
 ('Mortenson Properties', 'Portfolio only', 'Minneapolis', 'MN', 'Developer; Owner-Operator', 'Industrial', [122], 'Nine-building SLC industrial portfolio with Hyde Development (2024).', {}),
 ('Ares Management', 'Portfolio only', 'Los Angeles', 'CA', 'Fund Manager / PE', 'Industrial', [123], 'Ares RE fund bought 325k SF SLC logistics (Nov 2026, JLL); $475M CMBS for 4.8 MSF industrial portfolio. Acquired Black Creek. On Hanley list.', {'on_hanley_list': 'Yes', 'other_sources': 'https://www.jll.com/en-us/newsroom/jll-arranges-sale-of-salt-lake-city-industrial-facility'}),
 ('Continental Realty Corp.', 'Portfolio only', 'Baltimore', 'MD', 'Fund Manager / PE', 'Retail', [127], 'Crossroads of Taylorsville 630k SF (2024).', {}),
 ('Cypress West Partners', 'Portfolio only', '', 'CA', 'Owner-Operator', 'Medical office', [119], 'Renaissance Medical Center Bountiful 112k SF with TPG Angelo Gordon (2024).', {}),
 ('Centerspace', 'Portfolio only', 'Minot', 'ND', 'Public REIT', 'Multifamily', [86], 'NYSE: CSR. Bought Sugarmont Apartments $149M from Cottonwood (2025).', {}),
 ('Extell Development', 'Portfolio only', 'New York', 'NY', 'Developer', 'Hospitality; Mixed-use', [42, 83, 103], 'Deer Valley East Village: Four Seasons ($600M loan), Waldorf Astoria, Canopy.', {}),
 ('CIM Group', 'Portfolio only', 'Los Angeles', 'CA', 'Fund Manager / PE', 'Data center; Diversified', [105], 'Partner with Novva on SLC data center campus ($2B financing, 2025).', {}),
 ('Bow River Capital', 'Portfolio only', 'Denver', 'CO', 'Fund Manager / PE', 'Industrial', [18], 'Hamilton Logistics Center SLC with Hamilton Partners ($44.2M, 2026).', {}),
 ('Arden Group', 'Portfolio only', 'Philadelphia', 'PA', 'Owner-Operator', 'Office', [294, 300, 312], 'With Vesta Realty Partners: Younique HQ, Draper office portfolio 318k SF, Solutionreach (2021-22).', {}),
 ('Alturas Capital Partners', 'Portfolio only', 'Boise', 'ID', 'Fund Manager / PE; Developer', 'Office; Land / Master-planned', [176], 'Sandy Commerce Park office 121k SF (2023); Ogden 14-acre site (v1 lead).', {}),
 ('Sterling Realty Organization', 'Portfolio only', 'Bellevue', 'WA', 'Owner-Operator', 'Office', [328], 'Vista Station Draper office 541k SF (2021).', {}),
 ('St. John Properties', 'Portfolio only', 'Baltimore', 'MD', 'Developer; Owner-Operator', 'Office; Industrial', [245, 252], 'Business parks/office in Pleasant Grove and SLC area (2022).', {}),
 ('Sansone Group', 'Portfolio only', 'St. Louis', 'MO', 'Developer', 'Industrial', [279], '289k SF WVC industrial with Invesco Real Estate (2022).', {}),
 ('Pacific Industrial', 'Portfolio only', '', 'CA', 'Developer', 'Industrial', [238, 326], '824k SF SLC logistics facility (2021-22), forward-sold to Principal.', {}),
 ('Greenlaw Partners', 'Portfolio only', '', 'CA', 'Owner-Operator; Developer', 'Industrial', [267], '$291.5M three-building SLC logistics portfolio with Mirae (2022).', {}),
 ('CenterCal Properties', 'Portfolio only', 'El Segundo', 'CA', 'Developer; Owner-Operator', 'Retail; Mixed-use', [22], 'Whole Foods-anchored retail development near SLC with Perry Commercial (2026).', {}),
 ('Angstrom Development Group', 'Portfolio only', 'Austin', 'TX', 'Developer', 'Hospitality; Mixed-use', [73], 'Mixed-use resort project, Heber Valley (2025).', {}),
 ('Newport National Corp.', 'Portfolio only', '', '', 'Developer; Owner-Operator', 'Industrial; Office', [0, 7], 'Wasatch Gateway Business Park, Springville (acquired May 2026, construction restart); Sundance Bay financing.', {}),
]
rows = hcg.load('firms'); added = 0
for name, pres, city, st, bm, ac, ix, notes, extra in NEW:
    rec = dict(firm_name=name, slc_presence=pres, hq_city=city, hq_state=st, business_model=bm, asset_classes=ac,
               local_team='Yes' if pres in ('HQ', 'Office') else 'No', source_url=U(ix[0])[0],
               other_sources='; '.join(U(*ix[1:])), found_by=FB, notes='V2 (REB): ' + notes,
               multifamily_focus='Primary' if ac.startswith('Multifamily') else ('Secondary' if 'Multifamily' in ac else 'None'))
    rec.update(extra)
    if extra.get('other_sources'): rec['other_sources'] = hcg.merge_list(rec['other_sources'], extra['other_sources'])
    r = hcg.upsert_firm(rec, rows)
# enrich existing firms with non-MF asset classes / facts surfaced here
UPD = [
 ('Vesta Realty Partners', 'Office; Industrial', [271, 294, 300], '1.1 MSF Spanish Fork distribution center (2022); office portfolios with Arden Group.'),
 ('Gardner Group', 'Industrial; Self-storage', [54], 'Lehi self-storage JV sale (2025).'),
 ('Colmena Group', 'Industrial', [181, 75], '280,800 SF Spanish Fork distribution center sale (2023); $1B Gilbert AZ mixed-use.'),
 ('The Ritchie Group', 'Industrial', [97], '3.2 MSF spec industrial park, Spanish Fork (2025).'),
 ('Sundance Bay', 'Office; Industrial; Hospitality', [13, 7, 0], 'Owner of $95.7M Houston/Dallas affordable portfolio; office JV San Marcos; construction lender Springville industrial.'),
 ('Bridge Investment Group', 'Industrial; Senior housing; SFR / BTR', [108, 88, 250], 'Apollo agreed to acquire Bridge for $1.5B (Feb 2025); Bridge Logistics Properties (industrial).'),
 ('PEG Companies', 'Hospitality', [20, 107, 346], 'Hotels in Irving TX, Peabody MA; Austin hotel conversion.'),
 ('Stellar Senior Living', 'Senior housing', [56, 80, 227], 'Added six managed communities AZ/NM (2025); acquisitions 2023-25.'),
 ('Hamilton Partners', 'Industrial', [18], 'Hamilton Logistics Center SLC with Bow River ($44.2M, 2026).'),
 ('Cottonwood Communities', 'Hospitality', [33, 86, 87], 'Cottonwood Group + Domain: Kimpton hotel SLC ($102M, 2026); sold Sugarmont $149M (2025).'),
 ('Millburn & Company', '', [21, 70, 347], 'Out-of-state MF acquisitions: Mesa 339u (2026), Mansfield TX 349u (2025).'),
 ('Six Ridge Partners', 'Industrial; Office', [4, 9, 45, 130, 134], 'JLL equity placement 217u Bluffdale (2026); sold Riverwoods Business Park Provo (2026). As Dakota Pacific (pre-rebrand per v1): PGIM JV 450k SF SLC spec industrial (Jan 2026); Park City office sale (2024).'),
 ('VanTrust Real Estate', 'Industrial; Office', [118, 145], 'WVC 32-acre warehouse site (2024); Salt Lake Lumber Building (2024).'),
 ('Helu Capital', '', [112], 'Helu Development: 336u affordable San Marcos TX (2025).'),
]
for name, ac, ix, note in UPD:
    hcg.upsert_firm(dict(firm_name=name, asset_classes=ac, other_sources='; '.join(U(*ix)), found_by=FB, notes='V2 (REB): ' + note), rows)
hcg.save('firms', rows)
hcg.upsert_firm  # noqa
