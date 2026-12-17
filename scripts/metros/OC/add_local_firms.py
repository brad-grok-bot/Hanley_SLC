#!/usr/bin/env python3
"""OC step 4-5 (local module + thin submarkets): The Registry SoCal (theregistrysocal.com WP API, robots OK; 2,131 OC posts
2021-2026 in work/OC/wp_registry.json) headlines that name an owner/developer/buyer of an OC asset, plus firm sites opened
2026-12-17 to confirm OC offices in thin submarkets (North OC, West OC, South OC).
Refs: 'reg:<title fragment>' resolves to the most recent Registry post whose title contains the fragment; 'http...' is a page opened.
Sites opened: thewarmingtongroup.com (3090 Pullman St, Costa Mesa), olsonhomes.com (HQ 3010 Old Ranch Pkwy, Seal Beach),
interstateequities.com (offices Los Altos, SF, Brea, San Diego), newportrealestatepartners.com (HQ 10960 Wilshire LA; Newport Beach
office), mwinvestmentgroup.com (27702 Crown Valley Pkwy, Ladera Ranch), bixbycapital.com (1501 Quail St, Newport Beach),
laplaca.com (567 San Nicolas Dr, Newport Beach), burnhamusa.com/about-us (860 Newport Center Dr), ranchomissionviejo.com,
costamesachamber.com member page (C.J. Segerstrom & Sons, 3315 Fairview Rd). Not opened: borsteinenterprises.com (AI-disallow),
prescompanies.com and stoneridgecp.com (no content; Stoneridge site gives no address) -> left out. Jadian Capital site: Stamford CT.
Dropped after review: sellers with no remaining OC asset named (MBK Rental Living, Link Logistics, Dunbar, Equity Residential,
First Washington, Jamison Services), lender-only (Thorofare), cancelled deal (Hilco/Ziggurat, later sold to Hoag).
Excluded: owner-users (Broadcom, TP-Link, Edwards, Robinson Pharma, Future Foam, Terra Universal, ChocZero, Disney, Hoag, USA
Volleyball), brokers (Tidemark: brokerage-led), public agencies, lenders-only banks, unnamed private/1031 buyers."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
REG = sorted(json.load(open(os.path.join(ROOT, 'work', 'OC', 'wp_registry.json'))), key=lambda p: p['date'], reverse=True)
def ref(x):
    if x.startswith('http'): return x
    frag = x[4:]
    for p in REG:
        if frag.lower() in p['title'].lower(): return p['url']
    raise SystemExit('no Registry title: ' + frag)
# (name, presence, hq_city, hq_state, model, asset classes, [refs], notes, extra{aliases, loc, website})
ROWS = [
 # ---- site-confirmed OC HQ / offices (thin submarkets first) ----
 ('The Olson Company', 'HQ', 'Seal Beach', 'CA', 'Homebuilder; Developer', 'For-sale residential', ['https://www.olsonhomes.com', 'reg:Olson Company Lands $35MM Loan'], 'Seal Beach-based infill homebuilder (site: HQ 3010 Old Ranch Pkwy); Solana Walk Yorba Linda $35M construction loan (2026).', {'aliases': 'Olson Homes; Olson Company', 'website': 'https://www.olsonhomes.com'}),
 ('MW Investment Group', 'HQ', 'Ladera Ranch', 'CA', 'Developer; Owner-Operator', 'Office; Mixed-use', ['https://www.mwinvestmentgroup.com', 'reg:MW Investment Group Buys'], 'Ladera Ranch-based infill developer (site); bought Fairway Center II Brea 135k SF $27.85M (2026).', {'website': 'https://www.mwinvestmentgroup.com'}),
 ('Rancho Mission Viejo', 'HQ', 'Rancho Mission Viejo', 'CA', 'Developer', 'Land / Master-planned; For-sale residential', ['https://www.ranchomissionviejo.com', 'reg:Rancho Mission Viejo Launches'], 'Master-plan developer and ranch owner of Rancho Mission Viejo (site); 326-home senior village (2025).', {'aliases': 'Rancho Mission Viejo LLC', 'website': 'https://www.ranchomissionviejo.com'}),
 ('Interstate Equities Corporation', 'Office', 'Los Altos', 'CA', 'Fund Manager / PE; Owner-Operator', 'Multifamily', ['https://www.interstateequities.com', 'reg:Interstate Equities Secures'], 'Value-add MF investor since 1981; site lists offices in Los Altos, San Francisco, Brea (3230 E Imperial Hwy) and San Diego; Bryant at Yorba Linda 400u $145M financing (2025).', {'aliases': 'Interstate Equities', 'loc': 'Brea', 'website': 'https://www.interstateequities.com'}),
 ('Warmington Properties', 'HQ', 'Costa Mesa', 'CA', 'Owner-Operator; Developer', 'Multifamily; Office; Industrial; Retail', ['https://www.thewarmingtongroup.com', 'reg:Warmington Properties Lands'], 'Costa Mesa-based (Warmington Group, 3090 Pullman St; site); Jeronimo Business Center Mission Viejo $19M refi (2026). Sister homebuilder Warmington Residential.', {'aliases': 'Warmington Group; The Warmington Group', 'website': 'https://www.thewarmingtongroup.com'}),
 ('C.J. Segerstrom & Sons', 'HQ', 'Costa Mesa', 'CA', 'Developer; Owner-Operator; Family Office', 'Retail; Office; Industrial; Mixed-use', ['https://www.costamesachamber.com/list/member/c-j-segerstrom-sons-2497', 'reg:Segerstrom Completes'], 'Costa Mesa-based family developer/owner (South Coast Plaza); 313k SF South Coast Technology Center Santa Ana, fully leased to Anduril (2026). Chamber listing: 3315 Fairview Rd.', {'aliases': 'Segerstrom; C. J. Segerstrom and Sons'}),
 ('Bixby Land Company', 'HQ', 'Newport Beach', 'CA', 'Fund Manager / PE', 'Industrial; Office', ['https://www.bixbycapital.com', 'reg:Bixby Capital Management Refinances'], 'Newport Beach-based (site: 1501 Quail St #230; same address as Bixby IF REIT Form D filings); refinanced six-property portfolio incl. Newport Beach HQ (2026). bixbyland.com now redirects to bixbycapital.com (site title: Bixby Capital Management / Bixby Land Company).', {'aliases': 'Bixby Capital Management', 'website': 'https://www.bixbycapital.com'}),
 ('La Placa Group', 'HQ', 'Newport Beach', 'CA', 'Developer; Owner-Operator', 'For-sale residential; Diversified', ['https://www.laplaca.com'], 'Second-generation family real estate investment and development firm (site: 567 San Nicolas Dr, Newport Beach); also brokerage.', {'website': 'https://www.laplaca.com'}),
 ('Burnham USA Equities', 'HQ', 'Newport Beach', 'CA', 'Owner-Operator; Developer', 'Office; Retail', ['https://burnhamusa.com/about-us/', 'reg:Burnham USA Equities Lists'], 'Newport Beach-based (site: 860 Newport Center Dr); office and shopping-center owner; Mission Viejo lifestyle center listing (2026).', {'aliases': 'Burnham USA Equities, Inc.', 'website': 'https://burnhamusa.com'}),
 ('Newport Real Estate Partners', 'Office', 'Los Angeles', 'CA', 'Fund Manager / PE', 'Industrial; Diversified', ['https://www.newportrealestatepartners.com', 'reg:Newport Real Estate Partners Acquires'], 'HQ 10960 Wilshire, LA; office in Newport Beach (site); Fullerton Brea Business Park $28.8M (2024).', {'loc': 'Newport Beach', 'website': 'https://www.newportrealestatepartners.com'}),
 # ---- OC assets owned/developed by out-of-area or HQ-unconfirmed firms (Portfolio only) ----
 ('TA Realty', 'Portfolio only', 'Boston', 'MA', 'Fund Manager / PE', 'Multifamily; Industrial', ['reg:TA Realty Buys MBK'], 'Zia Apartments Anaheim 315u $147.5M (2026).', {'loc': 'Anaheim'}),
 ('EQT Real Estate', 'Portfolio only', 'Stockholm', 'SE', 'Fund Manager / PE', 'Industrial', ['reg:EQT Pays $31MM'], 'Nutrawise-occupied warehouse Irvine 91k SF $31M (2026).', {'aliases': 'EQT Exeter; EQT', 'loc': 'Irvine'}),
 ('Galvanize Real Estate', 'Portfolio only', 'San Francisco', 'CA', 'Fund Manager / PE', 'Industrial', ['reg:Galvanize Buys Link Logistics'], 'Three-building 285k SF Tustin industrial portfolio from Link Logistics $74.1M (2026).', {'aliases': 'Galvanize', 'loc': 'Tustin'}),
 ('Berkeley Partners', 'Portfolio only', 'San Francisco', 'CA', 'Fund Manager / PE', 'Industrial', ['reg:Berkeley Partners Acquires'], 'Acacia Business Center Fullerton 202k SF $46M (2026).', {'loc': 'Fullerton'}),
 ('Elion Partners', 'Portfolio only', 'Miami', 'FL', 'Fund Manager / PE', 'Industrial', ['reg:Elion Partners Pays $61MM'], 'Buena Park industrial portfolio $61M (2025).', {'loc': 'Buena Park'}),
 ('Kurv Industrial', 'Portfolio only', 'Chicago', 'IL', 'Fund Manager / PE; Developer', 'Industrial', ['reg:Kurv Industrial Doubles Down', 'reg:Bridge Industrial Buys Two Irvine', 'https://kurvindustrial.com/blog/kurv-industrial-acquires-348230-sf-infill-asset-in-irvine-california/'], 'Formerly Bridge Industrial; 348k SF 9750 Irvine Blvd (2026), 1 Banting Irvine; two Irvine office buys $60M (2024).', {'aliases': 'Bridge Industrial', 'loc': 'Irvine'}),
 ('KSL Capital Partners', 'Portfolio only', 'Denver', 'CO', 'Fund Manager / PE', 'Hospitality', ['reg:KSL Capital Partners Buys'], 'Ritz-Carlton Laguna Niguel (Dana Point) 373 keys, est. ~$600M (2026).', {'loc': 'Dana Point'}),
 ('Northpond Partners', 'Portfolio only', 'Chicago', 'IL', 'Fund Manager / PE', 'Retail', ['reg:Northpond Partners Buys'], 'Link OC retail Anaheim $16.5M, first CA deal (2026).', {'loc': 'Anaheim'}),
 ('LEM Capital', 'Portfolio only', 'Philadelphia', 'PA', 'Fund Manager / PE', 'Multifamily', ['reg:Benedict Canyon Equities and LEM Capital'], 'Sunrise Fountains Anaheim 132u $42.75M with Benedict Canyon Equities (2026).', {'loc': 'Anaheim'}),
 ('Benedict Canyon Equity', 'Portfolio only', '', '', 'Fund Manager / PE', 'Multifamily', ['reg:Benedict Canyon Equities and LEM Capital'], 'Sunrise Fountains Anaheim 132u $42.75M with LEM Capital (2026).', {'aliases': 'Benedict Canyon Equities', 'loc': 'Anaheim'}),
 ('Holland Partner Group', 'Portfolio only', 'Vancouver', 'WA', 'Developer; Owner-Operator', 'Multifamily', ['reg:Holland Partner Group Buys Former Boomers'], 'Former Boomers site Fountain Valley $28.25M for 657 units (2026).', {'loc': 'Fountain Valley'}),
 ('Crosse Partners', 'Portfolio only', '', '', 'Owner-Operator', 'Industrial', ['reg:Crosse Partners Acquires'], 'Huntington Beach 57k SF industrial $17.4M (2026).', {'loc': 'Huntington Beach'}),
 ('Taylor Morrison', 'Portfolio only', 'Scottsdale', 'AZ', 'Homebuilder', 'For-sale residential', ['reg:Taylor Morrison Buys 185,000'], 'Tustin Financial Plaza $68.7M for 145 homes (2026).', {'loc': 'Tustin'}),
 ('Meritage Homes', 'Portfolio only', 'Scottsdale', 'AZ', 'Homebuilder', 'For-sale residential', ['reg:Meritage Homes Buys Aliso Viejo'], 'Aliso Viejo office site $14M for 61 townhomes (2026).', {'loc': 'Aliso Viejo'}),
 ('Lennar', 'Portfolio only', 'Miami', 'FL', 'Homebuilder; Developer', 'For-sale residential; Multifamily', ['reg:Lennar Acquires Los Alamitos', 'reg:TPG Angelo Gordon, Lennar-Backed JV'], 'Los Alamitos office property $65.2M for housing (2025); Von Karman campus Irvine $232M JV with TPG Angelo Gordon (2026).', {'loc': 'Los Alamitos'}),
 ('TPG Angelo Gordon', 'Portfolio only', 'New York', 'NY', 'Fund Manager / PE', 'Office; Multifamily', ['reg:TPG Angelo Gordon, Lennar-Backed JV', 'reg:Angelo Gordon Lists 69,000'], '24-acre Von Karman campus Irvine $232M residential conversion (2026); Anaheim office.', {'aliases': 'Angelo Gordon', 'loc': 'Irvine'}),
 ('Related California', 'Portfolio only', 'San Francisco', 'CA', 'Developer', 'Multifamily; For-sale residential', ['reg:Related California Secures Planning Approval'], 'Twin 22-story condo towers near Fashion Island, Newport Beach approved (2026). OC office to confirm.', {'loc': 'Newport Beach'}),
 ('Almquist', 'Portfolio only', '', '', 'Developer', 'Mixed-use', ['reg:Almquist Wins Exclusive Rights'], 'Exclusive rights for 52-acre mixed-use at Tustin Legacy (2026).', {'loc': 'Tustin'}),
 ('Erickson Senior Living', 'Portfolio only', 'Baltimore', 'MD', 'Developer; Owner-Operator', 'Senior housing', ['reg:Great Park Venture Sells 18 Acres'], '18 acres in Irvine from Great Park Venture $159M (2026).', {'loc': 'Irvine'}),
 ('Confluent Senior Living', 'Portfolio only', '', '', 'Developer', 'Senior housing', ['reg:Confluent Lands Initial Tustin'], '275u Clearwater senior community at Tustin Legacy (2026).', {'aliases': 'Confluent', 'loc': 'Tustin'}),
 ('Nexus Development', 'Portfolio only', '', '', 'Developer; Owner-Operator', 'Senior housing', ['reg:Nexus Development Lands $276MM'], 'Vivante senior communities Newport Beach 395u, $276M refi (2026).', {'loc': 'Newport Beach'}),
 ('Artemis Real Estate Partners', 'Portfolio only', 'Chevy Chase', 'MD', 'Fund Manager / PE', 'Senior housing', ['reg:Artemis, Atria Venture Pays'], 'Atria Newport Beach 168u $88.5M with Atria (2026).', {'aliases': 'Artemis', 'loc': 'Newport Beach'}),
 ('Borstein Enterprises', 'Portfolio only', '', '', 'Owner-Operator', 'Industrial', ['reg:Borstein Enterprises Acquires'], 'Barranca Business Park Irvine 282k SF $94M (2026). Site disallows AI agents: HQ not checked.', {'loc': 'Irvine'}),
 ('KF Partners', 'Portfolio only', '', '', 'Owner-Operator', 'Office', ['reg:KF Partners Acquires'], 'MacArthur Plaza Irvine 152k SF $26.5M (2026).', {'loc': 'Irvine'}),
 ('Harrison Street', 'Portfolio only', 'Chicago', 'IL', 'Fund Manager / PE', 'Medical office; Senior housing', ['reg:Harrison Street & Archer Property JV'], 'Irvine MOB 114k SF $51M refi with Archer Property (2025).', {'loc': 'Irvine'}),
 ('Crescent Heights', 'Portfolio only', 'Miami', 'FL', 'Developer', 'For-sale residential; Multifamily', ['reg:Crescent Heights Lands $210MM'], 'Skyline OC Santa Ana 349 condos, $210M Centerbridge loan (2026).', {'loc': 'Santa Ana'}),
 ('Core Development Group', 'Portfolio only', '', '', 'Developer', 'Office; Multifamily', ['reg:Core Development Group Secures'], '116k SF Santa Ana office tower conversion, $41M construction loan (2026).', {'loc': 'Santa Ana'}),
 ('Red Hook Capital Partners', 'Portfolio only', '', '', 'Owner-Operator', 'Office', ['reg:Red Hook Capital Partners Acquires'], 'Santa Ana 62k SF office $11.3M (2025).', {'loc': 'Santa Ana'}),
 ('WareSpace', 'Portfolio only', '', '', 'Owner-Operator', 'Industrial', ['reg:WareSpace Buys'], 'Santa Ana 124k SF industrial $31.8M (2026).', {'loc': 'Santa Ana'}),
 ('Mx3 Ventures', 'Portfolio only', '', '', 'Owner-Operator', 'Retail', ['reg:Mx3 Ventures Buys'], 'Yorba Linda Town Center $56M (2025).', {'loc': 'Yorba Linda'}),
 ('Transwestern Development Company', 'Portfolio only', 'Houston', 'TX', 'Developer', 'Industrial', ['reg:Transwestern Development Company Pays'], '6.8-acre Brea development site from Rexford $16.5M (2026).', {'loc': 'Brea'}),
 ('Baco Realty', 'Portfolio only', '', '', 'Owner-Operator', 'Office', ['reg:Baco Realty, Bowis Investment'], 'Stadium Centre Anaheim 123,600 SF $19.7M with Bowis Investment (2025).', {'loc': 'Anaheim'}),
 ('Journey Capital', 'Portfolio only', '', '', 'Owner-Operator', 'Hospitality', ['reg:Journey Capital Pays'], 'Holiday Inn Express Anaheim 129 rooms $34.3M (2026).', {'loc': 'Anaheim'}),
 ('Kamla Hotels', 'Portfolio only', '', '', 'Owner-Operator', 'Hospitality', ['reg:Kamla Hotels Buys'], 'Casablanca Inn San Clemente 64 rooms $10.75M (2026).', {'loc': 'San Clemente'}),
 ('So Investment Holdings', 'Portfolio only', '', '', 'Owner-Operator', 'Medical office', ['reg:So Investment Holdings Pays'], 'Mareblu Medical Center Aliso Viejo $24.8M (2026).', {'loc': 'Aliso Viejo'}),
 ('Investment Concepts', 'Portfolio only', '', '', 'Owner-Operator', 'Retail', ['reg:Investment Concepts Acquires'], 'San Clemente shopping center 23,600 SF $21M (2026).', {'loc': 'San Clemente'}),
 ('Monday Properties', 'Portfolio only', 'New York', 'NY', 'Owner-Operator', 'Office', ['reg:Monday Properties'], 'Carlota Tower Laguna Hills 114k SF on market (2026).', {'loc': 'Laguna Hills'}),
 ('Jadian Capital', 'Portfolio only', 'Stamford', 'CT', 'Fund Manager / PE', 'Industrial', ['reg:Jadian Capital Lands', 'https://www.jadiancapital.com'], 'Alcalde Business Center Laguna Hills 37k SF $14.1M (2026).', {'loc': 'Laguna Hills'}),
 ('Bonanni Development', 'Portfolio only', '', '', 'Developer', 'Multifamily', ['reg:Bonanni Development Secures'], 'VRV 300u Beach Blvd Stanton, $108M (2024).', {'loc': 'Stanton'}),
 ('Landsea Homes', 'Portfolio only', '', '', 'Homebuilder', 'For-sale residential', ['reg:Landsea Homes Breaks Ground', 'reg:Landsea Homes Corporation Sells Out'], 'Anaheim 44 townhomes (2024); Avelina San Juan Capistrano 89 units sold out (2024).', {'aliases': 'Landsea Homes Corporation', 'loc': 'Anaheim'}),
 ('Simon Property Group', 'Portfolio only', 'Indianapolis', 'IN', 'Public REIT', 'Retail; Mixed-use', ['reg:Simon Launches Multimillion', 'reg:AMLI and Simon Push'], 'Brea Mall $300M mixed-use overhaul, The Outlets at Orange, Shops at Mission Viejo (2026).', {'aliases': 'Simon', 'loc': 'Brea'}),
 ('AMLI Residential', 'Portfolio only', 'Chicago', 'IL', 'Developer; Owner-Operator', 'Multifamily', ['reg:AMLI and Simon Push'], 'AMLI Brea Skyward 377u beside Brea Mall (2026).', {'aliases': 'AMLI', 'loc': 'Brea'}),
 ('Global Edge Holding', 'Portfolio only', '', '', 'Owner-Operator', 'Office', ['reg:Global Edge Holding Takes'], 'Orange Center Tower 366k SF $63.1M from Lincoln Property (2026).', {'loc': 'Orange'}),
 ('Warland Investments', 'Portfolio only', 'Santa Monica', 'CA', 'Owner-Operator', 'Industrial', ['reg:Warland Investments Lands Tenant'], 'Warland/Cypress Business Center 128k SF lease (2026).', {'loc': 'Cypress'}),
 ('H&S Ventures', 'Portfolio only', '', '', 'Family Office; Developer', 'Multifamily; Mixed-use; Industrial', ['reg:Samuelis Buy 105,000', 'reg:H&S Ventures, Waterford Property Acquire', 'reg:Samueli Family Entity'], 'Samueli family office (OCVIBE $5B district); Edge Apartments Anaheim 371u $153.6M with Waterford (2026); Stadium Tower $72.1M (2025); 105k SF industrial site $65M (2024). Local office not confirmed on an opened page.', {'aliases': 'Samueli Family Office; OCVIBE', 'loc': 'Anaheim'}),
 # ---- existing database firms with new OC deals ----
 ('Rexford Industrial', 'Portfolio only', '', '', '', '', ['reg:Rexford Industrial Sells 92,000', 'reg:Rexford Pays $50MM'], 'Fullerton, Buena Park, Orange industrial (2024-26).', {'loc': 'Fullerton'}),
 ('Bridge Investment Group', 'Portfolio only', '', '', '', '', ['reg:Horizon Apartment Homes Sells', 'reg:Bridge Investment Group Acquires 29,800'], 'Horizon Apartment Homes Santa Ana $129.2M (2024); Anaheim industrial site from Rentokil (2025).', {'loc': 'Santa Ana'}),
 ('BLDG Partners', 'Portfolio only', '', '', '', '', ['reg:BLDG Partners Secures $82MM'], 'Park Vista Anaheim 392u, $82M acquisition loan (2025).', {'loc': 'Anaheim'}),
 ('Cityview', 'Portfolio only', '', '', '', '', ['reg:CityView Buys Newport Summit'], 'Newport Summit office campus Irvine $34.5M (2025).', {'loc': 'Irvine'}),
 ('Dedeaux Properties', 'Portfolio only', '', '', '', '', ['reg:Dedeaux Properties Delivers'], 'Swallows Creek industrial campus San Juan Capistrano 136k SF (2026).', {'loc': 'San Juan Capistrano'}),
 ('BLT Enterprises', 'Portfolio only', '', '', '', '', ['reg:BLT Enterprises Lists'], 'Penske-leased dealerships Santa Ana 61k SF (2025); Costa Mesa transportation facility (2023).', {'loc': 'Santa Ana'}),
 ('Stockbridge Capital Group', 'Portfolio only', '', '', '', '', ['reg:Stockbridge Capital Group Buys'], 'Buena Park industrial 272k SF $99.5M (2025).', {'loc': 'Buena Park'}),
 ('Optimus Properties', 'Portfolio only', '', '', '', '', ['reg:Optimus Properties Pays $34.7MM'], 'Yorba Linda shopping center 61k SF $34.7M (2024).', {'loc': 'Yorba Linda'}),
 ('SALT Development', 'Portfolio only', '', '', '', '', ['reg:SALT Development Unveils'], '498u apartments Anaheim Hills (2024).', {'loc': 'Anaheim Hills'}),
 ('J.F. Shea Co.', 'Portfolio only', '', '', '', '', ['reg:Shea Homes Lands 15.6-Acre'], 'Shea Homes: Yorba Linda Ranch Estates $31.25M (2026); 95 homes San Juan Capistrano rezoning.', {'aliases': 'Shea Homes', 'loc': 'Yorba Linda'}),
 ('PGIM Real Estate', 'Portfolio only', '', '', '', '', ['reg:PGIM Takes Full Ownership'], 'Bella Terra Huntington Beach 1 MSF full ownership (2025); sold Rise and Edge apartments Anaheim (2026).', {'aliases': 'PGIM', 'loc': 'Huntington Beach'}),
 ('Tishman Speyer', 'Portfolio only', '', '', '', '', ['reg:Tishman Speyer Acquires 376-Unit'], 'Rise Apartments Anaheim 376u from PGIM, $88M Freddie loan (2026).', {'loc': 'Anaheim'}),
 ('Hines', 'Portfolio only', '', '', '', '', ['reg:Hines Pays Link Logistics'], '14351 Myford Rd Tustin 147k SF $37.8M (2026).', {'loc': 'Tustin'}),
 ('Barings', 'Portfolio only', '', '', '', '', ['reg:Barings Pays $66.2MM'], 'Village Center at Rose Placentia $66.2M (2026).', {'loc': 'Placentia'}),
 ('Westwood Financial', 'Portfolio only', '', '', '', '', ['reg:Westwood Financial Buys 95,000'], 'Peninsula Marketplace Huntington Beach $56.2M from Blackstone (2026).', {'loc': 'Huntington Beach'}),
 ('Asana Partners', 'Portfolio only', '', '', '', '', ['reg:Asana Partners Acquires 63,000'], 'Crown Valley Center Laguna Niguel $20.5M (2026).', {'loc': 'Laguna Niguel'}),
 ('BKM Capital Partners', 'HQ', '', '', '', '', ['reg:BKM Capital Partners Lands 231,000'], 'Goldenwest Circle Business Park Westminster 231k SF $62M (2026).', {}),
 ('Legacy Partners', 'Portfolio only', '', '', '', '', ['reg:Legacy Partners Proposes'], 'Hive Live 1,050u Costa Mesa proposal (2025).', {'loc': 'Costa Mesa'}),
]
firms = hcg.load('firms'); n = 0
for name, pres, city, st, bm, ac, refs, notes, ex in ROWS:
    ex = dict(ex); loc = ex.pop('loc', ''); urls = [ref(r) for r in refs]
    rec = dict(firm_name=name, metro='OC', presence=pres, source_url=urls[0], other_sources='; '.join(urls[1:]), found_by='LOCAL-OC',
               notes='OC local (Registry/site): ' + notes, **ex)
    if city: rec.update(hq_city=city, hq_state=st)
    if bm: rec['business_model'] = bm
    if ac: rec['asset_classes'] = ac
    if loc: rec['locations'] = loc
    r = hcg.upsert_firm(rec, firms, quiet=True); n += 1
    if r and ex.get('website') and pres in ('HQ', 'Office'): r['verification'] = 'Verified'
hcg.save('firms', firms); print('local rows', n)
