#!/usr/bin/env python3
"""Orange County (OC) build, step 1: curated firms from Western/national Real Estate Business (rebusinessonline.com) posts
2021-2026, plus "<OC city>-based <Firm>" mentions in the wider REB corpus and in The Registry SoCal headlines/excerpts
(theregistrysocal.com WP API; robots OK).
Refs: int = index into work/OC/reb_metro.json (date-desc, as listed in work/OC/reb_review.txt); str = URL of the post that
names the firm's HQ city or the OC deal (REB corpus or The Registry).
Rows: (name, presence, hq_city, business_model, asset_classes, [refs], notes, extra). hq_state CA unless extra['hq_state'].
extra: aliases, loc (OC city of the asset, for Portfolio only rows -> region), region (override), kh (HQ city from the
firm's own name/context, not stated in the post: marks Partial until Phase 4 site check).
Region: derived from hq_city via metros/OC.json regions; OC-HQ firms with no city stay 'OC, area not confirmed'.
Excluded on review (not firms here): brokers/advisors (Faris Lee, Hanley Investment Group, KW Commercial, HPT Realty, JCH,
Graystone Capital Advisors, Anchor Point Capital, National Retail Capital Markets, Talonvest, Gantry, Voit, Lee & Associates),
banks (Union Bank), architects/landscape (HPA, Ridge), owner-users and tenants (Liberated Brands, Del Taco, Broadcom, TP-Link,
Yamaha, Hoag, Chapman University, Northgate Gonzalez, Formosa, Harbinger Motors, MicroVention, Sunland Nutrition, West Capital
Lending, RGP), coworking/operators (Premier Workspaces, Sunrise, Watermark, Ensign), single-asset LLC buyers, and firms gone
by merger (Steadfast Apartment REIT -> Independence Realty Trust, 2021)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
d = json.load(open(os.path.join(ROOT, 'work', 'OC', 'reb_metro.json')))
FB = 'REB-OC'
R = 'https://theregistrysocal.com/'
B = 'https://rebusinessonline.com/'
ROWS = {}

# ---------------- Region pass 1: Irvine, Newport & Airport Area HQ ----------------
ROWS['Irvine/Newport HQ'] = [
 ('Buchanan Street Partners', 'HQ', 'Newport Beach', 'Fund Manager / PE; Lender / Debt Fund', 'Self-storage; Industrial; RE debt', [157, 438, 461, 470, 560, 679, B + 'buchanan-street-partners-acquires-917-unit-self-storage-facility-in-las-vegas/'], 'Newport Beach-based investment manager; self-storage development (Scotts Valley 2026, Las Vegas 2025); affiliate Buchanan Mortgage Holdings lends.', {'aliases': 'Buchanan Street'}),
 ('Advanced Real Estate', 'HQ', 'Irvine', 'Owner-Operator', 'Multifamily', [105, 277, 340, 377, 465, 713, R + 'advanced-real-estate-buys-137-unit-broadway17-apartments-in-santa-ana-for-25-5mm/'], 'Irvine-based MF buyer; Newhope Village Irvine 104u (2025), Broadway17 Santa Ana 137u $25.5M (2026); repeat OC buyer.', {}),
 ('MIG Real Estate', 'HQ', 'Newport Beach', 'Owner-Operator; Fund Manager / PE', 'Multifamily; Office; Medical office', [145, 359, 504, 582, 643, B + 'mig-real-estate-acquires-cedar-rim-apartments-in-newcastle-washington-for-52-9m/'], 'Newport Beach-based; Scottsdale Centre MOB sale (2025); Cedar Rim Apartments WA $52.9M (2022).', {'aliases': 'MIG'}),
 ('CIP Real Estate', 'HQ', 'Irvine', 'Fund Manager / PE', 'Industrial', [90, 170, 208, 211, 113, R + 'cip-real-estate-acquires-200000-sqft-walnut-tech-business-center-for-60-65mm-in-walnut/'], 'Irvine-based industrial investor; JAX Airport Logistics $51.6M (2026), Walnut Tech Business Center $60.65M (2026).', {'aliases': 'CIP'}),
 ('Fountainhead Development', 'HQ', 'Newport Beach', 'Developer', 'Retail; Net lease', [139, 150, 357, 548], 'Newport Beach-based net-lease retail developer (Circle K near Palm Springs 2025).', {}),
 ('Passco Companies', 'HQ', 'Irvine', 'Non-traded REIT / DST; Owner-Operator', 'Multifamily; Retail; Net lease', [462, 577, 585, 673, 61, 616], 'Irvine-based DST sponsor; Longitude 82 Sarasota $115M sale (2022); Hampton Roads MF sale (2026).', {'aliases': 'Passco Cos.; Passco Cos; Passco'}),
 ('LBA Logistics', 'HQ', 'Irvine', 'Fund Manager / PE; Developer', 'Industrial', [564, 595, 607, 636], 'Irvine-based industrial owner-operator; $577.6M CMBS on 25-property national portfolio (2024). Sister firm LBA Realty (office/industrial).', {'aliases': 'LBA Realty; LBA'}),
 ('RanchHarbor', 'HQ', 'Newport Beach', 'Owner-Operator', 'Industrial', [529, 586, 688], 'Newport Beach-based industrial investor; San Dimas infill with Manhattan West (2022).', {}),
 ('Space Investment Partners', 'HQ', 'Newport Beach', 'Owner-Operator', 'Retail', [136, 152, 217, 101, R + 'kite-realty-sells-400000-sqft-fullerton-metrocenter-for-118-5mm/'], 'Newport Beach/Corona del Mar-based retail investor; bought Fullerton Metrocenter $118.5M (2025); sold Costa Mesa center $25.7M.', {}),
 ('Bendetti', 'HQ', 'Irvine', 'Fund Manager / PE', 'Industrial', [65, 151], 'Irvine-based; $71M recap of Sparks NV industrial portfolio with Singerman (2026).', {}),
 ('Bixby Land Company', 'HQ', 'Newport Beach', 'Owner-Operator; Developer', 'Industrial', [556, 592, B + 'fundrise-purchases-industrial-facility-in-south-atlanta-for-30-4m/'], 'Newport Beach/Orange County-based industrial owner-developer (est. 1896); Aerotropolis North Atlanta sale (2022).', {'aliases': 'Bixby Land Co.; Bixby Land Co'}),
 ('IRA Capital', 'HQ', 'Irvine', 'Fund Manager / PE', 'Medical office; Industrial; Retail', [258, 584, B + 'ira-capital-oaktree-acquire-600000-sf-medical-office-portfolio-across-four-states/'], 'Irvine-based; 600k SF MOB portfolio with Oaktree (2024).', {}),
 ('KBS', 'HQ', 'Newport Beach', 'Non-traded REIT / DST; Fund Manager / PE', 'Office; Multifamily', [602, 711, B + 'kbs-receives-480m-refinancing-for-national-office-portfolio/'], 'Newport Beach-based sponsor of KBS REIT III (EDGAR: 800 Newport Center Dr); $480M office portfolio refi (2025); Park Central Raleigh sale.', {'aliases': 'KBS Realty Advisors; KBS Real Estate Investment Trust III'}),
 ('SB Real Estate Partners', 'HQ', 'Irvine', 'Owner-Operator', 'Multifamily', [33, 601], 'Irvine-based MF investor; $42M Fannie refi Portola Bridge Creek, Vancouver WA (2026).', {}),
 ('Sage Investco', 'HQ', 'Newport Beach', 'Developer', 'Retail; Net lease', [268, 501], 'Newport Beach-based retail developer; Vineyard Shopping Center pad sales, Murrieta (2024).', {}),
 ('Shopoff Realty Investments', 'HQ', 'Irvine', 'Developer; Fund Manager / PE', 'Land / Master-planned; For-sale residential; Retail', [120, 646, 371, 63, 137, 181, 422, R + 'shopoff-lands-buena-park-approval-for-281-homes-sells-newport-beach-site-to-shea-homes-for-23-condos/'], 'Irvine-based; Westminster Mall redevelopment groundbreaking (2026); Buena Park 281 homes approval; Fountain Valley 18-acre residential.', {'aliases': 'Shopoff Realty; Shopoff'}),
 ('Avanath Capital Management', 'HQ', 'Irvine', 'Fund Manager / PE; Owner-Operator', 'Affordable housing; Multifamily; Senior housing', [691, 527, 663, 538, B + 'avanath-capital-purchases-the-grove-senior-apartments-in-garden-grove-california-for-19-8m/'], 'Irvine-based affordable/workforce housing manager (SEC adviser, ~$3.7B RAUM); Anaheim Hills seniors $87.5M, Costa Mesa St. John\'s Manor, Garden Grove.', {'aliases': 'Avanath Capital; Avanath'}),
 ('Boardwalk Investments Group', 'HQ', 'Costa Mesa', 'Owner-Operator', 'Mixed-use; Retail; Office', [463], 'Costa Mesa-based; $245M refi of CA mixed-use portfolio (2022).', {}),
 ('College West Partners', 'HQ', 'Tustin', 'Owner-Operator', 'Retail; Net lease', [343], 'Tustin-based; sold Raising Cane\'s building Santa Maria (2023).', {}),
 ('Covenant Real Estate Group', 'HQ', 'Irvine', 'Developer', 'Retail; Net lease', [443], 'Irvine-based retail pad developer; Freedom Point Plaza Roseville (2023).', {}),
 ('Greens Development', 'HQ', 'Irvine', 'Developer; Owner-Operator', 'Retail; Office', [249, 382, R + 'greens-distribution-affiliate-acquires-irvine-office-building-for-11mm/'], 'Irvine-based retail developer; Veteran\'s Plaza Riverside pad sale (2024). Affiliate Greens Distribution bought 9012 Research Dr Irvine $11M (2025).', {'aliases': 'Greens Development Inc.; Greens Distribution'}),
 ('InTrust Property Partners', 'HQ', 'Newport Beach', 'Owner-Operator', 'Multifamily', [505], 'Newport Beach-based; Residences of Central Phoenix 265u $63.1M (2022).', {}),
 ('Jupiter Holdings', 'HQ', 'Newport Beach', 'Developer', 'Industrial', [652], 'Newport Beach-based; Scott Road Commerce Center Menifee 702k SF (2021).', {}),
 ('KZ Companies', 'HQ', 'Irvine', 'Developer', 'Retail', [B + 'kz-companies-breaks-ground-on-45737-sf-hoomaka-marketplace-in-kapolei-hawaii/'], 'Irvine-based retail developer; Ho\'omaka Marketplace Kapolei HI (2022).', {'aliases': 'KZ Cos.'}),
 ('Mark IV Capital', 'HQ', 'Newport Beach', 'Developer; Owner-Operator', 'Industrial; Land / Master-planned', [660], 'Newport Beach-based; Victory Logistics District, 4,300-acre industrial district Fernley NV (2021).', {}),
 ('MetroGroup Realty Finance', 'HQ', 'Newport Beach', 'Lender / Debt Fund', 'RE debt', [140], 'Newport Beach-based private lender; $13.9M hotel conversion loan San Mateo (2025).', {}),
 ('Olen Properties', 'HQ', 'Newport Beach', 'Owner-Operator', 'Multifamily; Office', [631], 'Newport Beach-based; Creekside at Providence Nashville $64M (2021).', {'aliases': 'Olen Properties Corp.'}),
 ('Pacific Castle Management', 'HQ', 'Irvine', 'Owner-Operator', 'Retail', [690, 699], 'Irvine-based retail owner; Zinfandel Village pad sale (2021).', {'aliases': 'Pacific Castle'}),
 ('Pendulum Property Partners', 'HQ', 'Irvine', 'Owner-Operator', 'Office; Retail', [590, B + 'pendulum-partners-long-wharf-capital-purchase-111384-sf-office-property-in-culver-city/', R + 'arkadian-marina-ventures-buys-99000-sqft-peters-landing-in-huntington-beach-from-pendulum-for-47mm/'], 'Irvine-based; sold Axis Anaheim office campus $62.5M (2025) and Peter\'s Landing Huntington Beach $47M (2026).', {'aliases': 'Pendulum Partners'}),
 ('Prime Capital Investments', 'HQ', 'Newport Beach', 'Owner-Operator', 'Multifamily', [473], 'Newport Beach-based; Artisan Prime JV bought Montana on Butler Phoenix $24M (2022).', {}),
 ('Provender Partners', 'HQ', 'Newport Beach', 'Fund Manager / PE', 'Industrial', [482], 'Newport Beach-based; 483k SF food-production/cold-storage portfolio $29.9M (2022).', {}),
 ('Real Estate Development Associates', 'HQ', 'Newport Beach', 'Developer', 'Industrial', [518, B + 'jll-arranges-210m-construction-loan-for-ontario-ranch-business-park-in-ontario-california/'], 'Newport Beach-based industrial developer (REDA); South Ontario Logistics Center with Clarion (2025).', {'aliases': 'REDA'}),
 ('Revitate', 'HQ', 'Newport Beach', 'Fund Manager / PE', 'Multifamily', [16], 'Newport Beach-based; LP in Arcadia Huntsville 250u (2026). SEC-registered adviser.', {}),
 ('Sabal Investment Holdings', 'HQ', 'Irvine', 'Fund Manager / PE; Lender / Debt Fund', 'Office; RE debt', [83], 'Irvine-based (SEC adviser ~$5.8B RAUM); sold Coconut Grove office $61M with Torose (2026).', {'aliases': 'Sabal'}),
 ('Scriba Waldron Capital', 'HQ', 'Newport Beach', 'Owner-Operator', 'Office', [532], 'Newport Beach-based; Fiesta Square office Mesa AZ $7.2M (2022).', {}),
 ('Waterford Property Company', 'HQ', 'Newport Beach', 'Developer; Owner-Operator', 'Affordable housing; Multifamily', [27, 661, 693, 593, 689], 'Newport Beach-based; Anaheim workforce-housing conversions (Jefferson Platinum Triangle $160M, Parallel $156M); Milpitas affordable (2026).', {'aliases': 'Waterford Property Co.; Waterford Property; Waterford'}),
 ('West Hive Capital', 'HQ', 'Irvine', 'Owner-Operator', 'Retail', [286], 'Irvine-based; Western Plaza Rancho Palos Verdes acquisition with $12.3M Calmwater loan (2024).', {}),
 ('Westar Associates', 'HQ', 'Newport Beach', 'Developer; Owner-Operator', 'Retail', [185, 132, 427], 'Newport Beach-based; sold five SoCal centers to Regency for $357M (2025); Esencia Commons Rancho Mission Viejo.', {'aliases': 'Westar'}),
 ('Western National Group', 'HQ', 'Irvine', 'Developer; Owner-Operator; Property Manager', 'Multifamily', [180, 236], 'Irvine-based MF developer/owner; property-management arm Western National Property Management (WNPM) opened 406u Link OC Anaheim (2024).', {'aliases': 'Western National Property Management; WNPM'}),
 ('Capstone Commercial Properties', 'HQ', 'Newport Beach', 'Developer', 'Multifamily', [627], 'Newport Beach-based; sold Vintage at SLO 105u $51M with Robbins Reed (2021).', {}),
 ('Sares Regis Group', 'HQ', 'Irvine', 'Developer; Owner-Operator', 'Multifamily; Industrial; Office', [680, 582, 42], 'Irvine-based (REB 2025); Conejo Spectrum Gateway industrial; SRG Residential merged into Milhaus (2026). HQ address to confirm on site (posts also say Newport Beach).', {'aliases': 'Sares Regis; SRG'}),
 ('Stratus Development Partners', 'HQ', 'Newport Beach', 'Developer', 'Hospitality', [122], 'Newport Beach-based hotel developer; Marriott Tribute hotel Santa Barbara C-PACE financing (2025).', {}),
 ('Tailwind Investment Group', 'HQ', 'Newport Beach', 'Owner-Operator', 'Multifamily', [20], 'Newport Beach-based; Tremont Street Apartments, Catalina Island $8.6M (2026).', {}),
 ('SunCoast Properties', 'HQ', 'Irvine', 'Owner-Operator', 'Hospitality', [348], 'Irvine-based; $29M refi of SunCoast Park Hotel Anaheim (2023).', {}),
 ('Avenida Partners', 'HQ', 'Newport Beach', 'Developer; Owner-Operator', 'Senior housing', [704, B + 'mcshane-to-build-138-unit-seniors-housing-property-near-nashville-for-avenida-partners/'], 'Newport Beach-based active-adult/seniors developer.', {'aliases': 'Avenida'}),
 ('Sabra Health Care REIT', 'HQ', 'Tustin', 'Public REIT', 'Senior housing', [128], 'NASDAQ: SBRA; Tustin-based healthcare REIT (EDGAR: 1781 Flight Way); $450M acquisitions 2025, $1B target.', {'aliases': 'Sabra'}),
 ('Pacific Life', 'HQ', 'Newport Beach', 'Institutional Investor; Lender / Debt Fund', 'RE debt; Office', [423], 'Newport Beach HQ (renovated 2023); life insurer with commercial mortgage / real estate investing arm.', {'aliases': 'Pacific Life Insurance Company'}),
 ('Greenlaw Partners', 'HQ', 'Newport Beach', 'Owner-Operator; Developer', 'Office; Industrial', [R + 'greenlaw-partners-buys-346000-sqft-100-bayview-in-newport-beach-from-granite-properties-for-98mm/'], 'Newport Beach-based; bought 100 Bayview (346k SF) Newport Beach $98M (2026).', {}),
 ('Burnham-Ward Properties', 'HQ', 'Newport Beach', 'Developer; Owner-Operator', 'Retail; Mixed-use', [0, 28, 323, R + 'laguna-niguel-city-center-moves-forward-with-260mm-redesign-as-office-component-slashed/'], 'Newport Beach-based; Tustin mixed-use with Intracorp (2026); Dana Point Harbor revitalization; Laguna Niguel City Center $260M.', {'aliases': 'Burnham Ward Properties'}),
 ('Preservation Equity Fund Advisors', 'HQ', 'Irvine', 'Fund Manager / PE', 'Affordable housing; Senior housing', [R + 'pef-advisors-acquires-59-unit-harmony-park-senior-apartments-in-buena-park-for-11-5mm-its-eighth-buy-for-third-preservation-fund/', R + 'irvines-pef-advisors-taps-irei-managing-director-david-mac-mcwhorter-for-advisory-board/'], 'Irvine-based affordable preservation funds (PEF Advisors); Harmony Park Buena Park 59u, 8th buy for Fund III (2026).', {'aliases': 'PEF Advisors'}),
 ('Avenue Equities', 'HQ', 'Newport Beach', 'Owner-Operator', 'Industrial', [R + 'avenue-equities-acquires-119000-sqft-irvine-industrial-campus-from-blackstone-for-42-35mm/'], 'Newport Beach-based; Irvine industrial campus from Blackstone $42.35M (2025); Armstrong Ave Irvine 124k SF (2026).', {}),
 ('City Ventures', 'HQ', 'Irvine', 'Homebuilder; Developer', 'For-sale residential', [R + 'city-ventures-sells-entitled-62-townhome-yorba-linda-site-to-beazer-homes-for-21-8mm-capping-35-3mm-run-of-land-deals/'], 'Irvine-based infill homebuilder; sold entitled sites in Yorba Linda, Santa Ana, Santee (2026).', {}),
 ('Melia Homes', 'HQ', 'Irvine', 'Homebuilder', 'For-sale residential', [R + 'melia-homes-wins-approval-to-replace-vacant-orange-best-buy-with-71-small-lot-homes/'], 'Irvine-based homebuilder; 71 small-lot homes on former Best Buy, Orange (2026).', {}),
 ('S3 Hotel Group', 'HQ', 'Irvine', 'Owner-Operator', 'Hospitality', [106, R + 's3-hotel-group-buys-149-room-hyatt-house-near-john-wayne-airport-for-38mm-in-irvine/'], 'Irvine-based hotel owner; Hyatt House near JWA $38M (2026); Lake Forest dual-brand $38.6M refi (2025).', {}),
 ('Eagle Real Estate Consulting Company', 'Portfolio only', '', 'Owner-Operator', 'Multifamily', [46, R + 'bridge-sells-402-unit-crystal-view-in-garden-grove-for-132-5mm/'], 'Crystal View 402u Garden Grove $132.5M with Vistria (2026). HQ conflict: one Registry post says buyer tied to Newport Beach-based Eagle Real Estate Consulting; another calls Eagle Real Estate Partners a Los Angeles firm. HQ left blank until a firm page confirms.', {'aliases': 'Eagle Real Estate; Eagle Real Estate Partners', 'loc': 'Garden Grove'}),
 ('Kelemen Company', 'HQ', 'Irvine', 'Owner-Operator; Developer', 'Office; Multifamily', [R + 'kingsbarn-kelemen-secure-approval-for-480-unit-terravita-conversion-of-18-5-acre-laguna-hills-office-campus/'], 'Irvine-based; Terravita 480u office-to-resi conversion Laguna Hills with Kingsbarn (2026).', {'aliases': 'The Kelemen Company'}),
 ('3 Industrial', 'HQ', 'Irvine', 'Owner-Operator', 'Industrial', [R + '3-industrial-acquires-304000-sqft-la-mirada-industrial-property-for-55mm/'], 'Irvine-based; 304k SF La Mirada industrial $55M (2026).', {}),
 ('Khanna Enterprises', 'HQ', 'Irvine', 'Owner-Operator', 'Hospitality', [R + 'khanna-enterprises-acquires-469-room-westin-long-beach-for-42mm-at-steep-discount/'], 'Irvine-based hotel owner-operator; Westin Long Beach 469 rooms $42M (2026).', {}),
 ('Cress Capital', 'HQ', 'Newport Beach', 'Fund Manager / PE', 'Office', [R + 'cress-capital-and-tryperion-buy-341000-sqft-cerritos-corporate-center-through-court-appointed-receiver/'], 'Newport Beach-based; 1301 Dove St Newport Beach $41M (2025); Cerritos Corporate Center with Tryperion (2026).', {'aliases': 'Cress Capital Partners'}),
 ('Westport Properties', 'HQ', 'Newport Beach', 'Developer; Owner-Operator', 'Self-storage', [R + 'westport-properties-delivers-183000-sqft-1402-unit-self-storage-project-in-covina-on-8mm-former-church-site/'], 'Newport Beach-based self-storage developer; 1,402-unit Covina facility (2026).', {}),
 ('JH Real Estate Partners', 'HQ', 'Newport Beach', 'Owner-Operator', 'Retail; Mixed-use', [R + 'jh-real-estate-partners-lands-figat7th-in-high-60mm-deal-as-brookfield-exits-downtown-la-retail/'], 'Newport Beach-based; FIGat7th DTLA retail $68.5M (2026).', {}),
 ('C3 Development', 'HQ', 'Newport Beach', 'Developer', 'Multifamily', [R + 'c3-development-secures-13-5mm-loan-modification-for-26-unit-apartment-property-in-la-jolla/'], 'Newport Beach-based; La Jolla 26u apartments loan mod (2025).', {}),
 ('Surlamer Investments', 'HQ', 'Newport Beach', 'Owner-Operator', 'Office', [R + 'newport-beach-investor-surlamer-investments-snags-oranges-city-plaza-at-discounted-18-5mm-in-soft-office-market/'], 'Newport Beach-based; City Plaza tower Orange $18.5M (2025).', {}),
 ('Emerald Real Estate Partners', 'HQ', 'Newport Beach', 'Owner-Operator', 'Office', [R + 'emerald-real-estate-buys-60000-sqft-office-building-in-costa-mesa-for-19-75mm/'], 'Newport Beach-based; Baker Collective office Costa Mesa $19.75M (2024).', {}),
 ('R.D. Olson Development', 'HQ', 'Newport Beach', 'Developer', 'Hospitality; Senior housing; Multifamily', [R + 'dana-point-harbors-550mm-transformation-starts-with-two-boutique-hotels/'], 'Newport Beach-based developer; Dana Point Harbor hotels (2024). Affiliate R.D. Olson Construction (Irvine) is a general contractor and not counted.', {}),
 ('TRC Retail', 'HQ', 'Newport Beach', 'Owner-Operator', 'Retail', [R + 'trc-retail-pays-66mm-for-115000-sqft-shopping-center-in-la-canada-flintridge/'], 'Newport Beach-based; La Canada Town Center $66M (2024).', {}),
 ('Khoshbin Company', 'HQ', 'Costa Mesa', 'Owner-Operator', 'Office', [R + 'khoshbin-co-acquires-orangewood-corporate-plaza-in-orange-for-18-9mm/'], 'Costa Mesa-based; Orangewood Corporate Plaza, Orange $18.9M (2025).', {'aliases': 'Khoshbin Co.'}),
 ('Christensen Development', 'HQ', 'Costa Mesa', 'Developer; Owner-Operator', 'Retail', [R + 'monrovias-250787-sqft-huntington-oaks-center-purchased-by-paragon-commercial-group-for-79-4mm/'], 'Costa Mesa-based; sold Huntington Oaks Center Monrovia $79.4M (2024).', {}),
 ('Knowleton Communities', 'HQ', 'Costa Mesa', 'Developer', 'Mixed-use; Multifamily', [R + 'knowleton-communities-proposes-125-unit-project-in-san-pedros-grand-avenue-corridor/'], 'Costa Mesa-based; 125u San Pedro mixed-use application (2025).', {}),
 ('Sukut Real Properties', 'HQ', 'Santa Ana', 'Owner-Operator', 'Industrial; Net lease', [119, R + 'sukut-real-properties-pays-26-5mm-for-72000-sqft-552-business-park-in-san-diego-leased-to-defense-tech-firms/'], 'Santa Ana-based; 552 Business Park San Diego $26.5M (2026).', {}),
 ('Mamo Company', 'HQ', 'Santa Ana', 'Owner-Operator; Developer', 'Retail; Mixed-use', [R + 'retail-refinancing-heats-up-as-mamo-lands-56mm-for-long-beach-property/'], 'Santa Ana-based; Long Beach Marketplace $56.25M refi, adding residential (2025).', {}),
 ('ZBT Group', 'HQ', 'Santa Ana', 'Developer', 'Senior housing', [R + 'lake-elsinore-planning-commission-approves-282000-sqft-east-lake-villas-senior-care-campus-on-lakeshore-drive/'], 'Santa Ana-based; East Lake Villas senior care campus Lake Elsinore approved (2026).', {}),
 ('ACP Management', 'HQ', 'Santa Ana', 'Owner-Operator', 'Retail', [356], 'Santa Ana-based; South Mountain Crossing Laveen AZ (2023).', {}),
 ('Websco Properties', 'HQ', 'Tustin', 'Owner-Operator', 'Self-storage', [R + 'websco-properties-secures-14mm-permanent-loan-to-refinance-827-unit-orange-county-self-storage-facility/'], 'Tustin-based; AAA Quality Self Storage Tustin $14M refi (2024).', {'aliases': 'Websco'}),
 ('1031 Crowdfunding', 'HQ', 'Irvine', 'Non-traded REIT / DST; Syndicator', 'Net lease; Multifamily; Diversified', [B + 'stage-set-for-late-year-uplift-in-1031-deals/'], 'Irvine-based 1031/DST marketplace and sponsor (REB 2025).', {}),
]

# ---------------- Region pass 2-4: North OC, West OC, South OC HQ ----------------
ROWS['North OC HQ'] = [
 ('Kraemer Land Company', 'HQ', 'Anaheim', 'Owner-Operator', 'Retail', [163], 'Anaheim-based; sold North Euclid Shopping Center Fullerton $12.6M after 21 years (2025).', {'aliases': 'Kraemer Land Co.'}),
 ('Milan Capital Management', 'HQ', 'Orange', 'Owner-Operator; Fund Manager / PE', 'Retail; Multifamily', [511], 'Orange-based; El Dorado Shopping Center Long Beach $21.2M (2023).', {}),
 ('Integrated Senior Foundation', 'HQ', 'Brea', 'Public / Nonprofit; Owner-Operator', 'Senior housing', [127], 'Brea-based nonprofit seniors housing owner; $79.3M tax-exempt acquisition financing, three OR/MT communities (2025).', {}),
 ('MCA Realty', 'HQ', '', 'Owner-Operator', 'Industrial', [441, 453, 477, 567, 568], 'Orange County-based industrial owner (Struck Business Park, Orange; Lakewood WA; Las Vegas; Fife WA). City not stated: confirm on site.', {}),
 ('NNC Apartment Ventures', 'HQ', 'Cypress', 'Owner-Operator', 'Multifamily', [R + 'nnc-apartment-ventures-acquires-51-unit-multifamily-complex-in-santa-ana-for-15mm/', B + 'cushman-wakefield-brokers-64-5m-sale-of-aspen-place-multifamily-community-in-flagstaff-arizona/'], 'Cypress-based; Imperial Apartments Santa Ana 51u $15M (2025); Village at Aspen Place Flagstaff $64.5M (2021).', {}),
 ('Clausen Enterprises', 'HQ', 'Anaheim', 'Owner-Operator', 'Multifamily', [R + 'nnc-apartment-ventures-acquires-51-unit-multifamily-complex-in-santa-ana-for-15mm/'], 'Anaheim-based; sold Imperial Apartments Santa Ana $15M (2025).', {}),
 ('Eagle Hua', 'HQ', 'Brea', 'Owner-Operator', 'Office', [R + 'bolour-sells-71000-sqft-cerro-creative-office-building-in-mission-viejo-for-24mm/'], 'Brea-based; bought Cerro creative office Mission Viejo ~$24M from Bolour (2025).', {'aliases': 'Eagle Hua, Inc.'}),
]
ROWS['West OC HQ'] = []  # HPT Realty (Westminster) is a brokerage: excluded. West OC firms come from Form D / local passes.
ROWS['South OC HQ'] = [
 ('CareTrust REIT', 'HQ', 'Dana Point', 'Public REIT', 'Senior housing', [298, 682, 406, B + 'healthcare-reits-accelerate-buying-spree/'], 'NYSE: CTRE; skilled nursing / seniors housing REIT (EDGAR: 24901 Dana Point Harbor Dr; formerly San Clemente).', {'aliases': 'CareTrust'}),
 ('Kairos Investment Management Company', 'HQ', 'Rancho Santa Margarita', 'Fund Manager / PE', 'Office; Multifamily; Diversified', [562, 495], 'RSM-based (SEC adviser); The George Denver with Harbor Associates (2022).', {'aliases': 'Kairos Investment Management Co.; Kairos Investment; Kairos'}),
 ('Pacifica Hotels', 'HQ', 'Aliso Viejo', 'Owner-Operator', 'Hospitality', [490, 600], 'Aliso Viejo-based hotel owner-operator; Kimpton Vintage Portland $32.9M (2022).', {}),
 ('Versity Investments', 'HQ', 'Aliso Viejo', 'Owner-Operator', 'Multifamily', [635, 650], 'Aliso Viejo-based; Astoria at Celebration FL $74.5M (2021).', {'aliases': 'Versity Investments LLC'}),
 ('Nelson Partners', 'HQ', 'San Clemente', 'Owner-Operator; Developer', 'Student housing', [578], 'San Clemente-based student housing owner; sold The Mark Tempe $36.1M (2022).', {}),
 ('Cape Point Development', 'HQ', 'San Clemente', 'Developer', 'Multifamily; Retail', [534, R + 'san-clemente-based-cape-point-development-pays-12mm-for-289-unit-approved-pomona-development-site/'], 'San Clemente-based; 289u Pomona site $12M (2025); La Paz Village Laguna Hills $23.5M (2022).', {}),
 ('Sunstone Hotel Investors', 'HQ', 'Aliso Viejo', 'Public REIT', 'Hospitality', [290], 'NYSE: SHO; lodging REIT (EDGAR: 15 Enterprise, Aliso Viejo); Hyatt Regency San Antonio Riverwalk $230M (2024).', {'aliases': 'Sunstone'}),
]
ROWS['OC HQ, city not stated'] = [
 ('Red Mountain Group', 'HQ', 'Santa Ana', 'Owner-Operator; Developer', 'Retail', [313, 451, R + 'red-mountain-group-lists-eos-anchored-46000-sqft-santa-margarita-marketplace-building-for-23-96mm-14-months-after-9-4mm-buy/'], 'Santa Ana-based retail investor (Registry 2026; REB "Orange County-based"); 20 former Big Lots $47.5M (2023).', {}),
 ('Dornin Investment Group', 'HQ', '', 'Owner-Operator', 'Office', [563], 'Orange County-based; sold Highland Place I Centennial CO (2022). City to confirm.', {}),
 ('Circle Vision', 'HQ', '', 'Owner-Operator', 'Medical office; Office', [B + 'progressive-real-estate-partners-brokers-10-5m-sale-of-indian-wells-medical-professional-center-in-california/'], 'Orange County-based; Indian Wells Medical & Professional Center $10.5M (2025). City to confirm.', {}),
 ('Sakioka Farms', 'HQ', '', 'Family Office; Owner-Operator', 'Retail; Land / Master-planned', [B + 'sterling-realty-divests-of-103141-sf-lynnwood-crossroads-retail-center-in-lynnwood-washington/'], 'Orange County-based landowner family; Lynnwood Crossroads WA $45M 1031 (2022). City to confirm.', {}),
 ('Kanasardas Investment', 'HQ', '', 'Owner-Operator', 'Industrial', [694], 'Orange County-based; Class A industrial Chandler AZ $10M (2021). City to confirm.', {}),
 ('Laguna Point Properties', 'HQ', '', 'Owner-Operator', 'Multifamily', [B + 'laguna-point-properties-buys-topaz-viridian-apartment-communities-in-las-vegas-for-129-7m/', B + 'northmarq-negotiates-sale-financing-of-735-unit-multifamily-portfolio-in-albuquerque/'], 'Orange County-based MF investor; Topaz/Viridian Las Vegas $129.7M (2022). City to confirm.', {}),
 ('Realm Group', 'HQ', '', 'Developer', 'Multifamily', [R + 'bascom-group-realm-group-default-on-33mm-loan-tied-to-37-story-apartment-project-in-los-angeles/'], 'Orange County-based; 37-story DTLA apartment project with Bascom (loan default 2024). City to confirm.', {}),
]

# ---------------- OC deals by out-of-area / unconfirmed-HQ owners (Portfolio only) ----------------
ROWS['OC deals'] = [
 ('Irvine Company', 'Portfolio only', '', 'Developer; Owner-Operator', 'Office; Multifamily; Retail; Land / Master-planned', [35, 459, 630, 665], 'Spectrum Terrace 1.1 MSF Irvine (2023); 338u affordable Tustin with USA Properties Fund (2026). HQ to confirm on site (Phase 4).', {'aliases': 'Irvine Co.; Irvine Co; Irvine Co. Office Properties; The Irvine Company', 'loc': 'Irvine'}),
 ('Intracorp Homes', 'Portfolio only', '', 'Developer', 'Multifamily; For-sale residential', [0, 583, 596], 'Tustin mixed-use with Burnham-Ward (2026); AmpliFi Fullerton $168M sale; Irvine 178u.', {'aliases': 'Intracorp', 'loc': 'Tustin'}),
 ('Terreno Realty', 'Portfolio only', 'San Francisco', 'Public REIT', 'Industrial', [144, 374], 'Santa Ana industrial $49.5M (2025); office-to-industrial conversion Santa Ana (2023).', {'loc': 'Santa Ana'}),
 ('World Premier Investments', 'Portfolio only', '', 'Owner-Operator', 'Retail', [301, 516], 'Fullerton Town Center 219,902 SF (2022); Newport & Walnut Center Tustin (2024).', {'loc': 'Fullerton'}),
 ('Affinius Capital', 'Portfolio only', 'San Antonio', 'Fund Manager / PE', 'Multifamily', [68], 'The Carina Santa Ana $144M construction loan (2026).', {'hq_state': 'TX', 'loc': 'Santa Ana'}),
 ('Alere Property Group', 'Portfolio only', '', 'Owner-Operator', 'Industrial', [628, 645], 'Irvine 35,475 SF industrial (2021).', {'loc': 'Irvine'}),
 ('Tishman Speyer', 'Portfolio only', 'New York', 'Developer; Fund Manager / PE', 'Industrial; Office', [216], 'Bake Freeway Business Park Irvine, 380k SF phase 1 (2024).', {'hq_state': 'NY', 'loc': 'Irvine'}),
 ('MetLife Investment Management', 'Portfolio only', 'New York', 'Institutional Investor', 'Office', [515], 'Intersect creative office campus Irvine $235.2M with PGGM (2022).', {'hq_state': 'NY', 'aliases': 'MetLife', 'loc': 'Irvine'}),
 ('Skyline Group', 'Portfolio only', '', 'Owner-Operator', 'Office; Industrial', [610], 'Glen Bell Way office/R&D campus Irvine 273k SF (2021).', {'loc': 'Irvine'}),
 ('Toll Brothers', 'Portfolio only', 'Fort Washington', 'Homebuilder; Developer', 'Multifamily; For-sale residential', [589], 'Rafferty Apartments Santa Ana 218u with EJF Capital (2021).', {'hq_state': 'PA', 'loc': 'Santa Ana'}),
 ('USA Properties Fund', 'Portfolio only', 'Roseville', 'Developer', 'Affordable housing', [35], '338u affordable Tustin with Irvine Co. (2026).', {'loc': 'Tustin'}),
 ('Chartwell Real Estate', 'Portfolio only', '', 'Owner-Operator', 'Retail; Mixed-use', [603], 'Balboa Fun Zone Newport Beach (2021).', {'loc': 'Newport Beach'}),
 ('Tabani Group', 'Portfolio only', '', 'Owner-Operator', 'Retail', [345], 'Bristol Marketplace Santa Ana 107,687 SF (2023).', {'loc': 'Santa Ana'}),
 ('Guthrie Development', 'Portfolio only', '', 'Developer; Owner-Operator', 'Industrial', [458], 'Pacific Tustin Commercenter $19.7M (2023).', {'loc': 'Tustin'}),
 ('Royal Tulip Investments', 'Portfolio only', '', 'Owner-Operator', 'Office', [174], 'Newport Victoria Plaza office Costa Mesa (2025).', {'loc': 'Costa Mesa'}),
 ('Sagard Real Estate', 'Portfolio only', 'New York', 'Fund Manager / PE', 'Office', [229], 'Sold Tustin Financial Plaza $27.5M (2024).', {'hq_state': 'NY', 'loc': 'Tustin'}),
 ('MG Properties', 'Portfolio only', 'San Diego', 'Owner-Operator', 'Multifamily', [142], 'Citron Apartments Anaheim $144M (2025).', {'loc': 'Anaheim'}),
 ('Vistria Group', 'Portfolio only', 'Chicago', 'Fund Manager / PE', 'Multifamily', [46], 'Crystal View 402u Garden Grove with Eagle Real Estate (2026).', {'hq_state': 'IL', 'loc': 'Garden Grove'}),
 ('Western Realco', 'Portfolio only', '', 'Developer', 'Industrial', [69], 'Fully entitled industrial site Anaheim $40.7M (2026).', {'loc': 'Anaheim'}),
 ('Whittier Comstock', 'Portfolio only', '', 'Owner-Operator', 'Office', [21], 'Fairway Center II Brea 135k SF (2026).', {'loc': 'Brea'}),
 ('ParkTerra', 'Portfolio only', '', 'Owner-Operator', 'Office', [134], 'Axis office campus Anaheim 306,664 SF with JEN Partners (2025).', {'loc': 'Anaheim'}),
 ('JEN Partners', 'Portfolio only', 'New York', 'Fund Manager / PE', 'Office', [134], 'Axis office campus Anaheim with ParkTerra (2025).', {'hq_state': 'NY', 'loc': 'Anaheim'}),
 ('Watermarke Properties', 'Portfolio only', '', 'Developer; Owner-Operator', 'Multifamily', [419], 'City Centre office-to-apartment conversion, Orange (2023).', {'loc': 'Orange'}),
 ('TriGate Capital', 'Portfolio only', 'Dallas', 'Fund Manager / PE', 'Office', [551], 'Square on Main office campus Orange 420k SF with LPC West (2022).', {'hq_state': 'TX', 'loc': 'Orange'}),
 ('Brixmor Property Group', 'Portfolio only', 'New York', 'Public REIT', 'Retail', [573], 'Brea Gateway Center $85.7M (2022).', {'hq_state': 'NY', 'loc': 'Brea'}),
 ('Regency Centers', 'Portfolio only', 'Jacksonville', 'Public REIT', 'Retail', [132], 'Five SoCal centers from Westar $357M incl. OC (2025).', {'hq_state': 'FL', 'loc': 'Rancho Mission Viejo'}),
 ('Easterly Government Properties', 'Portfolio only', 'Washington', 'Public REIT', 'Office', [367], 'Anaheim office building $31.1M (2023).', {'hq_state': 'DC', 'loc': 'Anaheim'}),
 ('Tourmaline Capital', 'Portfolio only', '', 'Owner-Operator', 'Retail', [309], 'Anaheim Hills Shopping Village $16.7M (2024).', {'loc': 'Anaheim Hills'}),
 ('Vista Emerald', 'Portfolio only', 'Encinitas', 'Owner-Operator', 'Retail', [133], 'Anaheim multi-tenant center $11.3M (2025).', {'loc': 'Anaheim'}),
 ('Core Spaces', 'Portfolio only', 'Chicago', 'Developer', 'Student housing', [494], '1,047-bed student housing Fullerton (2022).', {'hq_state': 'IL', 'loc': 'Fullerton'}),
 ('C&C Development', 'Portfolio only', '', 'Developer', 'Affordable housing', [195], '54u affordable Buena Park (2025).', {'loc': 'Buena Park'}),
 ('Archer Property Partners', 'Portfolio only', '', 'Owner-Operator', 'Medical office', [71], 'OC medical office portfolio $17.8M: Mission Viejo, Costa Mesa, RSM (2026).', {'loc': 'Mission Viejo'}),
 ('Opal Holdings', 'Portfolio only', 'New York', 'Fund Manager / PE', 'Office', [624], 'Bought City Tower, Orange 435k SF $150.5M from Pacific Oak SOR (2021).', {'hq_state': 'NY', 'loc': 'Orange'}),
 ('Priya Living', 'Portfolio only', '', 'Owner-Operator', 'Senior housing; Multifamily', [319], 'Sold Cypress Village Apartments Buena Park $34.4M (2024).', {'loc': 'Buena Park'}),
 ('DJM Capital Partners', 'Portfolio only', '', 'Owner-Operator; Developer', 'Retail; Mixed-use', [86, 89, 546, 204, 667], 'Gateway Center Mission Viejo ($39.5M buy 2022, $51M sale 2026); Bella Terra Huntington Beach mixed-use stake sale (2025).', {'aliases': 'DJM Capital; DJM', 'loc': 'Huntington Beach'}),
 ('Harbert South Bay Partners', 'Portfolio only', '', 'Developer', 'Senior housing', [401, 439], 'The Seville San Clemente 87u (2023); The James Irvine 350u (2023).', {'loc': 'San Clemente'}),
 ('Community HousingWorks', 'Portfolio only', 'San Diego', 'Public / Nonprofit; Developer', 'Affordable housing; Senior housing', [352, 149], 'Portola Senior Apartments Lake Forest 58u (2023).', {'loc': 'Lake Forest'}),
 ('ValueRock Realty Partners', 'Portfolio only', '', 'Developer; Owner-Operator', 'Mixed-use; Retail', [210], 'The Commons Aliso Viejo 21-acre mixed-use (2024).', {'aliases': 'ValueRock Realty', 'loc': 'Aliso Viejo'}),
 ('Mosaic Industrial', 'Portfolio only', '', 'Owner-Operator', 'Industrial', [50], 'Alcalde Business Center Laguna Hills (2026).', {'loc': 'Laguna Hills'}),
 ('Singerman Real Estate', 'Portfolio only', 'Chicago', 'Fund Manager / PE', 'Office; Industrial', [676, 65], 'Summit IV office campus Aliso Viejo with Harbor Associates (2021); Bendetti recap (2026).', {'hq_state': 'IL', 'aliases': 'Singerman', 'loc': 'Aliso Viejo'}),
 ('Wood Investment Companies', 'HQ', 'Newport Beach', 'Developer; Owner-Operator', 'Retail', [397, R + 'wood-investment-companies-opens-150000-sqft-target-on-former-regency-theatres-site-at-plaza-de-perris/'], 'Newport Beach-based retail developer; San Clemente retail (2023); Target at Plaza de Perris (2026).', {'aliases': 'Wood Investments'}),
 ('Rockwood Capital', 'Portfolio only', 'New York', 'Fund Manager / PE', 'Multifamily; Office', [525], 'Bought 580 Anton Costa Mesa 250u from Legacy Partners.', {'hq_state': 'NY', 'loc': 'Costa Mesa'}),
 ('Gerrity Group', 'Portfolio only', '', 'Owner-Operator', 'Retail', [575], 'Sold Gateway Center Mission Viejo $39.5M to DJM (2022).', {'loc': 'Mission Viejo'}),
 ('Arkadian Marina Ventures', 'HQ', 'Santa Ana', 'Owner-Operator', 'Retail; Mixed-use', [R + 'arkadian-marina-ventures-buys-99000-sqft-peters-landing-in-huntington-beach-from-pendulum-for-47mm/'], 'Santa Ana-based; Peter\'s Landing Huntington Harbour $47M, decade-long repositioning (2026).', {'aliases': 'Arkadian Marina Ventures LLC'}),
 ('Caribou Industries', 'Portfolio only', '', 'Developer', 'Mixed-use', [346], 'Downtown Santa Ana mixed-use DDA, $5.6M permits (2023).', {'loc': 'Santa Ana'}),
 ('DMI Real Estate Group', 'Portfolio only', '', 'Owner-Operator', 'Retail', [387], 'Sold La Palma Collection and The Row on Harbor (La Habra) $25.5M (2023).', {'loc': 'La Palma'}),
 ('Broadview Real Estate Partners', 'Portfolio only', '', 'Owner-Operator', 'Senior housing', [84], 'Sold Clearwater at North Tustin 100u (2026).', {'loc': 'Tustin'}),
 ('Five Point Holdings', 'HQ', 'Irvine', 'Developer; Public REIT', 'Land / Master-planned', [R + 'five-point-posts-q1-loss-launches-40mm-buyback-as-california-land-sales-slide-to-back-half/'], 'NYSE: FPH; Irvine-based master-plan developer (Great Park Neighborhoods); EDGAR: 2000 FivePoint, Irvine.', {'aliases': 'FivePoint; Five Point'}),
 ('American Healthcare REIT', 'HQ', 'Irvine', 'Public REIT', 'Senior housing; Medical office', [26], 'NYSE: AHR; Irvine-based healthcare REIT (EDGAR: 18191 Von Karman Ave); eight seniors communities $696M (2026).', {}),
]

# existing database firms: seed OC presence (HQ in OC) or add OC deal evidence
EXISTING = [
 ('Next Wave Investors', 'HQ', [], 'San Clemente-based syndicator (existing record).', ''),
 ('Clear Capital', 'HQ', [], 'Irvine-based (existing record).', ''),
 ('CenterCal Properties', 'HQ', [], 'Costa Mesa HQ (existing, Verified).', ''),
 ('BKM Capital Partners', 'HQ', [184, 246, 270], 'Newport Beach-based; $1.8B Link Logistics light-industrial portfolio with Kayne Anderson (2026).', ''),
 ('Redwood West', 'HQ', [], 'Newport Beach HQ (existing).', ''),
 ('Panattoni Development', 'HQ', [], 'Newport Beach HQ (existing).', ''),
 ('CapRock Partners', 'HQ', [269, 363, 569, 580, 597, 378], 'Newport Beach-based industrial developer; McKinney Air Business Park (2026); Central Point III Visalia (Amazon).', ''),
 ('Shea Properties', 'HQ', [], 'Aliso Viejo HQ (existing).', ''),
 ('The Bascom Group', 'HQ', [43, 56, 67, 92], 'Irvine-based; Castlewood Park Buena Park 183u $53M (2026).', ''),
 ('Hager Pacific Properties', 'HQ', [619], 'Newport Beach HQ (existing, Verified).', ''),
 ('Dunleer', 'Portfolio only', [266, 444, 519], 'Huntington Beach industrial park $5.8M (2024); Santa Ana outdoor storage sale (2023).', 'Huntington Beach'),
 ('Stos Partners', 'Portfolio only', [386, 621], 'Sold Tustin manufacturing building $26.5M (2023).', 'Tustin'),
 ('Alliance Residential', 'Portfolio only', [697], 'Broadstone Archive 403u Santa Ana (2021).', 'Santa Ana'),
 ('Asana Partners', 'Portfolio only', [152, 85], 'Seacliff Village Huntington Beach $151M (2026); Costa Mesa center $25.7M (2025).', 'Huntington Beach'),
 ('Barker Pacific Group', 'Portfolio only', [425, 176], 'Griffin Towers Santa Ana 560k SF with Kingsbarn (2023); Mission Ridge office (2025).', 'Santa Ana'),
 ('Kingsbarn', 'Portfolio only', [425, 176, 649], 'Griffin Towers Santa Ana; Lake Forest office campus $40M (2021); Terravita Laguna Hills conversion.', 'Santa Ana'),
 ('BH Properties', 'Portfolio only', [659], 'Freeway Corporate Park Santa Ana 128k SF (2021).', 'Santa Ana'),
 ('Meta Housing Corp.', 'Portfolio only', [135], 'Sold Coventry Court seniors Tustin $83M (2025).', 'Tustin'),
 ('TruAmerica Multifamily', 'Portfolio only', [373], 'Nineteen01 Santa Ana $102.9M (2023).', 'Santa Ana'),
 ('Storm Properties', 'Portfolio only', [158], 'IOS property Santa Ana $5.9M (2025).', 'Santa Ana'),
 ('Legacy Partners', 'Portfolio only', [525], 'Sold 580 Anton Costa Mesa 250u to Rockwood Capital.', 'Costa Mesa'),
 ('Hines', 'Portfolio only', [191, 700], 'Anaheim 139,535 SF industrial with Voit (2025); sold Santa Ana logistics facility $113.5M (2021).', 'Anaheim'),
 ('Prologis', 'Portfolio only', [566], 'Pacific Vista office campus Lake Forest 322k SF $96M (2022).', 'Lake Forest'),
 ('Gelt Venture Partners', 'Portfolio only', [375], 'Union Place Apartments Placentia $63.1M (2023).', 'Placentia'),
 ('NewMark Merrill Companies', 'Portfolio only', [300], 'CVS building Placentia (2024).', 'Placentia'),
 ('Lincoln Property Company', 'Portfolio only', [551], 'LPC West: Square on Main office campus Orange with TriGate (2022).', 'Orange'),
 ('Pacific Development Partners', 'Portfolio only', [492], 'Sold Garden Grove office building $14M (2022).', 'Garden Grove'),
 ('North Palisade Partners', 'Portfolio only', [62], 'Anaheim IOS facility $26M bridge (2026).', 'Anaheim'),
 ('Harbor Associates', 'Portfolio only', [676, 366, 495], 'Summit IV office campus Aliso Viejo 297k SF with Singerman (2021).', 'Aliso Viejo'),
 ('Raintree Partners', 'Portfolio only', [272], 'Dana Point retail (2024).', 'Dana Point'),
 ('Manhattan West', 'Portfolio only', [452], 'Talbert-Mount Washington industrial park Fountain Valley $16.5M (2023).', 'Fountain Valley'),
 ('Westwood Financial', 'Portfolio only', [18], 'Grocery-anchored center Huntington Beach 95k SF (2026).', 'Huntington Beach'),
 ('Ares Management', 'Portfolio only', [294], 'Westminster distribution facility 258k SF (2024).', 'Westminster'),
 ('Barings', 'Portfolio only', [85], 'Sold Seacliff Village Huntington Beach $151M (2026).', 'Huntington Beach'),
 ('Canyon Partners Real Estate', 'Portfolio only', [613], 'Village Center Fountain Valley $14.8M with Paragon (2021).', 'Fountain Valley'),
 ('Paragon Commercial Group', 'Portfolio only', [613], 'Village Center Fountain Valley with Canyon Partners (2021).', 'Fountain Valley'),
 ('Bolour Associates', 'Portfolio only', [199], 'Sold Cerro creative office Mission Viejo (2025).', 'Mission Viejo'),
]

def refs(lst):
    return [x if isinstance(x, str) else d[x]['url'] for x in lst]

def run():
    firms = hcg.load('firms'); n = 0
    for grp, rows in ROWS.items():
        for name, pres, city, bm, ac, idx, notes, ex in rows:
            ex = dict(ex); kh = ex.pop('kh', 0); reg = ex.pop('region', None); loc = ex.pop('loc', '')
            st = ex.pop('hq_state', 'CA' if city else '')
            urls = refs(idx)
            rec = dict(firm_name=name, metro='OC', presence=pres, hq_city=city, hq_state=st, business_model=bm, asset_classes=ac,
                       source_url=urls[0], other_sources='; '.join(urls[1:]), found_by=FB,
                       notes=f'OC REB/Registry ({grp}): ' + notes + (' HQ city from context, not stated: confirm on firm site.' if kh else ''), **ex)
            if reg: rec['region'] = reg
            if loc: rec['locations'] = loc
            r = hcg.upsert_firm(rec, firms, quiet=True); n += 1
            if r and kh and r.get('verification') != 'Verified': r['verification'] = 'Partial'
    for name, pres, idx, notes, loc in EXISTING:
        f = hcg.find_firm(firms, {'firm_name': name})
        if not f: print('MISSING existing', name); continue
        rec = dict(firm_name=name, metro='OC', presence=pres, found_by=FB, notes='OC: ' + notes)
        if idx: rec['other_sources'] = '; '.join(refs(idx))
        if loc: rec['locations'] = loc
        hcg.upsert_firm(rec, firms, quiet=True)
    hcg.save('firms', firms); print('upserted', n)

if __name__ == '__main__':
    run()
