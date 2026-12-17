#!/usr/bin/env python3
"""SD step 5c: SD offices and portfolio rows for firms already in the database, plus known SD operators confirmed on their own
sites, so the SD list stands on its own (2026-12-17).
Sources: scripts/pipeline/office_check.py SD --all (355 firm sites checked), the firms' own contact/office pages, and REB posts
(work/SD/reb_metro.json + reb_corpus.json) and Registry SoCal headlines (wp_registry.json), looked up at run time by title.
Only a street address listed as an office counts as Office; property addresses on portfolio pages give Portfolio only.
Not confirmed (left as gaps): Kilroy Realty and Alexandria SD office addresses (their sites list San Diego as a portfolio region
only); Greystar SD office (contact page lists no SD office); National CORE (contact page 404); Integral Communities and Bosa HQ
addresses (not read off the sites). Vista Investment Group's site footer shows 2251 San Diego Ave, Suite A-150, San Diego 92110,
which conflicts with its LA HQ in the database: kept as an SD Office and flagged in notes, HQ not changed.
Bot wall / robots, not read: hines.com, weidner.com, kayneanderson.com, extraspace.com, storm-properties.com, pacificlife.com,
wermerscompanies (robots AI-disallow), iqhq.com (robots AI-disallow). MJW Investments: its California office is Isla Vista
(Santa Barbara County), not SD."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
M = 'SD'; FB = 'LOCAL-SD'
W = os.path.join(ROOT, 'work', 'SD')
MET = json.load(open(os.path.join(W, 'reb_metro.json')))
MET += [p for p in json.load(open(os.path.join(W, 'reb_corpus.json'))) if p['url'] not in {m['url'] for m in MET}]
MET += [dict(url=r['url'], date=r['date'], title=r['title'], text=r['excerpt']) for r in json.load(open(os.path.join(W, 'wp_registry.json')))]

def reg(city, z=None):
    r = hcg.zip_region(z, M) if z else ''
    if not r and city and city.lower() == 'san diego': r = hcg.METROS[M]['region_unconfirmed']
    return r or hcg.city_region(city, M) or hcg.METROS[M]['region_default']

# Offices of existing firms: firm, SD city, ZIP, source page, note
OFF = [
 ('Lowe', 'Encinitas', '92024', 'https://www.lowe-re.com/contact-us', 'San Diego office, 843 2nd St, Suite C, Encinitas.'),
 ('NewMark Merrill Companies', 'Oceanside', '92057', 'https://www.newmarkmerrill.com/contact', 'NewMark Merrill South office, 427 College Blvd, Suite K, Oceanside.'),
 ('Rexford Industrial', 'San Diego', '92126', 'https://www.rexfordindustrial.com/contact', 'San Diego County office, 8930 Activity Rd, Suite H.'),
 ('Breakthrough Properties', 'San Diego', '92130', 'http://btprop.com', 'San Diego office, 10945 Vista Sorrento Pkwy, Suite 150.'),
 ('The Resmark Companies', 'San Diego', None, 'https://www.resmark.com', 'Resmark San Diego office (12396 World Trade Dr area, Rancho Bernardo).'),
 ('IDS Real Estate Group', 'San Diego', '92101', 'https://www.idsrealestate.com', 'San Diego office, 785 J Street.'),
 ('New Urban West', 'San Diego', '92127', 'https://www.newurbanwest.com/contact', 'San Diego office, 16935 W Bernardo Dr, Ste 145.'),
 ('LBA Logistics', 'Del Mar', '92014', 'https://lbalogistics.com/about', 'San Diego office, 221 15th St, Del Mar.'),
 ('Pendulum Property Partners', 'San Diego', '92106', 'https://www.pendulumpp.com/contact-us', 'San Diego office, 2495 Truxtun Rd, Suite 207.'),
 ('Interstate Equities Corporation', 'San Diego', '92122', 'https://www.interstateequities.com/contact', 'San Diego office, 4660 La Jolla Village Dr, Suite 222/223.'),
 ('Virtú Investments', 'Carlsbad', None, 'https://www.virtuinvestments.com', 'Site schema lists a Carlsbad, California office.'),
 ('Lincoln Property Company', 'San Diego', None, 'https://lpc.com/offices/san-diego/', 'Lincoln San Diego office page (address not listed on the page).'),
 ('Vista Investment Group', 'San Diego', '92110', 'https://www.vistainvestmentgroup.com/contact', 'Site footer: 2251 San Diego Ave, Suite A-150, San Diego 92110 (conflicts with LA HQ on file: check).'),
]
PORT = [  # firm, locations, source, note
 ('Leisure Care', 'Oceanside', 'https://www.leisurecare.com/locations', 'Fairwinds - Ivey Ranch senior community, 4490 Mesa Dr, Oceanside.'),
 ('BLT Enterprises', 'Carlsbad', 'https://www.blt-enterprises.com', 'Featured asset 5940 Darwin Ct, Carlsbad (R&D/manufacturing sale-leaseback).'),
 ('InSite Property Group', 'Spring Valley', 'https://www.insitepg.com', 'Site projects: 11902 Campo Rd, Spring Valley.'),
 ('William Warren Group', 'Carlsbad', 'https://www.williamwarren.com/locations', 'StorQuest Self Storage, 2500 Campbell Pl, Carlsbad.'),
 ('Shapell Properties', 'Carlsbad', 'https://www.shapell.com', 'Featured property Montecito at Carlsbad.'),
 ('Vanamor', 'San Diego', 'https://www.vanamor.com', 'Canyon Springs Townhomes, San Diego.'),
 ('Arnel & Affiliates', 'Carlsbad', 'https://arnel.com/contact', 'Palomar Forum Business Park, Carlsbad.'),
]
# Portfolio rows from REB posts: firm, title regex, locations, note
REBP = [
 ('Excelsior Partners', r'Carlsbad', 'Carlsbad', 'Seller of Carlsbad R&D/industrial building (2022).'),
 ('The Pinyon Group', r'Carlsbad', 'Carlsbad', 'Co-developer, Vintage at Marja Acres affordable senior housing, Carlsbad (2023-25).'),
 ('C3 Development', r'La Jolla', 'La Jolla', '26-unit apartment property in La Jolla, $13.5M loan modification (2025).'),
 ('Sukut Real Properties', r'San Diego', 'San Diego', 'Bought 5&52 Business Park, San Diego, 72,000 SF for $26.5M (2026).'),
 ('Alexandria Real Estate Equities', r'San Diego', 'San Diego', "Campus Point and Sorrento Valley life-science campuses, San Diego (REB 2026)."),
]
# New firms confirmed on their own sites: name, presence, hq_city, zip, site, business_model, asset_classes, note
NEW = [
 ('Protea Properties', 'HQ', 'La Jolla', '92037', 'https://www.proteaproperties.com/', 'Developer; Owner-Operator', 'Office; Mixed-use',
  'Site: full-service RE investment, development and management company headquartered in San Diego; 3262 Holiday Ct, Suite 100, La Jolla; Seaport San Diego redevelopment, La Jolla/UTC office.'),
 ('Hallmark Communities', 'HQ', 'Solana Beach', '92075', 'https://www.hallmarkcommunities.com/', 'Homebuilder', 'For-sale residential',
  'Site: San Diego new-home builder; 740 Lomas Santa Fe Dr, Unit 204, Solana Beach.'),
 ('CityMark Development', 'HQ', 'San Diego', '92101', 'https://www.citymarkdevelopment.com/', 'Developer; Owner-Operator', 'Multifamily; For-sale residential; Mixed-use',
  'Site: developer-builder since 2000, 1,500+ homes and 2,000+ condos; 1090 Island Ave, San Diego.'),
 ('Sea Breeze Properties', 'HQ', 'San Diego', '92130', 'https://www.seabreezeproperties.com/', 'Developer; Owner-Operator', 'Land / Master-planned; Mixed-use; Multifamily',
  'Site: San Diego RE development, investment and asset management firm; North City (San Marcos) 200-acre master plan; Carmel Valley office 5550 Carmel Mountain Rd, Suite 204.'),
 ('Evans Hotels', 'HQ', 'San Diego', '92109', 'https://www.evanshotels.com/', 'Owner-Operator', 'Hospitality',
  'Site: family-owned San Diego hotel owner-operator since 1953; 998 W Mission Bay Dr.'),
 ('Lankford & Associates', 'HQ', 'San Diego', '92101', 'https://www.lankfordandassociates.com/', 'Developer', 'Office; Mixed-use',
  'Site: development and construction management; Lane Field North, HighPointe Office; corporate office 1050 Park Blvd, San Diego.'),
 ('The Hampstead Companies', 'HQ', 'San Diego', '92101', 'https://www.hampstead.com/', 'Developer; Owner-Operator', 'Affordable housing; Multifamily',
  'Site: affordable housing development and preservation (LIHTC, bond, historic credits); 1350 Columbia St, Suite 802, San Diego.'),
 ('Integral Communities', 'Office', None, None, 'https://integralcommunities.com/', 'Developer', 'Land / Master-planned; For-sale residential',
  'Site: entitlement and master-planned developer (IL Housing Solutions JV with Lennar); San Diego Division 701 Palomar Airport Rd, Suite 150, Carlsbad 92011.'),
 ('Bosa Development', 'Office', None, None, 'https://bosadevelopment.com/', 'Developer', 'Multifamily; For-sale residential; Mixed-use',
  'Site: Bosa Development California, 121 West Market St, San Diego 92101 (Vancouver-area developer).'),
 ('The Broe Group', 'Portfolio only', None, None, 'https://broe.com/the-broe-group-enters-southern-california-as-part-of-billion-dollar-multifamily-initiative/',
  'Family Office; Owner-Operator', 'Multifamily', 'Colorado investment firm; Broe Real Estate Group bought 525 Olive, 204-unit 20-story Bankers Hill tower, San Diego (Oct 2026), first SoCal MF deal.'),
 ('BRIDGE Housing', 'Office', 'San Francisco', None, 'https://bridgehousing.com/contact/', 'Public / Nonprofit; Developer', 'Affordable housing',
  'Site contact page: San Francisco HQ (415); San Diego office 1588 Kettner Blvd, San Diego 92101.'),
]
NEW_LOC = {'The Broe Group': ('San Diego', '92101'), 'Integral Communities': ('Carlsbad', '92011'), 'Bosa Development': ('San Diego', '92101'), 'BRIDGE Housing': ('San Diego', '92101')}

firms = hcg.load('firms'); n = dict(off=0, port=0, rebp=0, new=0)
for name, city, z, url, note in OFF:
    if not hcg.find_firm(firms, {'firm_name': name}): print('MISSING', name); continue
    r = hcg.upsert_firm(dict(firm_name=name, metro=M, presence='Office', locations=city, _override=True, other_sources=url,
                             found_by=FB, notes='SD office (firm site): ' + note), firms, quiet=True)
    r['metros'][M]['region'] = reg(city, z); r['metros'][M]['local_team'] = 'Yes'; n['off'] += 1
for name, locs, url, note in PORT:
    f = hcg.find_firm(firms, {'firm_name': name})
    if not f: print('MISSING', name); continue
    if hcg.is_local(f, M): continue
    r = hcg.upsert_firm(dict(firm_name=name, metro=M, presence='Portfolio only', locations=locs, other_sources=url,
                             found_by=FB, notes='SD: ' + note), firms, quiet=True)
    r['metros'][M].setdefault('region', reg(locs)); n['port'] += 1
for name, rx, locs, note in REBP:
    f = hcg.find_firm(firms, {'firm_name': name})
    if not f: print('MISSING', name); continue
    key = re.escape(name.replace('The ', '').split(' Real Estate')[0].split(' Partners')[0][:14])
    hits = [p for p in MET if re.search(key, p['title'] + ' ' + p.get('text', '')[:1500], re.I) and re.search(rx, p['title'])]
    if not hits: print('NO POST', name); continue
    if hcg.is_local(f, M): continue
    r = hcg.upsert_firm(dict(firm_name=name, metro=M, presence='Portfolio only', locations=locs, other_sources=hits[0]['url'],
                             found_by=FB, notes='SD: ' + note), firms, quiet=True)
    r['metros'][M].setdefault('region', reg(locs)); n['rebp'] += 1
for name, pres, city, z, site, bm, ac, note in NEW:
    rec = dict(firm_name=name, metro=M, presence=pres, source_url=site, website=site, found_by=FB, business_model=bm,
               asset_classes=ac, notes=note, local_team='Yes' if pres != 'Portfolio only' else 'No', verification='Verified' if pres == 'HQ' else 'Partial')
    if city: rec.update(hq_city=city, hq_state='CA')
    if name in NEW_LOC: rec['locations'] = NEW_LOC[name][0]
    r = hcg.upsert_firm(rec, firms, quiet=True)
    if not r: continue
    d = r['metros'][M]
    if pres == 'HQ':
        r['hq_metro'] = M; d['hq_zip'] = z; d['region'] = reg(city, z)
    else:
        d['region'] = reg(*NEW_LOC[name])
    n['new'] += 1
hcg.save('firms', firms); print(n)
