#!/usr/bin/env python3
"""LA County (LAC) build, thin-area pass (Hanley, 2026-12-16: "run on all these thin areas to make a complete and robust LA list").
Areas: Gateway cities, Long Beach / Harbor, San Gabriel Valley east of Pasadena, Santa Clarita / Antelope Valley, interior SFV.

Sources used (all robots-checked; every firm cites a page opened here):
 - Firm sites (sitecheck: homepage + /contact + /about; address read off the page).
 - Long Beach Post + Long Beach Business Journal WordPress API (real estate + development categories, since 2024-06), full
   articles opened for named buyers/developers (free sites).
 - The Signal (signalscv.com) Business category (758 posts since 2024-06), deal articles opened.
 - LABJ public headline/excerpt already on disk (wp_labj.json); REB corpus already on disk.
 - SEC EDGAR Form D (issuer address and related-person entity names only).
 - The Real Deal (free article page), Visit Long Beach directory, Lodging Magazine tag page.
Skipped/blocked (logged in db/sources.json): avpress.com, hometownstation.com, scvnews.com, dailybreeze.com, ocbj.com (robots AI
 disallow); intracorphomes.com, faring.com (robots AI disallow on firm site); commercialsearch.com and cbre.com press release
 (bot wall). Pasadena Now and valley.labusinessjournal.com APIs returned almost nothing since 2024-06.
Already in db (enriched, not duplicated): Storm Properties (alias Storm Industries; site stormind.com adds self-storage/retail/
 multifamily). Not added (could not verify HQ or investor status on an opened page): Kam Sang Co. (Arcadia; site is a parked domain), Golden Springs
 Development (Diamond Bar), Serrano Development Group (sources disagree: Glendale / Pasadena / Santa Clarita), Royal Clark
 Development, Carson Companies (site rendered no text), Envision (Long Beach; name too generic, no site), Greenbridge Investment
 Partners (no address on site), Ironwood Income Fund (N. Hollywood Form D, $0 sold), Alhambra TR/GB Vista Form D cluster (manager
 not named), Golden City Plaza Capital, Synergy Investor Group (single small filings). Brokers (Mark Troughton RE, Stevenson RE
 Services, Peak Commercial), contractors (Alpha Construction), designers (Canyon Creative) and owner-users excluded.
Honest finding: Gateway, SGV-east, Santa Clarita/AV and interior SFV hold few institutional RE HQs; most capital in those areas is
 out-of-area owners, captured here as Portfolio only."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
FB = 'THIN-LAC'
REB = 'https://rebusinessonline.com/'
LBP = 'https://lbpost.com/news/'
SCV = 'https://signalscv.com/'
LABJ = 'https://labusinessjournal.com/'
EDGAR = 'https://www.sec.gov/Archives/edgar/data/'

# (name, presence, hq_city, hq_state, zip, business_model, asset_classes, source_url, other_sources, website, notes, verified, region_override)
NEW = [
 # --- South Bay, Long Beach & Gateway ---
 ('Watson Land Company', 'HQ', 'Carson', 'CA', '90745', 'Developer; Owner-Operator', 'Industrial',
  'https://www.watsonlandcompany.com/', '', 'https://www.watsonlandcompany.com/',
  'Site: 22010 Wilmington Ave, Carson; master-planned industrial centers (Watson Corporate Center, Dominguez Technology Center); building Legacy Bldg 205 (54,471 SF) in Carson; expanding into Central PA.', 1, ''),
 ('Storm Properties', 'HQ', 'Torrance', 'CA', '90502', 'Owner-Operator; Developer', 'Industrial; Self-storage; Retail; Multifamily',
  'https://www.stormind.com/', REB + 'storm-properties-buys-industrial-outdoor-storage-property-in-santa-ana-california-for-5-9m/', 'https://www.stormind.com/',
  'Site: Storm Industries / Storm Properties / Storm Investments, 970 W. 190th St, Torrance (since 1932). REB: Storm Properties, subsidiary of Torrance-based Storm Industries, bought Santa Ana IOS ($5.9M, 2025-05) and Escondido self-storage/retail ($10.5M, 2025-02).', 1, ''),
 ('Continental Development Corporation', 'HQ', 'El Segundo', 'CA', '90245', 'Developer; Owner-Operator', 'Office; Industrial',
  'https://www.continentaldevelopment.com/', REB + 'sonnenblick-eichner-co-secures-80m-refinancing-for-del-rey-office-campus-in-los-angeles/', 'https://www.continentaldevelopment.com/',
  'Site: 2041 Rosecrans Ave Ste 200, El Segundo (Continental Park). REB: JV with Mar Ventures, $80M refi of Del Rey creative office campus, 4800 Alla Rd (2026-04).', 1, ''),
 ('Paragon Commercial Group', 'HQ', 'El Segundo', 'CA', '90245', 'Owner-Operator; Developer', 'Retail',
  'https://www.paragoncommercialgroup.com/', REB + 'paragon-commercial-buys-46055-sf-retail-center-in-los-angeles/', 'https://www.paragoncommercialgroup.com/',
  'Site: 133 Penn St, El Segundo; retail investment/development. REB: bought 46,055 SF grocery-anchored center in Tujunga (2026-07); sold Washington Square, Petaluma, $67.5M (2025-02).', 1, ''),
 ('Overton Moore Properties', 'HQ', 'Torrance', 'CA', '90502', 'Developer; Fund Manager / PE', 'Industrial',
  'https://www.omprop.com/', '', 'https://www.omprop.com/',
  'Site: 19700 S. Vermont Ave Ste 101, Torrance; industrial developer/investor with acquisition criteria and partners.', 1, ''),
 ('Jerico Development', 'HQ', 'Los Angeles', 'CA', '90731', 'Developer; Owner-Operator', 'Retail; Mixed-use; Office',
  'https://www.jericodevelopment.com/', REB + 'partnership-receives-61-5m-in-refinancing-for-west-harbor-waterfront-project-in-los-angeles/', 'https://www.jericodevelopment.com/',
  'Site: 461 W 6th St Ste 300, San Pedro. REB: West Harbor waterfront (42 acres) with Ratkovich Co. and the Port of LA; $61.5M recap (2025-02).', 1, ''),
 ('Pacific6 Enterprises', 'HQ', 'Long Beach', 'CA', '90802', 'Owner-Operator; Developer', 'Hospitality; Multifamily; Mixed-use',
  'https://www.visitlongbeach.com/directory/pacific-6-enterprises/', LBP + 'place/real-estate/ocean-center-building-for-sale-long-beach-renovation', '',
  'Visit Long Beach: Long Beach-based partnership of six founders, 211 E Ocean Blvd Ste 550. LB Post: owns/renovated Ocean Center (offices to apartments, $50M reno), put up for sale 2025-07; The Breakers hotel (Fairmont). Own site rendered no text.', 0, ''),
 # --- San Gabriel Valley & East ---
 ('J.F. Shea Co.', 'HQ', 'Walnut', 'CA', '91789', 'Homebuilder; Developer; Owner-Operator', 'For-sale residential; Multifamily; Office',
  'https://www.jfshea.com/', '', 'https://www.jfshea.com/',
  'Site: J.F. Shea Family of Companies (Shea Homes, Shea Apartments, commercial RE, heavy construction), 655 Brea Canyon Rd, Walnut. Separate from Shea Properties (Aliso Viejo), which is its own entry.', 1, ''),
 ('Arteco Partners', 'HQ', 'Pomona', 'CA', '91766', 'Developer; Owner-Operator', 'Mixed-use; Retail',
  'https://www.artecopartners.com/', '', 'https://www.artecopartners.com/',
  'Site: 191 W 4th St, Pomona; adaptive-reuse/infill developer (Pomona Arts Colony, Fox Theater Pomona, Claremont Packing House, Emporia Arts District).', 1, ''),
 ('MHC Capital', 'HQ', 'West Covina', 'CA', '', 'Non-traded REIT / DST', 'Affordable housing',
  EDGAR + '2133537/000213353726000001/primary_doc.xml', EDGAR + '2128351/000212835126000001/primary_doc.xml', '',
  'Form D: sponsor (promoter) of MHC Affordable Housing DST IV ($60.1M offered, 2026-05) and DST V ($83.0M offered, 2026-04); issuer address West Covina. Site not found.', 0, ''),
 ('WT Realty Group', 'HQ', 'San Marino', 'CA', '', 'Syndicator', 'Diversified',
  EDGAR + '2139849/000121390026074129/primary_doc.xml', '', '',
  'Form D: WT Realty Group Inc., San Marino; two 2026 offerings, $11.3M sold (2026-06/07). Site not found.', 0, ''),
 ('Williams Capital Group', 'HQ', 'West Covina', 'CA', '', 'Syndicator', 'Diversified',
  EDGAR + '1715905/000171590526000001/primary_doc.xml', '', '',
  'Form D: Williams Capital Group, LLC, West Covina; commercial RE offering, $3.5M sold of $20M (filed 2025-06, amended 2026-07). Site not found.', 0, ''),
 ('IBIS Financial', 'HQ', 'Arcadia', 'CA', '', 'Fund Manager / PE', 'Diversified',
  EDGAR + '2065362/000206536226000001/primary_doc.xml', '', '',
  'Form D: IBIS Fund LLC, Arcadia, real estate fund, $300M offered (2025-05, amended 2026-02); promoter is founder/CEO of IBIS Financial Corporation. Site not found.', 0, ''),
 # --- San Fernando Valley & North County ---
 ('Williams Homes', 'HQ', 'Valencia', 'CA', '91355', 'Homebuilder', 'For-sale residential',
  'https://www.williamshomes.com/', '', 'https://www.williamshomes.com/',
  'Site: Corporate HQ 27413 Tourney Rd Ste 150, Valencia (Santa Clarita); offices in CA, ID, MT.', 1, ''),
 ('Montage Development', 'HQ', 'Calabasas', 'CA', '', 'Developer', 'For-sale residential',
  LABJ + 'special-reports/real-estate-quarterly-building-with-the-right-plan/', '', '',
  'LABJ (headline/excerpt): Genesis Builders, a JV of Century City-based Cityview and Calabasas-based Montage Development, rebuilding for fire survivors (2025-10). Site not found.', 0, ''),
 ('HSJ Properties', 'HQ', 'Encino', 'CA', '', 'Owner-Operator', 'Office; Medical office',
  LABJ + 'real-estate/life-sciences-asset-sells-for-11-million/', '', '',
  'LABJ (headline/excerpt): Encino-based HSJ Properties sold 1756 Cloverfield Blvd, Santa Monica (15,770 SF life-science), $11M, to Cypress Equity (2025-05). Site not found.', 0, ''),
 ('New Urban West', 'Office', '', '', '', 'Developer; Homebuilder', 'For-sale residential; Land / Master-planned; Multifamily',
  'https://www.newurbanwest.com/', SCV + '2025/07/county-oks-510-homes-west-of-the-old-road/', 'https://www.newurbanwest.com/',
  'Site lists offices at 2001 Wilshire Blvd Ste 401, Santa Monica; Irvine; San Diego (HQ not stated). Signal: Trails at Lyons Canyon, 510 homes approved by LA County (2025-07); also Sunridge (6,500+ homes) and MetroWalk (498 homes) in Santa Clarita.', 1, 'Westside'),
 # --- Portfolio only (out-of-area owners/developers active in the thin areas) ---
 ('Covington Group', 'Portfolio only', '', '', '', 'Developer', 'Industrial',
  'https://therealdeal.com/la/2026/04/14/commerce-center-lands-permits-for-8-million-square-feet/', '', '',
  'TRD: Antelope Valley Commerce Center, Palmdale (Sierra Hwy & Ave M), permits for up to 8M SF, buildout >$1.2B (2026-04); also owns a 70-acre industrial complex in Santa Clarita. HQ not stated; commercialsearch article blocked (bot wall).', 0, ''),
 ('Intracorp Homes', 'Portfolio only', '', '', '', 'Homebuilder', 'For-sale residential',
  SCV + '2026/03/developer-announces-grand-opening-of-119-home-sand-canyon-project/', '', '',
  'Signal: Pelona Hills at Sand Canyon, 119 single-family homes, Santa Clarita, grand opening 2026-03. Own site robots AI-disallow; HQ not stated on the page.', 0, ''),
 ('Intercontinental Real Estate Corporation', 'Portfolio only', '', '', '', 'Fund Manager / PE', 'Self-storage',
  SCV + '2025/09/local-self-storage-facility-sells-for-27m/', '', '',
  'Signal: JV with LaTerra Development bought EZ Access Self-Storage (784 units), Santa Clarita, $27M off-market (2025-09); rebranding as Public Storage. HQ not stated on the page.', 0, ''),
]
LOC = {'Covington Group': 'Palmdale; Santa Clarita', 'Intracorp Homes': 'Santa Clarita',
       'Intercontinental Real Estate Corporation': 'Santa Clarita', 'New Urban West': 'Santa Monica office'}

# Existing firms: corrections from pages opened in this pass
FIX = [
 # CenterCal: own site lists Costa Mesa (3200 Park Center Dr) and El Segundo (830 PCH) offices; LB Post calls it "CenterCal Properties of Costa Mesa".
 dict(firm_name='CenterCal Properties', metro='LAC', presence='Office', _override=True, hq_city='Costa Mesa', locations='El Segundo office',
      other_sources=LBP + 'place/real-estate/long-beach-towne-center-sold-in-143-million-deal',
      notes='LAC thin-area pass: HQ moved to Costa Mesa per own site (Costa Mesa + El Segundo offices) and LB Post; El Segundo office kept. Bought Long Beach Towne Center with DRA ($143M, 2025-08); owns 2nd & PCH, Long Beach.'),
 dict(firm_name='Redwood West', metro='LAC', hq_city='Newport Beach', other_sources=LBP + 'place/real-estate/the-pike-outlet-sale-investment-olimpics-sold',
      notes='LB Post: Newport Beach real estate company; venture with Panattoni bought The Pike Outlets, Long Beach, $50M (2026-06), plans $20M improvements.'),

 # 'LA city, area not confirmed' placement pass: firm sites rendered (robots-checked) and opened excerpts. Most of the 41 post no
 # street address; only these two could be resolved. The rest stay in that bucket rather than be guessed into a region.
 dict(firm_name='Redcar Properties', metro='LAC', hq_city='Santa Monica', _override=True,
      notes='LAC placement pass: HQ city set to Santa Monica from the LABJ excerpt already cited ("Santa Monica-based development firm Redcar Ltd.").'),
 dict(firm_name='Muinzer', metro='LAC', presence='Office', _override=True, hq_city='West Lafayette', hq_state='IN', locations='Los Angeles office',
      other_sources='https://muinzer.com/',
      notes='LAC placement pass: own site shows Muinzer Headquarters, West Lafayette, Indiana, "with offices in Los Angeles"; changed from HQ to Office.'),
]

# Signals from pages opened in this pass (firm, type, date, headline, amount, url). Form D raises for WT Realty Group, Williams
# Capital Group and IBIS Financial come from formd_signals.py via metros/LAC_formd_map.json; MHC Capital's are listed here because
# its Form D related persons are entities, not people, so it stays out of the map's --people pass. Deals REB already carries
# (Del Rey refi, Long Beach Towne Center, The Pike, Storm buys) come from reb_signals.py and are not repeated here.
SIG = [
 ('Paragon Commercial Group', 'Growth', '2026-07-29', 'Bought 46,055 SF grocery-anchored retail center in Tujunga', '', REB + 'paragon-commercial-buys-46055-sf-retail-center-in-los-angeles/'),
 ('Paragon Commercial Group', 'Exit / Sale', '2025-02-28', 'Sold Washington Square, Petaluma (215,506 SF) to Brixton Capital', '$67.5M', REB + 'brixton-capital-purchases-215506-sf-washington-square-shopping-center-in-petaluma-california/'),
 ('Jerico Development', 'Capital raise', '2025-02-17', '$61.5M recapitalization of West Harbor waterfront project, San Pedro (with Ratkovich Co.)', '$61.5M', REB + 'partnership-receives-61-5m-in-refinancing-for-west-harbor-waterfront-project-in-los-angeles/'),
 ('Pacific6 Enterprises', 'Exit / Sale', '2025-07-16', 'Put Ocean Center Building (downtown Long Beach, converted to apartments after $50M renovation) up for sale', '', LBP + 'place/real-estate/ocean-center-building-for-sale-long-beach-renovation'),
 ('MHC Capital', 'Capital raise', '2026-05-07', 'Form D: MHC Affordable Housing DST IV offering', '$60.1M offered', EDGAR + '2133537/000213353726000001/primary_doc.xml'),
 ('MHC Capital', 'Capital raise', '2026-04-09', 'Form D: MHC Affordable Housing DST V offering', '$83.0M offered', EDGAR + '2128351/000212835126000001/primary_doc.xml'),
 ('New Urban West', 'New project', '2025-07-30', 'LA County approved The Trails at Lyons Canyon, 510 homes, Santa Clarita Valley', '', SCV + '2025/07/county-oks-510-homes-west-of-the-old-road/'),
 ('Covington Group', 'New project', '2026-04-14', 'Antelope Valley Commerce Center, Palmdale: permits for up to 8M SF industrial, >$1.2B buildout', '>$1.2B', 'https://therealdeal.com/la/2026/04/14/commerce-center-lands-permits-for-8-million-square-feet/'),
 ('Intracorp Homes', 'New project', '2026-03-17', 'Grand opening of Pelona Hills at Sand Canyon, 119 homes, Santa Clarita', '', SCV + '2026/03/developer-announces-grand-opening-of-119-home-sand-canyon-project/'),
 ('Intercontinental Real Estate Corporation', 'Growth', '2025-09-19', 'Bought EZ Access Self-Storage, Santa Clarita (784 units), JV with LaTerra Development', '$27M', SCV + '2025/09/local-self-storage-facility-sells-for-27m/'),
 ('LaTerra Development', 'Growth', '2025-09-19', 'JV with Intercontinental bought EZ Access Self-Storage, Santa Clarita (784 units)', '$27M', SCV + '2025/09/local-self-storage-facility-sells-for-27m/'),
 ('JPI', 'New project', '2026-02-03', 'Broke ground on Portico, 272 units at former City Place, downtown Long Beach (first of ~900 units)', '$150M', LBP + 'place/real-estate/portico-construction-long-beach-boulevard-fourt-city-place'),
 ('Linc Housing', 'New project', '2026-05-28', 'Broke ground on 73-unit affordable project in East Long Beach', '', LBP + 'business/development/affordable-housing-project-breaks-ground-lawsuit'),
]


def run():
    firms = hcg.load('firms'); sig = hcg.load('signals'); n = 0
    for name, pres, city, st, z, bm, ac, src, oth, web, notes, ver, reg in NEW:
        rec = dict(firm_name=name, metro='LAC', presence=pres, hq_city=city, hq_state=st, business_model=bm, asset_classes=ac,
                   source_url=src, other_sources=oth, website=web, found_by=FB, notes='LAC: ' + notes)
        if pres == 'Office': rec['locations'] = LOC.get(name, 'LA County office')
        if pres == 'Portfolio only': rec['locations'] = LOC.get(name, 'LA County')
        r = hcg.upsert_firm(rec, firms, quiet=True); n += 1
        m = r['metros']['LAC']
        if z: m['hq_zip'] = z
        region = reg or (hcg.zip_region(z, 'LAC') if z else '') or (hcg.city_region(city, 'LAC') if pres == 'HQ' else '')
        if region and pres != 'Portfolio only': m['region'] = region
        r['verification'] = 'Verified' if ver else 'Partial'
    for rec in FIX: hcg.upsert_firm(dict(rec, found_by=FB), firms, quiet=True)
    by = {f['firm_name']: f for f in firms}
    cc = by['CenterCal Properties']['metros']['LAC']
    by['Redcar Properties']['metros']['LAC']['region'] = 'Westside'
    by['Muinzer']['metros']['LAC']['region'] = 'LA city, area not confirmed'  # LA office, no street address on site
    cc.update(region='South Bay, Long Beach & Gateway', locations='El Segundo office'); cc.pop('hq_zip', None)
    for firm, typ, dt, head, amt, url in SIG:
        hcg.add_signal(dict(firm_id=by[firm]['firm_id'], signal_type=typ, date=dt, headline=head, amount=amt, source_url=url,
                            found_by=FB), sig, quiet=True)
    hcg.save('firms', firms); hcg.save('signals', sig)
    print('thin-area firms added/updated', n, '| signals', sum(1 for s in sig if s['found_by'] == FB))


if __name__ == '__main__':
    run()
