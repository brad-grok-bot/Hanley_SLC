#!/usr/bin/env python3
"""LA County (LAC) build, step 4 (local module): firms and HQ fixes from local business press.
Sources: Los Angeles Business Journal real estate category (labusinessjournal.com, WP category 36) and Long Beach Business Journal
real estate (lbbusinessjournal.com, category 10870), pulled with scripts/pipeline/wp_headlines.py into work/LAC/wp_labj.json and
wp_lbbj.json. LABJ is paywalled: evidence is the public headline + excerpt only (as stored in the work file); nothing behind the wall.
Rows cite posts by a unique title/excerpt substring ('lbbj:' prefix = LBBJ), resolved to the article URL at run time.

Also: county check of 'Westlake Village' mailing addresses with the US Census geocoder (geocoding.geo.census.gov). Townsgate Rd
addresses are in Thousand Oaks, Ventura County -> those firms are outside the LAC scope and lose LAC HQ (kept in db, no metro).

Excluded on review: owner-users (Netflix/Radford, Capital Group/333 S Hope, Cedars-Sinai, Mattel, Erewhon, UCLA Health, MSI),
brokers (Marcus & Millichap, Newmark, Lee & Associates, The Agency, Serhant, Stream, Gantry, Surmount = net-lease brokerage
roll-up), contractors/architects (Tutor Perini, Matt Construction, JTM, KTGY, Nadel, Abramson, C.W. Driver), nonprofits
(Weingart, EAH, Bridge Housing, Community HousingWorks), individuals without a named firm (Leo Pustilnikov, Mateen brothers,
Schrager/Scheetz, Steve Wynn), sellers exiting with no other LA holding (Camden, Harbert South Bay, Tishman Speyer, DJM,
West Hive, Heitman/Invesco/ETHOS portfolio sale), deals before 2024-12-16 with no other LA asset (Strategic Value Partners),
LTC Properties (3011 Townsgate Rd = Thousand Oaks, Ventura County)."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
W = os.path.join(ROOT, 'work', 'LAC')
LABJ = json.load(open(os.path.join(W, 'wp_labj.json')))
LBBJ = json.load(open(os.path.join(W, 'wp_lbbj.json')))
FB = 'LABJ-LAC'
KH = ' HQ city from prior knowledge, not the post: confirm on firm site.'
CENSUS = 'https://geocoding.geo.census.gov/geocoder/geographies/onelineaddress?benchmark=Public_AR_Current&vintage=Current_Current&layers=Counties&format=json&address='


def url(key):
    src, k = (LBBJ, key[5:]) if key.startswith('lbbj:') else (LABJ, key)
    hits = [o for o in src if k in o['title'] + ' ' + o['excerpt']]
    if len(hits) != 1: raise SystemExit(f'cite {key!r}: {len(hits)} matches')
    return hits[0]['url']


# (name, presence, hq_city, business_model, asset_classes, [cites], notes, extra)
NEW = [
 ('Eagle Partners', 'HQ', 'El Segundo', 'Owner-Operator', 'Affordable housing; Multifamily', ['Eagle Partners Acquires'],
  "Randy Friend's affordable housing venture (about one year old); La Verne 208u $71M with nonprofit partners (2026-12).", {}),
 ('K3 Holdings', 'HQ', 'Beverly Hills', 'Owner-Operator', 'Multifamily', ['K3 Seeks Refi'],
  'Founded 2016 by Nathan and Michael Kadisha; 410u Koreatown/Highland Park portfolio; refinancing $84M MF1 loan (2026-11).', {}),
 ('Regent Properties', 'HQ', 'Los Angeles', 'Developer; Owner-Operator', 'Multifamily; For-sale residential; Mixed-use', ['Regent Plans 303'],
  'HQ in Sawtelle (and Dallas); 303 homes on 19-acre Valley Village site, plans filed 2026-09.', {'region': 'Westside'}),
 ('MDNI Group', 'HQ', 'Sherman Oaks', 'Owner-Operator', 'Multifamily', ['MDNI Wins'],
  'Bought 901 Ocean Ave Santa Monica 28u for $26M at foreclosure auction (2026-08).', {}),
 ('Arselle Investments', 'HQ', 'Los Angeles', 'Fund Manager / PE', 'Multifamily', ['Firms Pair Up to Start Acquisition'],
  'Sawtelle-based platform founded 2025; Amonte Living JV with Amoroso Cos. to buy up to $500M of western US multifamily (2026-02).', {'region': 'Westside'}),
 ('Ascent Developer Solutions', 'HQ', 'Encino', 'Lender / Debt Fund', 'RE debt; Manufactured housing', ['Ascent Enters'],
  'Encino RE lender founded 2024; expanding into manufactured housing communities; hired EVP of CRE strategies (2025-10).', {}),
 ('Praxis Development Group', 'HQ', 'Los Angeles', 'Developer', 'Multifamily; Mixed-use; Office; Retail', ['Kacy Keys founded Praxis'],
  'Mid-City-based; founded 2019 by Kacy Keys; JV-with-landowner model (1601 Vine, The Vermont, The Clark).', {}),
 ('Visionary Developments', 'HQ', 'Los Angeles', 'Developer', 'Affordable housing', ['Visionary Developments Lands'],
  'Echo Park-based; $46.6M construction financing for first affordable project, The Court Residences (2025-09).', {}),
 ('Tova Capital', 'HQ', 'Los Angeles', 'Owner-Operator; Developer', 'Retail', ['Tova Capital Buys Retail', 'lbbj:Tova Capital acquires'],
  'Westwood-based; Santa Monica retail $5.5M with Shopton Capital (2025); Central Long Beach 34,500 SF retail (2023).', {'region': 'Westside'}),
 ('Logos Faith Development', 'HQ', 'Los Angeles', 'Developer', 'Affordable housing', ['Logos Faith Nabs', 'Logos Faith Breaks Ground', 'Logos Pairs'],
  'Westchester-based; affordable housing on church land; $11M capital raise, $180M balance sheet (2025-06); ~$107M construction facility (2025-10).', {'region': 'Westside'}),
 ('Optimus Properties', 'HQ', 'Los Angeles', 'Owner-Operator', 'Retail', ['Property Scores $22M'],
  'Century City-based; $21.5M financing on Juanita Tate Marketplace, Florence (2025-05).', {'region': 'Westside'}),
 ('Mushmel Properties', 'HQ', 'Sherman Oaks', 'Owner-Operator', 'Retail', ['DTLA Ralphs Building'],
  'Bought Ralphs-anchored retail at Market Lofts DTLA for $20.9M (2025-05).', {}),
 ('Palisade Group', 'HQ', 'Los Angeles', 'Fund Manager / PE', 'Office', ['223,000-Square-Foot Calabasas'],
  'Century City-based RE investment manager; Calabasas 223k SF office $69.4M with Cross Ocean Partners (2025-02).', {'region': 'Westside'}),
 ('Canyon Partners Real Estate', 'HQ', 'Los Angeles', 'Lender / Debt Fund; Fund Manager / PE', 'RE debt; Multifamily', ['Canyon To Refinance'],
  'Bridge loans $41M SaltAire Torrance 132u and $38M Artisan Oaks Santa Clarita 160u (2025-06).', {'kh': 1}),
 ('East End Studios', 'Portfolio only', '', 'Developer; Owner-Operator', 'Office', ['East End Bets', 'East End Studios Gets'],
  'Studio campus developer: first ground-up studio in Glendale (2024), DTLA Mission Campus ~$230M with $130M construction loan (2024-07), three campuses underway.', {}),
 ('The Max Collaborative', 'Portfolio only', '', 'Developer', 'Multifamily; Affordable housing', ['Multifamily Units Open'],
  'Co-developer with The Pinyon Group of A34, 468u Lincoln Heights (opened 2025-07).', {}),
 ('J.P. Morgan Asset Management', 'Portfolio only', 'New York', 'Fund Manager / PE; Institutional Investor', 'Industrial', ['J.P. Morgan Pays'],
  "Bought two Santa Fe Springs warehouses from Prudential for $176.5M, the county's largest industrial sale of 2026 (2026-10).", {'hq_state': 'NY'}),
 ('Welltower', 'Portfolio only', '', 'Public REIT', 'Senior housing', ['Welltower Pays'],
  'Bought Harbert South Bay 339u Warner Center assisted living, 6233 N. Variel Ave., $230.3M (2026-09).', {}),
 ('Phillips Edison & Co.', 'Portfolio only', '', 'Public REIT', 'Retail', ['Retail Center in San Gabriel Valley'],
  'Bought Shops at Plaza West Covina ~$26M (2026-03).', {}),
 ('Ashkenazy Acquisition Corp.', 'Portfolio only', 'New York', 'Owner-Operator', 'Retail', ['Ashkenazy Buys Neiman', 'Cedars Seizes'],
  'Bought Neiman Marcus site, Beverly Hills Golden Triangle (2026-01); sold Beverly Connection to Cedars-Sinai ~$270M (2026-03).', {'hq_state': 'NY'}),
 ('The Bascom Group', 'Portfolio only', 'Irvine', 'Fund Manager / PE', 'Multifamily', ['Apartment Complex Sells for $127', 'PE Firm Sells Apartments'],
  'Bought Highridge Apartments, Rancho Palos Verdes 257u $127M (2025-03); sold The Square, Downey 112u $37.6M (2025-10).', {}),
 ('Baranof Holdings', 'Portfolio only', 'Dallas', 'Developer', 'Self-storage', ['Industrial Land Sells For $28'],
  'Bought 1.29-acre Hollywood site for $28M for self-storage development (2025-04).', {'hq_state': 'TX'}),
 ('Corinthia Group', 'Portfolio only', '', 'Owner-Operator', 'Hospitality', ['Corinthia Group Buys'],
  'Malta-based hotel owner/investor; with Action Real Estate (Kuwait) bought Maison 140 and Mosaic Hotel, Beverly Hills (2025-04).', {}),
 ('Cross Ocean Partners', 'Portfolio only', '', 'Fund Manager / PE', 'Office', ['223,000-Square-Foot Calabasas'],
  'Connecticut-based; Calabasas 223k SF office $69.4M with Palisade Group (2025-02).', {}),
 ('KPC Development Co.', 'Portfolio only', '', 'Developer', 'Hospitality; Mixed-use', ['Kali Hotel Tops Out', 'KPC Seeks Hotel'],
  'Kali Chaudhuri; $300M Kali Hotel Inglewood (Hollywood Park), opening 2026; completing Oceanwide Plaza DTLA with Lendlease (2026).', {}),
 ('Vivmark Residential', 'Portfolio only', '', 'Owner-Operator', 'Multifamily', ["Vivmark"],
  'Described as a REIT and "mega-landlord"; AVA Burbank 747u valued at $241.4M in an Aug 2026 deed.', {}),
 ('Millennium Partners', 'Portfolio only', 'New York', 'Developer', 'Multifamily; Mixed-use', ['Millennium Partners Los Angeles'],
  'Millennium Partners Los Angeles, the Hollywood arm of the NY developer; 34-story The Eastern, Beverly Hills, application (2025-03). Office check pending.', {'hq_state': 'NY'}),
 ('Stotan Industrial', 'Office', 'Chicago', 'Developer; Fund Manager / PE', 'Industrial', ['Stotan Opens'],
  'Opened an El Segundo office, its entry into the LA market (2024-08). Confirm staffed office on firm site.', {'hq_state': 'IL', 'locations': 'El Segundo'}),
]

# existing firms: (name, cites, fields)  -- fields may set hq_city (with _override), presence, region, notes
FIX = [
 ('Dunleer', ['Dunleer Buys'], dict(hq_city='Beverly Hills', notes='LABJ: Beverly Hills-based MF/industrial investor-developer; Van Nuys industrial $10.6M (2026-04).')),
 ('MJW Investments', ['MJW Debuts'], dict(region='Westside', notes='LABJ: Sawtelle-based, $1.5B AUM; launching first fund, $75M-$100M target, student housing (2026-06).')),
 ('Dedeaux Properties', ['Q+A: Dedeaux', 'Dedeaux Properties Looks'], dict(presence='HQ', hq_city='Santa Monica', hq_state='CA', notes='LABJ: Santa Monica-based industrial developer; $1.3B AUM, 14M+ SF (2025).')),
 ('Concord Capital Partners', ['Concord Capital Lands'], dict(presence='HQ', hq_city='Beverly Hills', hq_state='CA', notes='LABJ: Beverly Hills-based; five Koreatown/Hollywood MF for $79M, first LA deals since refocusing on SoCal (2025-08).')),
 ('Alta West Partners', ['Torrance Asset Sells'], dict(presence='HQ', hq_city='Los Angeles', hq_state='CA', region='Westside', notes='LABJ: Century City-based; Torrance 83k SF flex R&D $21.4M JV with Glendon Capital and A2 Capital (2025-03).')),
 ('GPI Companies', ['Westside Pavilion Complex'], dict(presence='HQ', hq_city='Los Angeles', hq_state='CA', region='Westside', notes='LABJ: Brentwood-based; Overland & Ayres 201u completes $350M Westside Pavilion redevelopment (2025-09).')),
 ('Benedict Canyon Equity', ['West Hollywood Assets Sell'], dict(notes='LABJ: Century City-based MF investor; two West Hollywood buildings 72u ~$30M (2026-11).')),
 ('Lincoln Property Company', ['Developers Score $132.7', 'Playa Vista Campus Sells'], dict(presence='Portfolio only', locations='Culver City; Playa Vista', notes='LABJ: $132.7M construction loan for Culver City MF with McCourt Partners (2026-10); The Bluffs Playa Vista ~$188M with SVP (2024-11). Office check pending.')),
 ('Brixton Capital', ['Brixton Picks Up'], dict(presence='Portfolio only', locations='Whittier', notes='LABJ: The Quad at Whittier 315k SF retail $100M (2026-01).')),
 ('The Pinyon Group', ['Multifamily Units Open'], dict(notes='LABJ: A34, 468u Lincoln Heights with The Max Collaborative (2025-07).')),
 ('Universe Holdings', ['Firms Sell Two Valley-Area'], dict(notes='LABJ: Park Encino 52u $28M (2026-06).')),
 ('Landmark Properties', ['Student Housing Assets Near USC', 'Landmark Plans 84'], dict(notes='LABJ: USC student housing ~$100M (2025-05); 84u Westwood Village plan (2024-11).')),
 ('Raintree Partners', ['Alhambra Complex'], dict(notes='LABJ: Dana Point-based; Woodside Terrace Alhambra 85u $26.3M (2025-01).')),
 ('Redwood West', ['Pike Sells for $50'], dict(notes='LABJ: Orange County-based; The Pike Long Beach $50M with Panattoni (2026-07).')),
 ('Panattoni Development', ['Pike Sells for $50'], dict(presence='Portfolio only', notes='LABJ: The Pike Long Beach $50M with Redwood West (2026-07).')),
 ('Hankey Investment Co.', ['Sunset Media Sold'], dict(notes='LABJ: Sunset Media Center Echo Park 22-story office $61M from Kilroy, JV with Barker Pacific (2026-01).')),
 ('Barker Pacific Group', ['Sunset Media Sold'], dict(notes='LABJ: Sunset Media Center $61M JV with Hankey Investment Co. (2026-01).')),
 ('Kilroy Realty', ['Kilroy Realty Acquires Maple'], dict(notes='LABJ: bought Maple Plaza Beverly Hills $205M (2025-09); sold Sunset Media Center $61M (2026-01).')),
 ('Decron Properties', ['Decron Pays $114M', 'Decron Lands Financing'], dict(notes='LABJ: Miracle Mile complex $114M, first hometown MF buy in two years (2026-09); River Ranch Simi Valley 398u ~$83M financing (2026-03).')),
 ('Anderson Real Estate', ['Anderson Lands $550'], dict(notes='LABJ: $550M CMBS refi of Anderson Towers, 1800/1900 Avenue of the Stars, Century City; family-owned (2026-10).')),
 ('Tryperion Holdings', ['Tryperion Refinances'], dict(notes='LABJ: Beverly Hills-based; $131M refi of Indianapolis campus with Interamar (2026-12).')),
 ('Hackman Capital Partners', ['Hackman Capital Sells a Culver', 'Hackman Loses Culver'], dict(notes='LABJ: lost ex-Sony Pictures Animation campus Culver City (2026-09); sold Culver City flex building $30M to tenant (2026-12).')),
 ('Kennedy-Wilson', ['Kennedy Wilson Makes', 'Pair Team Up'], dict(notes='LABJ: Beverly Hills-based, $37B firm; Carraway NY 421u $237M (2026-07); 4,000+ unit affordable/conversion program with Jamison (2026-09).')),
 ('Gortikov Capital', ['399 Apartment Units'], dict(notes='LABJ: Santa Monica-based; Samo Collection 399u affordable, 11 buildings, $120M (2024-10).')),
 ('Bolour Associates', ['61-Unit Development', 'Apartment Project Gets Entitlements'], dict(notes='LABJ: Beverly Hills-based; 61u East Hollywood and 86u Echo Park developments (2024).')),
 ('North Palisade Partners', ['North Palisade Expands'], dict(notes='LABJ: Downtown-based; $400M self-storage platform over 36 months (2024-09).')),
 ('Stockdale Capital Partners', ['Stockdale Capital Scales'], dict(region='Westside', notes='LABJ: Westwood-based; senior hires, upcoming fund, AI integration (2026-05).')),
 ('Thrive Living', ['Costco Apartment'], dict(notes='LABJ: 800u mixed-use with ground-floor Costco, Baldwin Hills, groundbreaking (2024-09).')),
 ('SoLa Impact', ['SoLa Impact Lands'], dict(notes='LABJ: $105M bond financing backed by 14 affordable apartment properties (2026-07).')),
]

# kh firms whose HQ the LABJ excerpt states: drop the kh flag, keep city, note the confirmation (and region where it differs)
CONFIRM = [
 ('Jamison Properties', ['Jamison Starts'], 'Koreatown-based Jamison Properties LP', None),
 ('Jamison Services', ['Power Play: Five Women'], 'Koreatown-based multifamily developer Jamison Properties LP (family entity)', None),
 ('LaTerra Development', ['LaTerra Looks'], 'Marina del Rey-based LaTerra Development LLC', 'Westside'),
 ('Redcar Properties', ['Redcar Ltd. Wraps'], 'Santa Monica-based development firm Redcar Ltd.', None),
 ('Mesa West Capital', ['Hotel Lands $55'], 'Mesa West Capital, a mortgage lender based in Brentwood', 'Westside'),
 ('Reliable Properties', ['Last Parts of Barnsdall'], 'Carthay-based Reliable Properties', None),
 ('Cityview', ['Tony Cardoza'], 'Century City-based Cityview', 'Westside'),
]

# Westlake Village mailing addresses that geocode to Thousand Oaks, Ventura County (outside LAC scope)
VENTURA = [
 ('Artes Capital', '2829 Townsgate Road, Westlake Village, CA 91361'),
 ('Whitman Peterson', '3075 Townsgate Road, Westlake Village, CA 91361'),
]


def run():
    firms = hcg.load('firms'); byname = {f['firm_name']: f for f in firms}; n = 0
    for name, pres, city, bm, ac, cites, notes, ex in NEW:
        ex = dict(ex); kh = ex.pop('kh', 0); reg = ex.pop('region', None); st = ex.pop('hq_state', 'CA' if city else ''); loc = ex.pop('locations', None)
        urls = [url(c) for c in cites]
        rec = dict(firm_name=name, metro='LAC', presence=pres, hq_city=city, hq_state=st, business_model=bm, asset_classes=ac,
                   source_url=urls[0], other_sources='; '.join(urls[1:]), found_by=FB,
                   notes='LAC LABJ/LBBJ: ' + notes + (KH if kh else ''), **ex)
        if reg: rec['region'] = reg
        if pres == 'Portfolio only': rec['locations'] = loc or 'LA County'
        elif loc: rec['locations'] = loc
        r = hcg.upsert_firm(rec, firms, quiet=True); n += 1
        if r and kh and r.get('verification') != 'Verified': r['verification'] = 'Partial'
    for name, cites, fl in FIX:
        if name not in byname: raise SystemExit('FIX: no firm ' + name)
        fl = dict(fl); urls = [url(c) for c in cites]
        rec = dict(firm_name=name, metro='LAC', other_sources='; '.join(urls), found_by=FB, notes='LAC ' + fl.pop('notes'))
        if 'hq_city' in fl or 'presence' in fl: rec['_override'] = True
        if fl.get('presence') == 'Portfolio only' and 'locations' not in fl: fl['locations'] = 'LA County'
        rec.update(fl)
        r = hcg.upsert_firm(rec, firms, quiet=True)
        if 'hq_city' in fl:
            r['hq_metro'] = hcg.presence_metro(r.get('hq_city'), r.get('hq_state'))
            r['notes'] = r.get('notes', '').replace(KH, '')
    for name, cites, phrase, reg in CONFIRM:
        f = byname.get(name)
        if not f: raise SystemExit('CONFIRM: no firm ' + name)
        urls = [url(c) for c in cites]
        f['notes'] = f.get('notes', '').replace(KH, '') + f' | HQ confirmed by LABJ excerpt ("{phrase}").'
        f['other_sources'] = hcg.merge_list(f.get('other_sources'), '; '.join(urls)); f['found_by'] = hcg.merge_list(f.get('found_by'), FB)
        if reg: f['metros']['LAC']['region'] = reg
    for name, addr in VENTURA:
        f = byname.get(name)
        if not f: raise SystemExit('VENTURA: no firm ' + name)
        f['metros'].pop('LAC', None); f['hq_city'] = 'Thousand Oaks'; f['hq_state'] = 'CA'; f['hq_metro'] = ''
        f['other_sources'] = hcg.merge_list(f.get('other_sources'), CENSUS + addr.replace(' ', '+'))
        note = f'Moved out of LAC: {addr} geocodes to Thousand Oaks city, Ventura County (US Census geocoder); outside LA County scope.'
        if note not in f.get('notes', ''): f['notes'] = (f.get('notes', '') + ' | ' + note).strip(' |')
    hcg.save('firms', firms); print('new rows', n, '| fixes', len(FIX), '| confirmed', len(CONFIRM), '| moved out', len(VENTURA))


if __name__ == '__main__':
    run()
