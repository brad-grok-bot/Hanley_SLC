#!/usr/bin/env python3
"""LA County (LAC) build, step 1: curated firms from Western/national Real Estate Business (rebusinessonline.com) posts, 2022-2026.
Indexes refer to work/LAC/reb_metro.json (date-desc), as listed in work/LAC/reb_review.txt; candidates came from
scripts/pipeline/reb_extract.py and were reviewed region by region (work/LAC/reb_candidates_*.txt).
Rows: (name, presence, hq_city, business_model, asset_classes, [idx], notes, extra)  -- hq_state CA unless extra['hq_state'].
Region: derived from hq_city (metros/LAC.json regions); 'Los Angeles' defaults to Central LA unless extra['region'] says otherwise.
Excluded on review (kept as notes, not firms): brokers/debt advisors (Nova Capital, PSRS, Way Capital, Resolute Structured Capital,
Korus, Cannon Commercial, Stepp Commercial, Blatteis & Schnur), banks (CIT), architects (Newman Garrison, CO Architects, Nadel),
non-RE PE / corporate lenders (OpenGate, Directional Capital, WhiteHawk, Nexus), tenants, single-asset LLC sellers (LA Icon,
California Icon), NMTC-only (SDS Capital). Private debt funds ARE included (Lender / Debt Fund) per handoff sec. 4 ('lends on real estate')."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
d = json.load(open(os.path.join(ROOT, 'work', 'LAC', 'reb_metro.json')))
FB = 'REB-LAC'
ROWS = {}

# ---------------- Region pass 1: Central LA / "Los Angeles-based" HQ firms ----------------
ROWS['Central LA HQ'] = [
 ('Dunleer', 'HQ', 'Los Angeles', 'Owner-Operator', 'Industrial', [136, 360, 560], 'LA-based industrial investor; Van Nuys $10.5M (2026), Burbank warehouses (2025); repeat SFV/LA infill buyer.', {}),
 ('Parkview Financial', 'HQ', 'Los Angeles', 'Lender / Debt Fund', 'RE debt; Multifamily', [734, 426, 1127], 'LA-based private construction lender (e.g., $19.8M Philadelphia MF construction loan 2023).', {}),
 ('BH Properties', 'HQ', 'Los Angeles', 'Owner-Operator; Fund Manager / PE', 'Office; Industrial; Retail', [35, 529, 588], 'LA-based investment firm; Tollway North office park Plano (2026), El Paso industrial (2024).', {}),
 ('Banyan Residential', 'HQ', 'Los Angeles', 'Developer; Owner-Operator', 'Multifamily; SFR / BTR', [631, 576, 815], 'LA-based multifamily/BTR developer; Banyan Flats Dallas with Bridge Investment Group (2024).', {}),
 ('Westwood Financial', 'HQ', 'Los Angeles', 'Owner-Operator', 'Retail', [211, 252, 308, 496], 'LA-based grocery-anchored retail investor; active buyer in GA/TX 2024-25.', {'aliases': 'Westwood Financial Corp.'}),
 ('ShainRealty Capital', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [428, 812, 985], 'LA-based MF investor; Yorktown Dallas $39.5M (2025).', {}),
 ('Stockdale Capital Partners', 'HQ', 'Los Angeles', 'Fund Manager / PE', 'Office; Retail', [184, 229, 583], 'LA-based; owns Greenway Plaza Houston (office).', {}),
 ('Trion Properties', 'HQ', 'Los Angeles', 'Fund Manager / PE', 'Multifamily', [1117, 761, 1195], 'PE real estate firm with offices in LA and Miami; Beaverton $94.8M portfolio (2022).', {}),
 ('Cottonwood Group', 'HQ', 'Los Angeles', 'Fund Manager / PE; Lender / Debt Fund', 'RE debt; Multifamily; Hospitality', [746, 143], 'LA-based private equity real estate firm; $240M Boston Seaport loan (2023), $122M construction loan (2026). Not Cottonwood Communities (SLC).', {}),
 ('Industrial Realty Group', 'HQ', 'Los Angeles', 'Owner-Operator; Developer', 'Industrial; Retail', [117, 246, 314], 'LA-based; 150+ properties in 31 states; contribution deal with Sachem Capital to form $3.4B industrial REIT (2026).', {'aliases': 'IRG'}),
 ('JRK Property Holdings', 'HQ', 'Los Angeles', 'Owner-Operator; Fund Manager / PE', 'Multifamily', [164, 312, 467, 823], 'LA-based; 77 Park Ave Hoboken (2026); Chase Knolls (Sherman Oaks) + WestEnd25 684 units (2025).', {'aliases': 'JRK'}),
 ('Arc Capital Partners', 'HQ', 'Los Angeles', 'Fund Manager / PE', 'Industrial; Multifamily', [456, 1058, 1316], 'LA-based investment firm; JV buys in AZ and Houston.', {}),
 ('Decron Properties', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily; Retail', [44, 3, 538], 'LA-based; 5550 Wilshire 163u $114M (2026); Playa Lincoln retail refi (2026).', {}),
 ('Haven Realty Capital', 'HQ', 'Los Angeles', 'Fund Manager / PE', 'Multifamily; SFR / BTR', [1109, 1086, 1210], 'LA-based; MF dispositions in Houston/Las Vegas (2022).', {}),
 ('Macerich', 'HQ', 'Santa Monica', 'Public REIT', 'Retail', [124, 795, 990], 'NYSE: MAC. Santa Monica-based mall REIT; bought Annapolis Mall $272M (2026); Kings Plaza, Queens Center.', {}),
 ('Partners Capital', 'HQ', 'Los Angeles', 'Developer; Owner-Operator', 'Retail', [324, 496, 921], 'LA-based retail developer/owner; Henderson NV $50M retail project with CAST (2025).', {}),
 ('Positive Investments', 'HQ', 'Los Angeles', 'Owner-Operator', 'Senior housing; Affordable housing', [68, 71, 786], 'LA-based buyer of affordable seniors housing in SoCal ($12.5M, 2026).', {}),
 ('Bershon Realty Co.', 'HQ', 'Los Angeles', 'Owner-Operator', 'Retail', [228, 216], 'LA-based retail owner; Provo and Elk Grove centers (2025).', {}),
 ('Broadshore Capital Partners', 'HQ', 'Los Angeles', 'Fund Manager / PE', 'Office', [463, 464], 'LA-based; renovated Energy Corridor office, Houston (2024).', {}),
 ('Calmwater Capital', 'HQ', 'El Segundo', 'Lender / Debt Fund', 'RE debt', [299, 42], 'El Segundo-based bridge lender/investor; $22.8M Park City refi (2025).', {}),
 ('Cohen Asset Management', 'HQ', 'Los Angeles', 'Owner-Operator', 'Industrial', [901, 1083], 'LA-based; Falcon Park 303 Glendale AZ $81.7M (2023); Roanoke TX DC.', {}),
 ('Entrada Partners', 'HQ', 'Los Angeles', 'Fund Manager / PE', 'Industrial', [491, 300], 'LA-based industrial investor (DFW, Houston).', {}),
 ('Hankey Capital', 'HQ', 'Los Angeles', 'Lender / Debt Fund', 'RE debt', [1157, 373], 'West LA-based real estate lender (Echo Park MF acquisitions; Hollywood office).', {'region': 'Westside'}),
 ('IMT Capital', 'HQ', 'Los Angeles', 'Owner-Operator; Fund Manager / PE', 'Multifamily', [427, 1088], 'LA-based; Marquis at Desert Ridge Phoenix (2025); Helix Lake Mary $125.1M (2022). Affiliate IMT Residential (PM).', {'aliases': 'IMT; IMT Residential'}),
 ('Langdon Street Capital', 'HQ', 'Los Angeles', 'Fund Manager / PE', 'Multifamily', [1042, 1064], 'LA-based MF investor (Plano, Austin 2022).', {}),
 ('MJW Investments', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily; Student housing', [1206, 490], 'LA-based; sold 696-bed student housing Denton (2024).', {}),
 ('McCourt Partners', 'HQ', 'Los Angeles', 'Developer', 'Mixed-use; Multifamily', [30, 166], 'LA-based; ElevenOneEleven Culver City with Lincoln Property ($132.7M construction loan, 2026); North Hills Raleigh partner.', {}),
 ('Meta Housing Corp.', 'HQ', 'Los Angeles', 'Developer; Owner-Operator', 'Affordable housing; Senior housing', [542, 302], 'LA-based affordable developer; 1400 Long Beach 163u (2024).', {'aliases': 'Meta Housing'}),
 ('North Palisade Partners', 'HQ', 'Los Angeles', 'Developer', 'Industrial; Self-storage', [1094, 971], 'LA-based; Huntington Park self-storage (2023), Reno industrial (2022).', {}),
 ('Odyssey Properties Group', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [1078, 1084], 'LA-based MF investor; 578 units DFW, Nola on 50th Phoenix (2022).', {}),
 ('Pro Residential', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [1182, 1328], 'LA-based; Phoenix MF dispositions (2022).', {}),
 ('SBH Real Estate Group', 'HQ', 'Los Angeles', 'Developer', 'Retail; Net lease', [1057, 1123], 'LA-based net-lease retail developer (Gardena, Fontana).', {}),
 ('Tides Equities', 'HQ', 'Los Angeles', 'Owner-Operator; Syndicator', 'Multifamily', [1066, 93], 'LA-based value-add MF syndicator (Phoenix/Dallas).', {}),
 ('Uncommon Developers', 'HQ', 'Los Angeles', 'Developer', 'Industrial; Office', [323, 249], 'LA-based; bought 601 S. Figueroa DTLA office tower $210M (2025); Apple Valley 1.1 MSF DC.', {}),
 ('AndMark Management Co.', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [1273], 'LA-based; sold Paseo Del Sol Tucson $33.6M (2022).', {}),
 ('Ascendant Capital Partners', 'HQ', 'Los Angeles', 'Owner-Operator', 'Hospitality', [87], 'LA-based; eight-hotel portfolio Virginia Beach/Outer Banks (2026).', {}),
 ('BLDG Partners', 'HQ', 'Los Angeles', 'Owner-Operator', 'Affordable housing; Multifamily', [377], 'LA-based; bought 392-unit 100% affordable property (2025).', {}),
 ('Barker Pacific Group', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily; Office', [432], 'LA-based investment firm; Chesapeake Apartments Austin (2025).', {}),
 ('Claridge Properties', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [1187], 'LA-based; Houston MF refi $11.7M (2022).', {}),
 ('Coast View Strategies', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [452], 'LA-based buyer of two Minneapolis MF properties $15.9M (2024).', {}),
 ('Convergence Capital Management', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [1092], 'LA-based value-add buyer, Brooks Townhomes San Antonio (2022).', {}),
 ('CrownGuard Capital', 'HQ', 'Los Angeles', 'Lender / Debt Fund', 'RE debt', [31], 'LA-based commercial lender; $15.5M bridge/construction loan (2026).', {}),
 ('Cypress Equity Investments', 'HQ', 'Los Angeles', 'Developer; Owner-Operator', 'Multifamily', [1327], 'LA-based MF developer (CEI); Hailey Tacoma (2022).', {'aliases': 'CEI'}),
 ('DEM', 'HQ', 'Los Angeles', 'Owner-Operator', 'Senior housing', [215], 'LA-based DEM Inc.; 55 Resort Scottsdale active adult $32.7M (2025).', {'aliases': 'DEM Inc.'}),
 ('Element Property Co.', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [1132, 1273], 'LA-based; Villas Esperanza Albuquerque (2022).', {'aliases': 'Element Property Group'}),
 ('Excelsior Partners', 'HQ', 'Los Angeles', 'Owner-Operator', 'Office', [1322], 'LA-based; sold Carlsbad R&D building $9.5M (2022).', {}),
 ('Foundational Real Estate', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily; Retail', [82], 'LA-based buyer, Chicago apartment/retail building (2026).', {}),
 ('Gomel Capital Partners', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [832], 'LA-based; sold 63-unit East Dallas complex (2023).', {}),
 ('GreenLake Asset Management', 'HQ', 'Los Angeles', 'Lender / Debt Fund', 'RE debt', [870], 'LA-based; $34.4M financing for Fountain Square CT (2023).', {}),
 ('HATCHspaces', 'HQ', 'Los Angeles', 'Developer; Owner-Operator', 'Medical office', [1287], 'LA-based; JV with NexCore and Nuveen (2022).', {}),
 ('Hackman Capital Partners', 'HQ', 'Los Angeles', 'Owner-Operator; Developer', 'Office; Mixed-use', [433], 'Studio owner/developer; $1B Television City redevelopment approved (2025). HQ city to confirm on site.', {}),
 ('Hollywood Holdings', 'HQ', 'Los Angeles', 'Family Office', 'Retail', [1280], 'LA-based private family office; Gershwin Lofts retail, Hollywood (2022).', {}),
 ('Hyperion Realty Capital', 'HQ', 'Los Angeles', 'Fund Manager / PE', 'Retail', [1023], 'LA-based (formerly Portal Investment Management); Meridian Place Puyallup (2023).', {'aliases': 'Portal Investment Management'}),
 ('Jacobson Co.', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [1305], 'LA-based; Morada Plano 183u (2022).', {}),
 ('Kearny Real Estate Co.', 'HQ', 'Los Angeles', 'Developer; Owner-Operator', 'Industrial', [925], 'LA-based developer/investor; sold Corona Lakeside Logistics Center (2023).', {}),
 ('Lunada Rose Partners', 'HQ', 'Los Angeles', 'Owner-Operator', 'Industrial', [506], 'LA-based; 185k SF Houston industrial (2024).', {}),
 ('Manhattan West', 'HQ', 'Los Angeles', 'Developer; Owner-Operator', 'Multifamily; Industrial', [1157, 1216], 'LA-based; Echo Park MF development (2022), Pasadena industrial with RanchHarbor.', {}),
 ('Marble Partners Management', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [1215], 'LA-based; Sofia Apartments Austin with Lion RE (2022).', {}),
 ('Metrobloks', 'HQ', 'Los Angeles', 'Developer', 'Data center', [372], 'LA-based data center developer; Miami site (2025).', {}),
 ('Muinzer', 'HQ', 'Los Angeles', 'Owner-Operator', 'Student housing', [387], 'LA-based student housing owner (with T2 Capital).', {}),
 ('NAS Investment Solutions', 'HQ', 'Los Angeles', 'Syndicator; Owner-Operator', 'Multifamily', [1003], 'LA-based; Willowpark OKC 160u (2023).', {}),
 ('Pacific Development Partners', 'HQ', 'Los Angeles', 'Owner-Operator; Developer', 'Multifamily', [196], 'LA-based; Montreux Phoenix 335u, $84M PCCP refi (2026).', {}),
 ('Pacific Properties Group', 'HQ', 'Los Angeles', 'Owner-Operator', 'Industrial', [46], 'LA-based equity partner on Riverside light industrial portfolio (2026).', {}),
 ('Pegasus Real Estate', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [1242], 'LA-based; sold Ashford Apartments Carrollton (2022).', {}),
 ('The Pinyon Group', 'HQ', 'Los Angeles', 'Developer', 'Affordable housing; Senior housing', [385], 'LA-based; Vintage at Marja Acres Carlsbad with USA Properties Fund (2025).', {'aliases': 'Pinyon Group'}),
 ('Primestor Development', 'HQ', 'Los Angeles', 'Developer; Owner-Operator', 'Retail', [621], 'LA-based; Esplanade Oxnard $90M (2024).', {}),
 ('SAM Residential Group', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [1297], 'LA-based value-add MF (Phoenix 2022).', {}),
 ('Sandstone Properties', 'HQ', 'Los Angeles', 'Developer', 'Multifamily; Hospitality', [1095], 'LA-based; 35-story MF + hotel conversion at 6400 Canoga Ave, Woodland Hills ($28M loan, 2022).', {}),
 ('Sierra Ridge Capital', 'HQ', 'Los Angeles', 'Owner-Operator', 'Industrial', [29, 46], 'LA-based; Phoenix industrial $31M (2026); Riverside portfolio from Oxford (2026).', {}),
 ('Square House Capital', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [1047], 'LA-based value-add buyer, Radius on Grove Austin (2022).', {}),
 ('Stanton Road Capital', 'HQ', 'Los Angeles', 'Owner-Operator', 'Office', [502, 808], 'LA-based office owner (Austin, Dallas).', {}),
 ('VMG Properties', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [1039], 'LA-based; sold Long Beach-area MF $9.3M (2022).', {}),
 ('Vista Investment Group', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [284], 'LA-based; Seattle three-property MF portfolio $35.2M (2025).', {}),
 ('Kilroy Realty', 'HQ', 'Los Angeles', 'Public REIT', 'Office; Mixed-use', [1279], 'NYSE: KRC. LA-based office/life-science REIT.', {'aliases': 'Kilroy Realty Corp.'}),
 ('American Realty Advisors', 'HQ', 'Los Angeles', 'Fund Manager / PE', 'Diversified', [536], 'LA-area institutional RE investment manager (REB: LA-based). HQ address to confirm on site (region).', {}),
 ('Tryperion Holdings', 'HQ', 'Los Angeles', 'Fund Manager / PE', 'Multifamily; Office', [803, 7], 'LA-based; Cerritos Corporate Center JV with Cress (2026); MF preferred equity.', {}),
 ('DreamField Capital', 'HQ', 'Los Angeles', 'Owner-Operator', 'Multifamily', [265], 'LA-based; Nichols Park Austin 200u (2025).', {}),
]

# ---------------- Region pass 2: Westside HQ firms ----------------
ROWS['Westside HQ'] = [
 ('BLT Enterprises', 'HQ', 'Santa Monica', 'Owner-Operator', 'Industrial; Office', [1111, 394, 805], 'Santa Monica-based; seven-building CA acquisition $130M (2022); studios/soundstages investor.', {}),
 ('Bolour Associates', 'HQ', 'Beverly Hills', 'Owner-Operator; Lender / Debt Fund', 'Retail; Mixed-use; Multifamily', [1165, 608, 359], 'Beverly Hills-based; Hollywood mixed-use (2022); $20M financing for retail-to-apartment portfolio (2024); Silver Lake retail $6.5M (2025).', {}),
 ('Gortikov Capital', 'HQ', 'Santa Monica', 'Owner-Operator', 'Affordable housing; Multifamily', [484, 580], 'Santa Monica-based; Samo Collection affordable portfolio, Santa Monica $120M (2024).', {}),
 ('Anderson Real Estate', 'HQ', 'Los Angeles', 'Owner-Operator; Developer', 'Office', [33], 'Family-owned developer/manager; $550M refi of Anderson Towers, Century City (2026).', {'region': 'Westside'}),
 ('Artisan Capital', 'HQ', 'Beverly Hills', 'Owner-Operator', 'Multifamily', [1069], 'Beverly Hills-based; Artisan Prime JV bought Montana on Butler Phoenix $24M (2022).', {}),
 ('Combined Properties', 'HQ', 'Beverly Hills', 'Owner-Operator', 'Retail', [1043], 'Beverly Hills-based; sold three grocery-anchored LA County centers 400k+ SF (2022).', {}),
 ('KR Properties', 'HQ', 'Beverly Hills', 'Owner-Operator', 'Multifamily', [1104], 'Beverly Hills-based; bought The Eleven Hundred near Sacramento $119M (2022).', {}),
 ('Karney Properties', 'HQ', 'Santa Monica', 'Owner-Operator', 'Industrial', [476], 'Santa Monica-based; Phoenix cross-dock $69.5M (2024).', {}),
 ('Omninet Capital', 'HQ', 'Beverly Hills', 'Owner-Operator', 'Retail; Medical office; Multifamily', [1059], 'Beverly Hills-based; sold Nellis Plaza Las Vegas $25M (2022).', {}),
 ('Turner Impact Capital', 'HQ', 'Santa Monica', 'Fund Manager / PE', 'Medical office; Affordable housing', [534], 'Santa Monica-based impact RE manager; Turner Healthcare Facilities Fund ($35.8M financing, 2024).', {}),
]

# ---------------- Region pass 3: South Bay, Long Beach & Gateway HQ firms ----------------
ROWS['South Bay HQ'] = [
 ('Storm Properties', 'HQ', 'Torrance', 'Owner-Operator; Developer', 'Industrial', [347, 423, 1075], 'Subsidiary of Torrance-based Storm Industries; IOS buys (Santa Ana 2025).', {'aliases': 'Storm Industries'}),
 ('Welcome Group', 'HQ', 'El Segundo', 'Owner-Operator; Developer', 'Hospitality', [1106, 900], 'El Segundo-based hotel owner/developer; Hyatt Place El Segundo $49M (2022); AC Hotel Pasadena ($36.8M construction loan, 2023).', {}),
 ('Calbay Development', 'HQ', 'Manhattan Beach', 'Owner-Operator', 'Retail', [1312], 'Manhattan Beach-based; Alhambra retail fee interest (2022).', {}),
 ('DPI Retail', 'HQ', 'El Segundo', 'Developer; Owner-Operator', 'Retail', [1016], 'El Segundo-based retail developer; sold center $21.2M to Milan Capital (2023).', {}),
 ('Dunbar Real Estate Holdings', 'HQ', 'El Segundo', 'Owner-Operator', 'Retail; Industrial', [1015], 'El Segundo-based; 92,640 SF retail/industrial portfolio LA County (2023).', {}),
 ('InSite Property Group', 'HQ', 'Torrance', 'Owner-Operator; Developer', 'Self-storage', [1332], 'Torrance-based; Storage Maxx Homestead FL (2022).', {}),
 ('The Klabin Co.', 'HQ', 'Torrance', 'Owner-Operator', 'Industrial; Retail', [1276], 'Torrance-based owner; founder Stuart Klabin died 2022 (REB obituary). Confirm current activity.', {'aliases': 'Klabin Co.'}),
 ('Swami International', 'HQ', 'Gardena', 'Owner-Operator', 'Multifamily', [482], 'Gardena-based; bought Torrance MF $11.7M (2024).', {}),
]

# ---------------- Region pass 4: San Fernando Valley & North County HQ firms ----------------
ROWS['SFV HQ'] = [
 ('Alliant Strategic Development', 'HQ', 'Calabasas', 'Developer', 'Affordable housing; Multifamily', [1009], 'ASD (Alliant); four TOD affordable projects, 727 units, Canoga Park/Van Nuys/North Hollywood (2023).', {'aliases': 'ASD'}),
 ('Avant Real Estate', 'HQ', 'Glendale', 'Owner-Operator', 'Retail', [39], 'Glendale-based; value-add retail Santa Clarita $27.5M (2026).', {}),
 ('Chase Partners', 'HQ', 'Glendale', 'Owner-Operator', 'Retail; Net lease', [241, 652], 'Glendale-based net-lease retail seller (2025).', {}),
 ('MTSA Properties', 'HQ', 'Glendale', 'Owner-Operator', 'Retail', [225], 'Glendale-based; bought SGV retail asset $4.3M (2025).', {}),
 ('Toibb Enterprises', 'HQ', 'Woodland Hills', 'Owner-Operator', 'Retail', [1029], 'Woodland Hills-based; sold Simi Valley Promenade (2023).', {}),
 ('Public Storage', 'HQ', 'Glendale', 'Public REIT; Owner-Operator', 'Self-storage', [1163], 'NYSE: PSA. Glendale-based self-storage REIT; large corporate AM/acquisitions/finance teams.', {}),
]

# ---------------- Region pass 5: San Gabriel Valley & East HQ firms ----------------
ROWS['SGV HQ'] = [
 ('Gemdale USA', 'HQ', 'Pasadena', 'Developer; Owner-Operator', 'Office; Multifamily; Mixed-use', [1281, 1298], 'Pasadena-based; Agoura Hills business park $29.7M with Harbor Associates (2022); sold Netflix-occupied Hollywood campus $93M.', {}),
 ('ExchangeRight', 'HQ', 'Pasadena', 'Non-traded REIT / DST; Fund Manager / PE', 'Net lease; Retail', [454], 'Pasadena-based net-lease DST/REIT sponsor; 13 Tractor Supply sale-leasebacks (2024).', {}),
 ('GE Development', 'HQ', 'Alhambra', 'Developer', 'Multifamily', [707], 'Alhambra-based; The One, San Gabriel ($32.2M Calmwater construction loan, 2024).', {}),
 ('Halferty Development Co.', 'HQ', 'Pasadena', 'Developer', 'Retail; Net lease', [1325], 'Pasadena-based retail developer; Rosamond single-tenant sales $19.3M (2022).', {}),
]

# ---------------- Region pass 1b: deals in Central LA (firms not tagged "<LA city>-based" in the post) ----------------
# 'kh' = HQ city from domain knowledge, not stated in the post: kept Partial and confirmed/cleared in the Phase 5 site check.
ROWS['Central LA deals'] = [
 ('Cityview', 'HQ', 'Los Angeles', 'Developer; Fund Manager / PE', 'Multifamily', [177, 231, 541, 619], 'Infill MF developer/investor; 265u Gardena with Stockbridge (2026); Silva 221u Silver Lake with Wafra (2024).', {'kh': 1}),
 ('Hudson Pacific Properties', 'HQ', 'Los Angeles', 'Public REIT', 'Office', [821, 1237], 'NYSE: HPP. West Coast office and studio REIT; sold two LA office properties $72.5M (2023).', {'kh': 1, 'aliases': 'Hudson Pacific'}),
 ('Champion Real Estate', 'HQ', 'Los Angeles', 'Owner-Operator; Developer', 'Student housing; Multifamily', [1000, 1143, 1318], 'USC-area student housing owner; Victory on Portland $16.1M refi (2023).', {'kh': 1}),
 ('AMCAL Housing', 'HQ', 'Agoura Hills', 'Developer; Owner-Operator', 'Affordable housing; Multifamily; Student housing', [580], 'The Clarendon LA $101M refi (2024).', {'kh': 1}),
 ('Lowe', 'HQ', 'Los Angeles', 'Developer; Owner-Operator; Fund Manager / PE', 'Hospitality; Office; Multifamily', [1021, 1090, 770], 'LA-based (REB); 113k SF office in Arts District (2023).', {'aliases': 'Lowe Enterprises'}),
 ('LaTerra Development', 'HQ', 'Los Angeles', 'Developer', 'Multifamily', [792], '$143.5M financing for two LA MF properties (2023).', {'kh': 1}),
 ('Luzzatto Co.', 'HQ', 'Los Angeles', 'Owner-Operator; Developer', 'Office; Multifamily', [306], 'Depot & Atlas office campus LA, $32.4M C-PACE (2025).', {'kh': 1, 'aliases': 'The Luzzatto Co.'}),
 ('Relevant Group', 'HQ', 'Los Angeles', 'Developer; Owner-Operator', 'Hospitality; Multifamily', [945], 'Hollywood hotel/residential developer; Dream Hollywood $33.3M refi (2023).', {'kh': 1}),
 ('Reliable Properties', 'HQ', 'Los Angeles', 'Owner-Operator', 'Retail', [533], 'Barnsdall Square, LA (2024).', {'kh': 1}),
 ('Universe Holdings', 'HQ', 'Los Angeles', 'Owner-Operator; Developer', 'Senior housing; Multifamily', [1221, 121], 'LA-based (REB); Nantucket Creek active adult $30.3M refi; Park Encino sale (2026).', {}),
 ('Carolwood Equities', 'HQ', 'Beverly Hills', 'Owner-Operator', 'Office', [721], 'Beverly Hills-based; bought Aon Center (62 stories, DTLA) $153.3M (2024).', {}),
 ('TTM', 'HQ', 'Los Angeles', 'Owner-Operator', 'Retail', [956], 'LA-based (REB); HHLA retail center 248,841 SF (2023).', {}),
 ('Hankey Investment Co.', 'HQ', 'Los Angeles', 'Owner-Operator', 'Office; Mixed-use', [190], 'Sunset Media Center $61M with Barker Pacific (2026). Hankey Group affiliate (Hankey Capital = lending arm).', {'kh': 1, 'aliases': 'Hankey Investment'}),
 ('Jamison Services', 'HQ', 'Los Angeles', 'Owner-Operator; Developer', 'Office; Affordable housing; Multifamily', [91], 'Koreatown-based owner; 4,000 affordable units plan with Kennedy Wilson (2026).', {'kh': 1, 'aliases': 'Jamison'}),
 ('NewMark Merrill Companies', 'HQ', 'Woodland Hills', 'Owner-Operator; Developer', 'Retail', [735, 943], 'Grocery-anchored retail owner; Janss Marketplace Thousand Oaks 172k SF (2023).', {'kh': 1, 'aliases': 'NewMark Merrill'}),
 ('Advanced Real Estate', 'Portfolio only', '', 'Owner-Operator', 'Multifamily', [108, 128, 512], 'Casa La Paz Rowland Heights 126u (2026); two Hollywood MF 393u (2026); Canvas LA DTLA $62M (2024).', {}),
 ('Standard Communities', 'Portfolio only', '', 'Owner-Operator; Fund Manager / PE', 'Affordable housing', [797, 472, 980], 'Six LA-metro affordable communities $122M (2023); $1B multi-state affordable portfolio (2024).', {}),
 ('Waterton', 'Portfolio only', 'Chicago', 'Fund Manager / PE; Owner-Operator', 'Multifamily; Hospitality', [199, 292, 435, 467], 'Motif 395u LA (2025) and other LA MF buys.', {'hq_state': 'IL'}),
 ('Landmark Properties', 'Portfolio only', 'Athens', 'Developer; Owner-Operator', 'Student housing', [351, 678, 979], 'Two LA student housing communities with Stockbridge (2025).', {'hq_state': 'GA'}),
 ('Stockbridge', 'Portfolio only', 'San Francisco', 'Fund Manager / PE', 'Multifamily; Student housing; Industrial', [177, 351], 'Capital partner: Cityview Gardena 265u (2026), Landmark LA student housing (2025).', {'aliases': 'Stockbridge Capital Group'}),
 ('Mosaic Investment Partners', 'Portfolio only', '', 'Developer', 'Student housing', [139, 844], '$56M 260-bed student housing near USC completed (2026).', {}),
 ('Raintree Partners', 'Portfolio only', '', 'Owner-Operator', 'Student housing; Multifamily', [138, 441], 'Sold UCLA student housing portfolio $62.6M (2026); Candela 112u LA (2024).', {}),
 ('Carmel Partners', 'Portfolio only', 'San Francisco', 'Fund Manager / PE; Developer', 'Multifamily; Mixed-use', [878, 798], 'VOX at Cumulus 910u LA (2023); Forge at Alloy 1 MSF mixed-use DTLA plan (2023).', {'aliases': 'Carmel Properties'}),
 ('Concord Capital Partners', 'Portfolio only', '', 'Owner-Operator', 'Multifamily', [218, 293], 'LA apartment community $52.1M (2025).', {}),
 ('BKM Capital Partners', 'Portfolio only', 'Newport Beach', 'Fund Manager / PE', 'Industrial', [94, 954], 'Newport Beach-based (OC); Carson Industrial Center $95M (2026).', {}),
 ('Prime Residential', 'Portfolio only', '', 'Owner-Operator', 'Multifamily', [80], 'Palm Court Apartments LA $51.2M (2026).', {}),
 ('Winstar Properties', 'Portfolio only', '', 'Owner-Operator', 'Multifamily', [81], '205-unit LA apartment complex (2026).', {}),
 ('FAMH Group', 'Portfolio only', '', 'Owner-Operator', 'Multifamily', [371], 'The BW Apartments LA $58.1M (2025).', {}),
 ('Amorosa Cos.', 'Portfolio only', '', 'Owner-Operator', 'Multifamily', [219], '119-unit LA apartment complex (2025).', {}),
 ('LA Apartments', 'Portfolio only', '', 'Owner-Operator', 'Multifamily', [1307], 'Six-property Westside MF portfolio (2022).', {}),
 ('Cinespace Studios', 'Portfolio only', 'Chicago', 'Owner-Operator; Developer', 'Office', [162], 'Opened new LA soundstage campus (2026).', {'hq_state': 'IL'}),
 ('Seachange Partners', 'Portfolio only', '', 'Developer', 'Affordable housing', [114], 'Two LA affordable projects, $15.6M construction financing (2026).', {}),
 ('Wellpointe', 'Portfolio only', '', 'Developer', 'Senior housing; Affordable housing', [79], '$2B affordable seniors housing campus planned in LA (2026).', {}),
 ('HSR', 'Portfolio only', '', 'Developer', 'Multifamily', [182], '281-unit LA apartment project with Haseko North America (2026).', {}),
 ('Haseko North America', 'Portfolio only', '', 'Developer', 'Multifamily', [182], '281-unit LA apartment project with HSR (2026).', {}),
 ('Kingsbarn', 'Portfolio only', 'Las Vegas', 'Fund Manager / PE; Non-traded REIT / DST', 'Office', [373], 'Eight-story Hollywood Walk of Fame office (2025).', {'hq_state': 'NV', 'aliases': 'Kingsbarn Realty Capital'}),
 ('Northland', 'Portfolio only', 'Newton', 'Owner-Operator', 'Multifamily', [1063], 'THEA at Metropolis DTLA $504M (2022); still holds.', {'hq_state': 'MA'}),
 ('Reuben Brothers', 'Portfolio only', 'London', 'Owner-Operator; Lender / Debt Fund', 'Mixed-use; Hospitality', [834, 993], '$2.5B Century Plaza mixed-use completed (2023); Standard Hotel WeHo loan.', {'hq_state': 'UK'}),
 ('Unibail-Rodamco-Westfield', 'Portfolio only', 'Paris', 'Public REIT', 'Retail', [830], 'Westfield Century City $925M financing (2023).', {'hq_state': 'FR', 'aliases': 'URW'}),
 ('Silverstein Properties', 'Portfolio only', 'New York', 'Owner-Operator; Developer', 'Office', [957], 'U.S. Bank Tower DTLA $60M renovation (2023).', {'hq_state': 'NY', 'aliases': 'Silverstein'}),
 ('GI Partners', 'Portfolio only', 'San Francisco', 'Fund Manager / PE', 'Data center; Office', [1348], 'One Wilshire data center DTLA $389.2M refi (2022).', {}),
 ('Waterbridge Capital', 'Portfolio only', '', 'Owner-Operator', 'Office', [948, 952], 'Bought Union Bank Plaza DTLA ($75M loan, 2023).', {}),
 ('Dedeaux Properties', 'Portfolio only', '', 'Owner-Operator', 'Industrial', [778], '$190M sale-leaseback distribution facility near LA with 99 Cents Only (2023).', {}),
 ('California Landmark Group', 'Portfolio only', '', 'Developer', 'Multifamily', [620], 'Delivered 100-unit LA apartment complex (2024).', {}),
 ('MWest Holdings', 'Portfolio only', '', 'Owner-Operator', 'Multifamily', [738], 'The View apartments LA with BGO, $47.5M refi (2023).', {'aliases': 'MWest'}),
 ('Silver Creek Development', 'Portfolio only', '', 'Developer', 'Mixed-use', [1147], '8850 Sunset Blvd mixed-use redevelopment, West Hollywood (2022).', {'aliases': 'Silver Creek'}),
]

# ---------------- Region passes 2b-5b: deals in Westside / South Bay / SFV / SGV, plus LA HQ firms found by name search ----------------
ROWS['Other regions deals'] = [
 # LA County HQ (post says LA-based, or kh = confirm on site)
 ('PCCP', 'HQ', 'Los Angeles', 'Fund Manager / PE; Lender / Debt Fund', 'RE debt; Industrial; Multifamily', [15, 18, 21], 'LA-based real estate investment manager (debt + equity); $130M Newark construction loan (2026); JVs on Houston industrial.', {'aliases': 'PCCP LLC'}),
 ('Thorofare Capital', 'HQ', 'Los Angeles', 'Lender / Debt Fund', 'RE debt', [12, 20], 'LA-based bridge lender; multiple 2026 loans (Mesquite MOB, Houston MF).', {}),
 ('Mesa West Capital', 'HQ', 'Los Angeles', 'Lender / Debt Fund', 'RE debt', [63, 202], 'Commercial RE lender; $52M Sumner Mill refi (2026).', {'kh': 1}),
 ('Rexford Industrial', 'HQ', 'Los Angeles', 'Public REIT', 'Industrial', [642, 1198, 1338, 947], 'NYSE: REXR. SoCal infill industrial REIT; $1B 48-property portfolio from Blackstone (2024).', {'kh': 1, 'region': 'Westside', 'aliases': 'Rexford Industrial Realty; Rexford'}),
 ('Oaktree Capital Management', 'HQ', 'Los Angeles', 'Fund Manager / PE; Lender / Debt Fund', 'Multifamily; RE debt; Diversified', [327], 'LA-based (REB); $255.3M refi of four MF properties with TruAmerica.', {'aliases': 'Oaktree'}),
 ('SoLa Impact', 'HQ', 'Los Angeles', 'Fund Manager / PE; Developer', 'Affordable housing; Mixed-use', [361], 'South LA impact investor; Crenshaw Lofts $29M NMTC financing (2025).', {'kh': 1}),
 ('Thrive Living', 'HQ', 'Los Angeles', 'Developer', 'Affordable housing; Mixed-use', [730, 503], 'Costco-anchored mixed-use South LA (2024); industrial-to-affordable redevelopment with JPMorgan Chase.', {'kh': 1}),
 ('Majestic Realty Co.', 'HQ', 'City of Industry', 'Developer; Owner-Operator', 'Industrial; Retail; Office', [561], 'Large private industrial developer; Walnut shopping centers refi (2024).', {'kh': 1, 'aliases': 'Majestic Realty'}),
 ('Worthe Real Estate Group', 'HQ', 'Santa Monica', 'Developer; Owner-Operator', 'Office; Mixed-use', [912, 647, 907], 'Burbank Studios / Warner Bros. HQ 800k SF (2023), $475M refi with Stockbridge (2024); named among largest active LA office developers.', {'kh': 1, 'aliases': 'Worthe'}),
 ('Redcar Properties', 'HQ', 'Los Angeles', 'Developer', 'Office', [907], 'Named among the largest active LA office developers (REB 2023).', {'kh': 1}),
 ('G.H. Palmer Associates', 'HQ', 'Los Angeles', 'Developer; Owner-Operator', 'Multifamily', [362], 'Park Sierra Apartments Santa Clarita $168M refi (2025).', {'kh': 1, 'aliases': 'GH Palmer'}),
 ('California Commercial Investment Group', 'HQ', 'Westlake Village', 'Developer; Owner-Operator', 'Senior housing', [690, 209], '300-unit seniors housing Woodland Hills (2024); 236-unit senior living (2025).', {'kh': 1, 'aliases': 'CCI'}),
 ('Alagem Capital Group', 'HQ', 'Beverly Hills', 'Owner-Operator; Developer', 'Hospitality; Mixed-use', [684], 'Owner of Beverly Hilton; One Beverly Hills $2B with Cain International (2024).', {'kh': 1, 'aliases': 'Alagem Capital'}),
 ('Linc Housing', 'HQ', 'Long Beach', 'Developer; Public / Nonprofit', 'Affordable housing; Senior housing', [152], 'Nonprofit affordable developer; 64-unit Long Beach seniors project (2026).', {'kh': 1}),
 ('Montana Avenue Capital Partners', 'HQ', 'Santa Monica', 'Fund Manager / PE', 'Office; Medical office', [1122, 1287], 'Sold El Segundo creative office $27.3M (2022); sold MOB to HATCHspaces/NexCore/Nuveen.', {'kh': 1}),
 ('Jamison Properties', 'HQ', 'Los Angeles', 'Owner-Operator', 'Office; Medical office', [911], 'Long Beach MOB $29M (2023). Jamison family entity (see Jamison Services).', {'kh': 1}),
 ('Harbor Associates', 'Portfolio only', '', 'Owner-Operator', 'Industrial; Office', [741, 982, 1281], 'Gardena industrial $55M (2023); 6922 Hollywood Blvd office (2023); Agoura Hills park with Gemdale.', {}),
 # out-of-area owners/developers with material LA County deals (Portfolio only)
 ('JPI', 'Portfolio only', 'Irving', 'Developer', 'Multifamily; Mixed-use', [181, 208, 688], '$150M first phase of Long Beach mall redevelopment (2026).', {'hq_state': 'TX'}),
 ('Legacy Partners', 'Portfolio only', 'Foster City', 'Developer; Owner-Operator', 'Multifamily', [358, 905], '200-unit Torrance apartments with DWS (2025).', {}),
 ('B.A.G. Investments', 'Portfolio only', '', 'Owner-Operator', 'Multifamily', [122], '104-unit Downey apartments (2026).', {}),
 ('Goodman North America', 'Portfolio only', '', 'Developer; Owner-Operator', 'Industrial', [325], '504,810 SF Long Beach industrial completed (2025).', {'aliases': 'Goodman'}),
 ('Harbor Group International', 'Portfolio only', 'Norfolk', 'Owner-Operator; Fund Manager / PE', 'Multifamily', [1153], 'Long Beach MF portfolio $180M (2022). SLC CRM miss - out-of-state portfolio owner.', {'hq_state': 'VA', 'aliases': 'Harbor Group'}),
 ('Redwood West', 'Portfolio only', '', 'Owner-Operator', 'Retail; Mixed-use', [92], 'The Pike Long Beach 394,616 SF with Panattoni (2026).', {}),
 ('Panattoni Development', 'Portfolio only', 'Newport Beach', 'Developer', 'Industrial; Retail', [92], 'The Pike Long Beach with Redwood West (2026).', {'aliases': 'Panattoni'}),
 ('Trammell Crow Residential', 'Portfolio only', 'Dallas', 'Developer', 'Multifamily', [644], 'Alexan West End Long Beach, $200M financing with R&V Management (2024).', {'hq_state': 'TX', 'aliases': 'TCR'}),
 ('R&V Management', 'Portfolio only', '', 'Developer; Owner-Operator', 'Multifamily', [644], 'Alexan West End Long Beach with TCR, $200M financing (2024).', {}),
 ('Prologis', 'Portfolio only', 'San Francisco', 'Public REIT', 'Industrial', [874, 1164], 'Lynwood development site (2023); Duke Realty SoCal projects (acquired 2022).', {'aliases': 'Duke Realty'}),
 ('DRA Advisors', 'Portfolio only', 'New York', 'Fund Manager / PE', 'Retail', [236], 'Long Beach Towne Center 870k SF with CenterCal (2025).', {'hq_state': 'NY'}),
 ('Helio Group', 'Portfolio only', '', 'Owner-Operator', 'Multifamily', [267, 268, 679], 'Arya Apartments Culver City $58M refi (2025); Cobalt 135u LA from Greystar (2024).', {}),
 ('Jackson Square Properties', 'Portfolio only', 'San Francisco', 'Owner-Operator', 'Multifamily', [62], 'Marina del Rey MF $170M (2026).', {}),
 ('Barings', 'Portfolio only', 'Charlotte', 'Fund Manager / PE; Institutional Investor', 'Multifamily; Industrial', [768, 1292], 'The Ventana West LA, $115M loan (2023); Smoky Hollow El Segundo industrial (2022).', {'hq_state': 'NC', 'aliases': 'Barings Real Estate'}),
 ('Cain International', 'Portfolio only', 'London', 'Fund Manager / PE; Developer', 'Mixed-use; Hospitality', [684], 'One Beverly Hills $2B with Alagem (2024).', {'hq_state': 'UK'}),
 ('GPI Companies', 'Portfolio only', '', 'Developer; Owner-Operator', 'Multifamily', [968, 500], 'Overland & Ayres West LA $84M construction (2023); Lofts at NoHo Commons 292u (2024).', {'aliases': 'GPI Cos.; GPI'}),
 ('Alta West Partners', 'Portfolio only', '', 'Owner-Operator', 'Industrial', [258], '104,795 SF Burbank industrial campus with OlivePoint (2025).', {}),
 ('OlivePoint Capital', 'Portfolio only', '', 'Owner-Operator', 'Industrial', [258], '104,795 SF Burbank industrial campus with Alta West (2025).', {}),
 ('Griffin Living', 'Portfolio only', '', 'Developer', 'Senior housing', [939, 1314], 'Santa Clarita seniors housing land site (2023).', {}),
 ('Kroenke Organization', 'Portfolio only', 'Columbia', 'Developer; Owner-Operator', 'Mixed-use; Retail', [366, 338], '52-acre mixed-use for Rams HQ (2025); Hollywood Park Inglewood.', {'hq_state': 'MO'}),
 ('Peachtree Group', 'Portfolio only', 'Atlanta', 'Owner-Operator; Lender / Debt Fund', 'Hospitality', [105], '220-key Marriott-branded hotel Palmdale (2026).', {'hq_state': 'GA'}),
 ('Spieker Senior Development Partners', 'Portfolio only', '', 'Developer', 'Senior housing', [927], 'Wisteria at Warner Center CCRC 486 units, Woodland Hills (2023).', {'aliases': 'Spieker'}),
 ('CapRock Partners', 'Portfolio only', 'Newport Beach', 'Developer; Fund Manager / PE', 'Industrial', [843, 861], 'Valley Center Business Park City of Industry (2023) and second SGV industrial deal.', {}),
 ('Swift Real Estate Partners', 'Portfolio only', 'San Francisco', 'Fund Manager / PE', 'Office', [130, 278], 'Sold 158,785 SF Pasadena office (2026).', {}),
 ('Azul Hospitality Group', 'Portfolio only', '', 'Owner-Operator; Developer', 'Hospitality', [185], 'Opened 173-room Hilton Arcadia (2026).', {}),
 ('Bridge Logistics Properties', 'Portfolio only', '', 'Owner-Operator', 'Industrial', [220], '450,000 SF City of Industry industrial portfolio (2025).', {}),
 ('Longpoint', 'Portfolio only', 'Boston', 'Fund Manager / PE', 'Industrial', [780, 1223, 1233], 'John Reed Commerce Center City of Industry 275k SF (2023); Van Nuys Airport industrial park $85M (2022).', {'hq_state': 'MA', 'aliases': 'Longpoint Realty Partners; Longpoint Partners'}),
 ('RCB Equities', 'Portfolio only', '', 'Owner-Operator', 'Retail', [514], 'Puente Hills Mall with REDA, $115M acquisition loan (2024).', {}),
 ('REDA', 'Portfolio only', '', 'Owner-Operator; Developer', 'Retail', [514], 'Puente Hills Mall with RCB Equities (2024).', {}),
 ('Shea Properties', 'Portfolio only', 'Aliso Viejo', 'Developer; Owner-Operator', 'Industrial; Multifamily; Retail', [34], '118,232 SF City of Industry industrial under construction (2026).', {}),
 ('Sunjoint Development', 'Portfolio only', '', 'Developer', 'Mixed-use; For-sale residential', [646], '49-acre residential/retail project in Walnut (2024).', {}),
 ('Majestic Asset Management', 'Portfolio only', '', 'Owner-Operator', 'Industrial; Office', [1116, 53], 'Telstar Building El Monte $73M (2022); Rivian-leased property from Hackman $27.2M.', {}),
 ('Hines', 'Portfolio only', 'Houston', 'Developer; Fund Manager / PE', 'Office; Mixed-use; Multifamily', [907, 501], 'Named among the largest active LA office developers (2023). LA office to confirm (Phase 5).', {'hq_state': 'TX'}),
]

# existing database firms with LA County evidence in the same corpus (presence added for LAC; HQ firms already seeded)
EXISTING = [
 ('Kennedy-Wilson', 'HQ', [14, 26, 91, 172], 'Fairfax Financial agreed to acquire Kennedy Wilson for $1.6B, taking it private (2026); 4,000 affordable units plan in LA with Jamison.'),
 ('CenterCal Properties', 'HQ', [236], 'Long Beach Towne Center 870k SF with DRA, redevelopment plan (2025).'),
 ('TruAmerica Multifamily', 'HQ', [17, 327, 149], 'Santa Clarita 154 townhomes groundbreaking (2026); $255.3M refi with Oaktree.'),
 ('CIM Group', 'HQ', [60, 131, 140], 'LA-based; frequent REB lender/owner.'),
 ('Ares Management', 'HQ', [150, 522, 256], 'LA-based; RE funds (Hyatt Regency Orlando $1B with RIDA, 2024).'),
 ('Gelt Venture Partners', 'HQ', [450, 740, 1101, 1330], 'LA-based MF investor (Gelt Ventures).'),
]

def run():
    firms = hcg.load('firms'); n = 0
    for grp, rows in ROWS.items():
        for name, pres, city, bm, ac, idx, notes, ex in rows:
            ex = dict(ex); kh = ex.pop('kh', 0); reg = ex.pop('region', None); st = ex.pop('hq_state', 'CA' if city else '')
            urls = [d[i]['url'] for i in idx]
            rec = dict(firm_name=name, metro='LAC', presence=pres, hq_city=city, hq_state=st, business_model=bm, asset_classes=ac,
                       source_url=urls[0], other_sources='; '.join(urls[1:]), found_by=FB,
                       notes=f'LAC REB ({grp}): ' + notes + (' HQ city from prior knowledge, not the post: confirm on firm site.' if kh else ''), **ex)
            if reg: rec['region'] = reg
            if pres == 'Portfolio only': rec['locations'] = 'LA County'
            r = hcg.upsert_firm(rec, firms, quiet=True); n += 1
            if r and kh and r.get('verification') != 'Verified': r['verification'] = 'Partial'
    for name, pres, idx, notes in EXISTING:
        urls = [d[i]['url'] for i in idx]
        hcg.upsert_firm(dict(firm_name=name, metro='LAC', presence=pres, other_sources='; '.join(urls), found_by=FB, notes='LAC REB: ' + notes), firms, quiet=True)
    hcg.save('firms', firms); print('upserted', n)

if __name__ == '__main__':
    run()
