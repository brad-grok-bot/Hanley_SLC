#!/usr/bin/env python3
"""San Diego County (SD) build, step 1: curated firms from Western/national Real Estate Business (rebusinessonline.com) posts
2021-2026 (work/SD/reb_metro.json + the wider REB corpus) and The Registry SoCal headlines/excerpts (work/SD/wp_registry.json,
theregistrysocal.com WP API; robots OK).

Evidence is looked up at run time, so every row cites a post that was pulled and read:
  HQ rows  -> a post that says "<SD city>-based <Firm>" (or "<Firm> ... based in <SD city>"); rows marked kh=1 are SD firms whose
              HQ city is not stated in a post (known from context) and cite the firm's SD deal posts; they stay Partial until the
              Phase 4 site check reads the HQ off the firm's own site.
  PORT rows -> metro posts whose title names the firm and an SD County place (never "San Marcos, Texas"); locations = that city.
Rows: (name, hq_city, business_model, asset_classes, notes, extra). extra: aliases, kh, region.
Region: hq_city via metros/SD.json regions; City of San Diego HQs without a ZIP stay 'San Diego city, area not confirmed' until
verify_sites reads a ZIP.
Excluded on review (not firms here): brokers/advisors (Kalal Investment Realty, Beacon Realty Advisors, London Moeder, Hanley
Investment Group, Pacific Coast Commercial, Voit, Lee & Associates, Marcus & Millichap, Matthews, Kidder Mathews, Strom), lenders
(Cal Coast / Cabrillo credit unions, Union Bank), contractors/architects (McCarthy, Mortenson, Pacific Building Group, R.D. Olson,
SCA, TFW, Carrier Johnson, Ware Malcomb, Lightfoot Planning), owner-users and tenants (Upper Deck, Qualcomm, Petco, Takeda,
TransMedics, Scripps Health, Family Health Centers, Buc-ee's, Callaway, Biotest), operators and property managers (Bayshire,
Sunrise Management, Belmont Village; Kisco is kept as an owner-developer), owner-user buyers (Coastal Holdings Group, North City Enterprise), public bodies (UC San Diego, SD Community College
District, County Water Authority), single-asset LLC buyers, and posts about San Marcos, Texas."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
W = os.path.join(ROOT, 'work', 'SD')
MET = json.load(open(os.path.join(W, 'reb_metro.json')))
COR = json.load(open(os.path.join(W, 'reb_corpus.json')))
REG = json.load(open(os.path.join(W, 'wp_registry.json'))) if os.path.exists(os.path.join(W, 'wp_registry.json')) else []
ALLP = MET + [p for p in COR if p['url'] not in {m['url'] for m in MET}] + [dict(url=r['url'], date=r['date'], title=r['title'], text=r['excerpt']) for r in REG]
FB = 'REB-SD'
SDC = sorted(hcg.METROS['SD']['cities'], key=len, reverse=True)
PLACE = re.compile(r'\b(' + '|'.join(re.escape(c) for c in SDC) + r')\b(?!,? (Texas|Tex\.))')
TEXAS = re.compile(r'San Marcos, (Texas|Tex)')

HQ = [
 # ---- City of San Diego (region from ZIP later) ----
 ('BioMed Realty', 'San Diego', 'Owner-Operator; Developer; Fund Manager / PE', 'Office', 'San Diego-based life-science owner-developer (Blackstone-owned); Somerville and Cambridge MA lab projects.', {}),
 ('Fairfield Residential', 'San Diego', 'Owner-Operator; Developer; Fund Manager / PE', 'Multifamily; Affordable housing', 'San Diego-based MF developer-owner; Raleigh high-rise buyer (2025); 425-unit metro Boston project; SEC adviser Fairfield Realty Advisors (92121).', {'aliases': 'Fairfield Realty Advisors; Fairfield'}),
 ('Pathfinder Partners', 'San Diego', 'Fund Manager / PE', 'Multifamily; Office', 'San Diego-based value-add fund manager; Sundance Milton WA 105u (2025); Hadley Thornton CO sale $38.5M.', {'aliases': 'Pathfinders Partners'}),
 ('CEG Capital Partners', 'San Diego', 'Owner-Operator', 'Retail; Multifamily', 'San Diego-based; Shops at Madison Place SD $23M (2025), Mesa College Square SD $10.5M (2022); CEG Multifamily affiliate.', {'aliases': 'CEG Multifamily'}),
 ('Sunroad Enterprises', 'San Diego', 'Developer; Owner-Operator', 'Office; Multifamily; Retail; Hospitality', 'San Diego owner-developer; Sunroad Centrum office tower $82.5M refi (2024); Vive Luxe MF $188M loan (2025).', {'kh': 1}),
 ('AAA Management', 'San Diego', 'Developer; Owner-Operator', 'Multifamily', 'San Diego-based MF developer; Ion Aero Apartments SD $99.4M construction loan (2023).', {}),
 ('Cisterra Development', 'San Diego', 'Developer', 'Mixed-use; Multifamily; Office', 'San Diego-based developer; 22-story Target-anchored tower downtown; Radian Apartments $98M refi (2025).', {'aliases': 'Cisterra'}),
 ('Pacifica Companies', 'San Diego', 'Developer; Owner-Operator', 'Hospitality; Multifamily', 'San Diego-based hotel and MF owner-developer; El Colibri Hotel Cambria (2021).', {'aliases': 'Pacifica Cos.; Pacifica Cos'}),
 ('SENTRE', 'San Diego', 'Owner-Operator; Fund Manager / PE', 'Industrial; Office', 'San Diego-based investment company; Carlsbad industrial $26.6M (2026), Parkway Commerce Center Poway $21.4M (2023), Tolleson AZ 322k SF.', {'aliases': 'Sentre'}),
 ('Tower 16 Capital Partners', 'San Diego', 'Fund Manager / PE', 'Multifamily', 'San Diego-based MF investor; Deco at Victorian Square Reno (2024); Tucson 456u portfolio sale $65.1M.', {'aliases': 'Tower 16 Capital; Tower 16'}),
 ('Alpine Capital Investments', 'San Diego', 'Owner-Operator', 'Industrial', 'San Diego-based; Redmond OR industrial park with Ethos Development (2026).', {'aliases': 'Alpine Capital'}),
 ('Badiee Development', 'San Diego', 'Developer', 'Industrial', 'San Diego-based industrial developer; Metro Air Park Logistics Center Sacramento 308,780 SF (2023).', {}),
 ('ConAm Group', 'San Diego', 'Owner-Operator; Fund Manager / PE', 'Multifamily', 'San Diego-based MF investor-manager (Harbour Court Portland sale via affiliate, 2021).', {'aliases': 'CONAM Group; ConAm; CONAM'}),
 ('Cardinal Industrial', 'San Diego', 'Owner-Operator', 'Industrial', 'San Diego-based; Agawam MA 128,500 SF industrial buy (2022).', {}),
 ('Comunidad Realty Partners', 'San Diego', 'Owner-Operator', 'Affordable housing; Multifamily', 'San Diego-based affordable owner; Dallas affordable refi $12.2M (2021).', {}),
 ('Hearthstone Capital', 'San Diego', 'Owner-Operator', 'Industrial', 'San Diego-based; bought Next Step Business Park Springville UT (2022).', {}),
 ('High Bluff Capital Partners', 'San Diego', 'Owner-Operator', 'Net lease; Retail', 'San Diego-based; 81-property Hardee\'s portfolio (2023).', {'aliases': 'High Bluff Capital'}),
 ('Integrity Community Partners', 'San Diego', 'Developer', 'Mixed-use', 'San Diego-based; Springfield VT mixed-use redevelopment $9.4M financing (2025).', {}),
 ('Interwest Capital Group', 'San Diego', 'Owner-Operator', 'Multifamily', 'San Diego-based MF buyer; ReNew Mills Ontario 142u $45.6M (2022).', {}),
 ('MC Strauss Company', 'San Diego', 'Owner-Operator', 'Office', 'San Diego-based; Lomas Pacific Office Park Kearny Mesa 88,522 SF (2022).', {'aliases': 'MC Strauss Co; MC Strauss'}),
 ('Manchester Financial Group', 'San Diego', 'Developer', 'Hospitality; Mixed-use; Office', 'San Diego-based developer; Fairmont Austin $430M refi (2024).', {}),
 ('Murphy Development Company', 'San Diego', 'Developer', 'Industrial', 'San Diego-based industrial developer; two spec buildings Otay Mesa (2021).', {'aliases': 'Murphy Development Co; Murphy Development'}),
 ('Next Space Development', 'San Diego', 'Owner-Operator', 'Multifamily', 'San Diego-based; San Antonio apartments with Brennan Pohle Group $11.8M loan (2022).', {}),
 ('OliverMcMillan', 'San Diego', 'Developer', 'Mixed-use; Retail; Multifamily', 'San Diego-based mixed-use developer; Fifth + Broadway Nashville (2021).', {}),
 ('Parallel Capital Partners', 'San Diego', 'Owner-Operator', 'Office', 'San Diego-based office investor; Irving TX complex $95M refi (2021).', {'aliases': 'Parallel Capital'}),
 ('Premier Realty Holdings', 'San Diego', 'Owner-Operator', 'Office', 'San Diego-based; 204,123 SF Las Vegas office buy (2021).', {}),
 ('Realty Income', 'San Diego', 'Public REIT', 'Net lease; Retail; Industrial', 'San Diego-based net-lease REIT; Spirit Realty $9.3B merger (2023), CIM 185-property portfolio $894M.', {'aliases': 'Realty Income Corp.; Realty Income Corp'}),
 ('Rio Capital Investments', 'San Diego', 'Owner-Operator', 'Retail', 'San Diego-based; 353,000 SF San Antonio retail with Triangle Capital (2026).', {}),
 ('Sunbelt Investment Holdings', 'San Diego', 'Owner-Operator', 'Retail; Net lease', 'San Diego-based; largest West Coast Home Depot, Anaheim Hills (2021).', {'aliases': 'Sunbelt Investment'}),
 ('Torrey Financial Group', 'San Diego', 'Owner-Operator', 'Net lease; Retail', 'San Diego-based; single-tenant retail Bakersfield sale (2026).', {}),
 ('Commercial Facilities Inc.', 'San Diego', 'Owner-Operator', 'Office; Industrial', 'San Diego-based adviser to a family-owned entity that sold a Carlsbad R&D building $18.6M (2023).', {'aliases': 'Commercial Facilities'}),
 ('Elevation Land Company', 'San Diego', 'Developer', 'Industrial; Land / Master-planned', 'San Diego-based; 1.8 MSF Otay Business Park with Crow Holdings Capital (2023-2026).', {'aliases': 'Elevation Land Co.; Elevation Land Co'}),
 ('American Assets Trust', 'San Diego', 'Public REIT', 'Office; Retail; Multifamily', 'San Diego REIT; 192-unit SD MF buy (2025).', {'kh': 1}),
 ('IQHQ', 'San Diego', 'Developer; Owner-Operator', 'Office', 'San Diego life-science developer; Elco Yards Bay Area (2021).', {'kh': 1}),
 ('Pierce Education Properties', 'San Diego', 'Developer; Owner-Operator', 'Student housing', 'San Diego student-housing developer; 169-bed TOPAZ near SDSU (2023).', {'kh': 1}),
 ('H.G. Fenton Company', 'San Diego', 'Owner-Operator; Developer', 'Industrial; Multifamily; Office', 'San Diego owner-developer; Kearny Mesa West Industrial Park 210,871 SF (2026).', {'kh': 1, 'aliases': 'H.G. Fenton; HG Fenton'}),
 ('Sudberry Properties', 'San Diego', 'Developer', 'Multifamily; Industrial; Retail', 'San Diego developer; The Brynn 200u SD (2025), Luma at El Corazon Oceanside 268u, Otay River Business Park Chula Vista.', {'kh': 1, 'aliases': 'Sudberry'}),
 ('Wakeland Housing & Development', 'San Diego', 'Developer; Public / Nonprofit', 'Affordable housing', 'San Diego affordable developer; $140M complex with MVE + Partners (2025); La Sabila seniors $57.9M.', {'kh': 1, 'aliases': 'Wakeland Housing; Wakeland'}),
 ('McMillin Companies', 'San Diego', 'Developer', 'Multifamily; Land / Master-planned', 'San Diego developer; Little Italy apartment sale $64.4M (2021).', {'kh': 1, 'aliases': 'McMillin'}),
 ('Cast Capital Partners', 'San Diego', 'Owner-Operator', 'Office; Medical office', 'San Diego office investor (seller of Four Governor Park, Loma Starr MOB).', {'kh': 1, 'aliases': 'Cast Capital'}),
 ('Murfey Companies', 'San Diego', 'Developer', 'Multifamily', 'San Diego MF developer; Stella Apartments $46.5M construction loan (2025).', {'kh': 1, 'aliases': 'Murfey Cos.; Murfey Cos'}),
 ('Affirmed Housing', 'San Diego', 'Developer', 'Affordable housing', 'San Diego affordable developer; Estrella 96u San Marcos CA (2023).', {'kh': 1}),
 # ---- North County / coastal ----
 ('Cane Capital', 'La Jolla', 'Owner-Operator', 'Multifamily', 'La Jolla-based MF buyer; Phoenix apartments $8.2M (2025).', {}),
 ('Mountain Pacific Properties', 'Del Mar', 'Owner-Operator', 'Retail', 'Del Mar-based; sold Escondido Gateway Shopping Center to Brixton $28M (2026).', {}),
 ('Ambient Communities', 'Encinitas', 'Developer; Owner-Operator', 'Multifamily; Office', 'Encinitas-based; downtown SD office towers bought for residential conversion (2024), 110-room hotel conversion (2025).', {}),
 ('Capstone Advisors', 'Carlsbad', 'Owner-Operator', 'Retail; Net lease', 'Carlsbad-based retail investor; Mission Escondido renovation (2025), Poway Valley sale $11.6M.', {}),
 ('HomeFed', 'Carlsbad', 'Developer; Owner-Operator', 'Land / Master-planned; Multifamily', 'Carlsbad master-planned developer (Otay Ranch Village III; SEC ERA Otay Village III Manager, Carlsbad 92008); Solona at Grand Escondido $167.5M (2021).', {'kh': 1, 'aliases': 'HomeFed Corp.; HomeFed Corporation'}),
 ('Kisco Senior Living', 'Carlsbad', 'Owner-Operator; Developer', 'Senior housing', 'Carlsbad-based seniors housing owner-operator; Gaithersburg MD project with Welltower (2021).', {'aliases': 'Kisco'}),
 ('Chelsea Investment Corporation', 'Carlsbad', 'Developer', 'Affordable housing', 'Carlsbad affordable developer; $155M Civita affordable development with Sudberry (2021).', {'kh': 1, 'aliases': 'Chelsea Investment Corp.; Chelsea Investment'}),
]

# existing db firms with an SD HQ (first created by another metro's build): set SD presence
EXISTING_HQ = [('MG Properties', 'San Diego'), ('Westcore', 'San Diego'), ('ColRich', 'San Diego'), ('Brixton Capital', 'San Diego'),
               ('CIRE Equity', 'San Diego'), ('Community HousingWorks', 'San Diego'), ('Vista Emerald', 'Encinitas'),
               ('Stos Partners', 'San Diego'), ('Gerrity Group', 'San Diego')]

# out-of-area owners/developers of SD County assets (Portfolio only unless another step finds an SD office)
PORT = [
 ('Steel Peak', '', 'Industrial'), ('RPG', '', 'Industrial; Retail'), ('Luminous Capital', '', 'Office'), ('Virtus Real Estate', 'Fund Manager / PE', 'Office'),
 ('Wimatex', '', 'Industrial; Office'), ('RAF Pacifica Group', 'Developer', 'Industrial'), ('F&F Capital', '', 'Office; Industrial'),
 ('Gildred Companies', '', 'Industrial'), ('Techbilt Companies', 'Developer', 'Industrial'), ('Coseo Properties', '', 'Medical office'),
 ('National City Investment Group', 'Developer', 'Multifamily'), ('KIRE Group', '', 'Multifamily'), 
 ('Black Lion Investment', '', 'Retail'), ('Old Grove', '', 'Industrial'), ('Bridge Group Investments', '', 'Retail'),
 ('Crow Holdings Capital', 'Fund Manager / PE; Developer', 'Industrial'), ('Rockefeller Group', 'Developer', 'Industrial'),
 ('BentallGreenOak', 'Fund Manager / PE', 'Office'), ('Investcorp', 'Fund Manager / PE', 'Industrial'), ('Oxford Properties', 'Fund Manager / PE', 'Office'),
 ('Calbay Development', 'Developer', ''), ('Campus Realty Advisors', '', 'Student housing'), ('Harrison Street', 'Fund Manager / PE', ''),
 ('Dalfen Industrial', 'Owner-Operator', 'Industrial'), ('Driftwood Capital', 'Owner-Operator', 'Hospitality'), ('Breakthrough Properties', 'Developer', 'Office'),
 ('CEDARst Companies', 'Developer', 'Multifamily'), ('Davlyn Investments', '', ''), ('Killian Pacific', 'Developer', ''),
 ('Kilroy Realty', 'Public REIT', 'Office'), ('Hines', 'Fund Manager / PE; Developer', ''), ('Holland Partner Group', 'Developer', 'Multifamily'),
 ('Liberty National', '', ''), ('Rockwood Capital', 'Fund Manager / PE', ''), ('Space Investment Partners', '', 'Retail'),
 ('Bell Partners', 'Owner-Operator', 'Multifamily'), ('Camden Property Trust', 'Public REIT', 'Multifamily'), ('Equity Residential', 'Public REIT', 'Multifamily'),
 ('Brookfield Properties', 'Owner-Operator', ''), ('Bridgeway Real Estate Partners', '', 'Office'), ('LBX Investments', '', 'Office'),
 ('Harbor Associates', '', 'Office; Industrial'), ('Azure Partners', '', 'Senior housing'), ('Akara Partners', 'Developer', 'Student housing'),
 ('DEVEN', 'Developer', 'Student housing'), ('Pillar Properties', 'Developer', 'Senior housing'), ('Spruce Capital', '', 'Multifamily'),
 ('Lowe', 'Developer; Owner-Operator', ''), ('Henderson Park', 'Fund Manager / PE', ''), ('Sterling Bay', 'Developer', 'Office'),
 ('Longfellow Real Estate Partners', 'Developer', 'Office'), ('Ares Management', 'Fund Manager / PE', ''), ('Blackstone', 'Fund Manager / PE', ''),
 ('Greystar', 'Owner-Operator; Developer', 'Multifamily'), ('Lincoln Property Company', 'Developer; Owner-Operator', ''),
 ('MIG Real Estate', 'Owner-Operator', ''), ('Gelt Venture Partners', 'Owner-Operator', 'Multifamily'), ('CareTrust REIT', 'Public REIT', 'Senior housing'),
 ('BKM Capital Partners', '', 'Industrial'), ('Rexford Industrial', 'Public REIT', 'Industrial'), ('Partners Capital', '', ''), ('Buchanan Street Partners', '', ''),
 ('Regent Properties', '', ''), ('Decron Properties', '', 'Multifamily'), ('DJM Capital Partners', '', 'Retail'), ('Kearny Real Estate', '', ''),
 ('BH Properties', '', ''), ('Westport Capital Partners', 'Fund Manager / PE', ''), ('Hill Properties', '', ''), ('Drawbridge Realty', '', 'Office'),
 ('DivcoWest', 'Fund Manager / PE', 'Office'), ('New York Life Real Estate Investors', 'Fund Manager / PE', ''), ('Sentinel Real Estate', 'Fund Manager / PE', 'Multifamily'),
 ('Juniper Ridge Partners', '', ''), ('Pacific Urban Investors', 'Owner-Operator', 'Multifamily'), ('Brasa Capital Management', 'Fund Manager / PE', ''),
 ('Waterton', 'Fund Manager / PE', 'Multifamily'), ('ViaWest Group', '', ''), ('JPI', 'Developer', 'Multifamily'), ('KBS', '', ''),
 ('Wood Investment Companies', '', ''), ('Standard Communities', '', 'Affordable housing'), ('Toll Brothers', 'Homebuilder', ''),
 ('Taylor Morrison', 'Homebuilder', ''), ('ZOM', 'Developer', 'Multifamily'), ('Thompson Thrift', 'Developer', 'Multifamily'),
 ('Scion Group', 'Owner-Operator', 'Student housing'), ('Woodfield Development', 'Developer', 'Multifamily'), ('NRP Group', 'Developer', 'Multifamily'),
 ('Highpointe Communities', 'Developer', ''), ('Inland Private Capital', 'Non-traded REIT / DST', ''), ('Link Logistics', 'Owner-Operator', 'Industrial'),
 ('EQT Real Estate', 'Fund Manager / PE', 'Industrial'), ('GID Industrial', 'Owner-Operator', 'Industrial'), ('Alterra IOS', '', 'Industrial'),
 ('Ensign Group', '', 'Senior housing'), ('Simon Property Group', 'Public REIT', 'Retail'), ('Unibail-Rodamco-Westfield', 'Public REIT', 'Retail'),
 ('Washington Prime Group', 'Public REIT', 'Retail'), ('Kimco Realty', 'Public REIT', 'Retail'), ('ROIC', 'Public REIT', 'Retail'), ('Steerpoint Capital', '', 'Retail'),
 ('Storm Properties', '', ''), ('Milan Capital Management', '', 'Multifamily'), ('Miramar Capital', '', ''), ('Barker Pacific Group', '', 'Office'),
 ('Eagle Partners', '', ''), ('Pacific Development Partners', '', ''), ('LBA Logistics', 'Developer', 'Industrial'), ('CapRock Partners', 'Developer', 'Industrial'),
 ('Community Preservation Partners', '', 'Affordable housing'), ('USA Properties Fund', 'Developer', 'Affordable housing'), ('DPI Retail', '', 'Retail'),
 ('Hampstead Companies', 'Developer', ''), ('Chesnut Properties', '', ''), ('Universe Holdings', '', 'Multifamily'), ('Monarch Senior Living', '', 'Senior housing'),
 ('Senior Resource Group', '', 'Senior housing'), ('Steve Hermann Hotels', '', 'Hospitality'), ('Meriwether', '', ''), ('TPG Real Estate', 'Fund Manager / PE', ''),
 ('KKR', 'Fund Manager / PE', ''), ('Bain Capital', 'Fund Manager / PE', ''), ('Angelo Gordon', 'Fund Manager / PE', ''), ('CenterSquare', 'Fund Manager / PE', ''),
 ('Cardinal Group', '', 'Student housing'), ('Denholtz Properties', '', 'Industrial'), ('Peregrine Realty Partners', '', ''), ('Preiss Company', '', 'Student housing'),
 ('Orion Real Estate', '', ''), ('Elevate Development', 'Developer', ''), ('Freehill Development', 'Developer', ''), ('Cavalier Investments', '', ''),
 ('Belvoir Real Estate', '', ''), ('Crow Holdings', 'Developer', ''),
 ('Olympus Property', 'Owner-Operator', 'Multifamily'), ('UTEX Storage Partners', '', 'Self-storage'), ('Ryan Companies', 'Developer', ''),
 ('Northwestern Mutual', '', ''), ('Baldwin and Sons', 'Developer', ''), ('Barings', 'Fund Manager / PE', ''), ('Gemdale USA', '', ''),
 ('GPI Companies', '', 'Multifamily'), ('FPA Multifamily', 'Owner-Operator', 'Multifamily'), ('Montana Avenue Capital Partners', '', ''),
 ('Kennedy-Wilson', '', ''), ('Stratus Development Partners', 'Developer', ''), ('Westport Properties', '', ''), ('Boardwalk Investments Group', '', ''),
 ('Bendetti', '', ''), ('BLT Enterprises', '', ''), ('GreenLight Equity Group', '', ''), ('Lincoln Avenue Communities', '', 'Affordable housing'),
 ('Preservation Equity Fund Advisors', '', 'Affordable housing'), ('Azul Hospitality Group', '', 'Hospitality'), ('Atlas Management Group', '', 'Multifamily'),
]
SKIPWORDS = {'KBS': r'\bKBS\b', 'RPG': r'\bRPG\b', 'Lowe': r'\bLowe\b(?! ?\'?s)', 'KKR': r'\bKKR\b', 'JPI': r'\bJPI\b', 'ZOM': r'\bZOM\b', 'ROIC': r'\bROIC\b',
             'DEVEN': r'\bDEVEN\b', 'Virtus': r'\bVirtus\b', 'Hines': r'\bHines\b'}


def nm_rx(name, aliases=''):
    alts = [name] + [a.strip() for a in aliases.split(';') if a.strip()]
    if name in SKIPWORDS: return re.compile(SKIPWORDS[name])
    short = re.sub(r'\s+(Companies|Company|Group|Partners|Properties|Inc\.?|Corp\.?|Corporation|LLC|Trust)$', '', name)
    if short != name and len(short.split()) >= 2: alts.append(short)
    alts.append(name.replace('Companies', 'Cos.').replace('Company', 'Co.'))
    return re.compile(r'\b(' + '|'.join(re.escape(a) for a in sorted(set(alts), key=len, reverse=True)) + r')\b')


def hq_refs(rx, kh):
    based, other = [], []
    for p in ALLP:
        t = p['title'] + ' . ' + (p.get('text') or '')
        if not rx.search(t): continue
        if re.search(r'(' + '|'.join(re.escape(c) for c in SDC) + r')(, Calif\.)?-based[\w ,.]{0,40}?' + rx.pattern, t) or \
           re.search(rx.pattern + r'[^.]{0,60}\b(based|headquartered) in (' + '|'.join(re.escape(c) for c in SDC) + ')', t):
            based.append(p['url'])
        elif PLACE.search(p['title']) and not TEXAS.search(p['title']) and rx.search(p['title']):
            other.append(p['url'])
    return based, other


def port_refs(rx):
    out = []
    for p in MET + [dict(url=r['url'], title=r['title']) for r in REG]:
        if rx.search(p['title']) and not TEXAS.search(p['title']):
            m = PLACE.search(p['title'])
            if m: out.append((p['url'], m.group(1)))
    return out


def run():
    firms = hcg.load('firms'); n = skipped = 0
    for name, city, bm, ac, notes, ex in HQ:
        ex = dict(ex); kh = ex.pop('kh', 0); rx = nm_rx(name, ex.get('aliases', ''))
        based, other = hq_refs(rx, kh)
        urls = based + other
        if not based and not (kh and other): print('NO EVIDENCE (HQ)', name); skipped += 1; continue
        rec = dict(firm_name=name, metro='SD', presence='HQ', hq_city=city, hq_state='CA', business_model=bm, asset_classes=ac,
                   source_url=urls[0], other_sources='; '.join(urls[1:6]), found_by=FB,
                   notes='SD REB/Registry: ' + notes + (' HQ city from context, not stated in a post: confirm on firm site.' if kh else ''), **ex)
        r = hcg.upsert_firm(rec, firms, quiet=True); n += 1
        if True:
            if r and kh and r.get('verification') != 'Verified': r['verification'] = 'Partial'
    for name, city in EXISTING_HQ:
        f = hcg.find_firm(firms, {'firm_name': name})
        if not f: print('MISSING existing', name); continue
        based, other = hq_refs(nm_rx(name, f.get('aliases') or ''), 0)
        rec = dict(firm_name=name, metro='SD', presence='HQ', found_by=FB, notes=f'SD: {city} HQ (first created by another metro build).')
        if based + other: rec['other_sources'] = '; '.join((based + other)[:5])
        hcg.upsert_firm(rec, firms, quiet=True); n += 1
    p_new = p_ex = 0
    for name, bm, ac in PORT:
        f = hcg.find_firm(firms, {'firm_name': name})
        rx = nm_rx(name, (f or {}).get('aliases') or '')
        refs = port_refs(rx)
        if not refs: print('NO SD DEAL (PORT)', name); skipped += 1; continue
        if f and hcg.presence(f, 'SD') in ('HQ', 'Office'): continue
        locs = '; '.join(sorted({c for _, c in refs}))
        c0 = refs[0][1]
        reg = hcg.city_region(c0, 'SD') or (hcg.METROS['SD']['region_unconfirmed'] if c0 == 'San Diego' else hcg.METROS['SD']['region_default'])
        rec = dict(firm_name=name, metro='SD', presence='Portfolio only', locations=locs, region=reg, found_by=FB,
                   notes=f'SD REB/Registry: SD County asset(s) in {locs}.')
        if f:
            rec['other_sources'] = '; '.join(u for u, _ in refs[:5]); p_ex += 1
        else:
            rec.update(business_model=bm, asset_classes=ac, source_url=refs[0][0], other_sources='; '.join(u for u, _ in refs[1:5])); p_new += 1
        hcg.upsert_firm(rec, firms, quiet=True)
    hcg.save('firms', firms); print('HQ upserted', n, '| portfolio new', p_new, 'existing', p_ex, '| skipped', skipped)


if __name__ == '__main__':
    run()
