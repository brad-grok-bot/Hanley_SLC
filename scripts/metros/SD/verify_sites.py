#!/usr/bin/env python3
"""SD step 5b: official websites and HQ addresses for SD HQ firms (2026-12-17).
Candidates from scripts/pipeline/site_find.py SD (work/SD/site_candidates.json). Each reviewed by hand: the page had to carry the
firm's name and real estate content. City/ZIP only when read off the firm's own site; region then comes from the ZIP.
Rejected as a different business on the domain: gerrity.com (corrugated paper), aaa.com, pacifica.co (Spanish agency),
alpinecapital.co (Alpine Capital Ltd), murphy.com, nextspace.com, premier.com, rio.com, sudberry.com (needlework),
mountain-pacific.com (MPIA), chelsea.com, manchesterfinancial.com (a wealth-advisory firm; found on
people review, not Manchester Financial Group). Not used (page had no text to confirm the tie, JS-only): pathfinder-partners.co.
hearthstone.com is an advisory firm with no SD address shown: website not set."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
M = 'SD'
# firm -> (website, hq_city or None (keep), zip or None, address note)
WEB = {
 'Brixton Capital': ('https://www.brixtoncapital.com/', 'Solana Beach', '92075', '120 S Sierra Ave'),
 'Westcore': ('https://www.westcore.com/', 'San Diego', '92122', '4350 La Jolla Village Dr, Suite 900'),
 'Stos Partners': ('https://stospartners.com/', None, None, 'site header lists San Diego first'),
 'MG Properties': ('https://www.mgproperties.com/', 'San Diego', '92121', '10505 Sorrento Valley Rd, Suite 300'),
 'BioMed Realty': ('https://www.biomedrealty.com/', 'San Diego', '92121', '4570 Executive Dr, Suite 400'),
 'Fairfield Residential': ('https://www.fairfieldresidential.com/', 'San Diego', '92121', '5355 Mira Sorrento Pl, Suite 100'),
 'Sunroad Enterprises': ('https://www.sunroadenterprises.com/', 'San Diego', '92123', '8620 Spectrum Center Blvd, Suite 1100'),
 'Cisterra Development': ('https://www.cisterra.com/', 'San Diego', '92121', '4365 Executive Dr, Suite 900'),
 'SENTRE': ('https://www.sentre.com/', 'San Diego', '92101', '225 Broadway, Suite 2075'),
 'Tower 16 Capital Partners': ('https://www.tower-16.com/', None, None, ''),
 'Badiee Development': ('https://www.badieedevelopment.com/', 'La Jolla', '92037', '888 Prospect St, Suite 340'),
 'ConAm Group': ('https://www.conam.com/', None, None, ''),
 'Cardinal Industrial': ('https://www.cardinalindustrial.com/', 'Encinitas', '92007', '2611 S Coast Hwy 101, Ste 205, Cardiff-by-the-Sea'),
 'Interwest Capital Group': ('https://interwestcapital.com/', 'La Jolla', '92037', '4275 Executive Square, Suite 1020'),
 'Parallel Capital Partners': ('https://www.parallelcapitalpartners.com/', 'San Diego', '92121', '4105 Sorrento Valley Blvd'),
 'Realty Income': ('https://www.realtyincome.com/', 'San Diego', '92130', '11995 El Camino Real'),
 'Sunbelt Investment Holdings': ('https://www.sunbelt-investment.com/', 'San Diego', '92111', '8095 Othello Ave'),
 'Elevation Land Company': ('https://www.elevation-land.com/', 'San Diego', '92130', '11622 El Camino Real, #100'),
 'American Assets Trust': ('https://www.americanassetstrust.com/', 'San Diego', '92121', '3420 Carmel Mountain Rd, Suite 100'),
 'Pierce Education Properties': ('https://www.pierceeducationproperties.com/', 'Carlsbad', '92008', '2173 Salk Ave, Suite 135'),
 'H.G. Fenton Company': ('https://www.hgfenton.com/', 'San Diego', '92108', '7577 Mission Valley Rd'),
 'McMillin Companies': ('https://www.mcmillin.com/', None, None, ''),
 'Affirmed Housing': ('https://affirmedhousing.com/', 'San Diego', '92127', '11673 George Cooke Express Dr (site: Headquarters)'),
 'Ambient Communities': ('https://www.ambientcommunities.com/', 'Encinitas', '92024', '179 Calle Magdalena, #201'),
 'Capstone Advisors': ('https://www.capstoneadvisors.com/', 'Carlsbad', '92008', '1545 Faraday Ave'),
 'Kisco Senior Living': ('https://www.kiscoseniorliving.com/', 'Carlsbad', '92008', '5790 Fleet St, Suite 300'),
 'ColRich': ('https://colrich.com/', 'San Diego', '92101', 'Suite #550 (site contact page)'),
 'Wakeland Housing & Development': ('https://wakelandhdc.com/', 'San Diego', '92101', '1230 Columbia St #950'),
 'Community HousingWorks': ('https://www.chworks.org/', 'San Diego', '92108', 'CHW Central Office, 3111 Camino del Rio North, Suite 800'),
 'CoastEdge Partners': ('https://www.coastedge.com/', 'San Diego', '92121', '4655 Executive Dr, Suite 325'),
}
# HQ street from the firm's own SEC Form D filings (issuer business address; work/SD/formd_issuers.json); ZIP from the firm's
# neighbour's site for the same building (Sunroad, 8620 Spectrum Center Blvd = 92123) or the Census geocoder (5090 Shoreham Pl).
FD = {
 'ConAm Group': ('San Diego', '92123', '8620 Spectrum Center Blvd, Suite 200 (Form D, CONAM Strategic Investments Fund IV, 2025)'),
 'Cast Capital Partners': ('San Diego', '92122', '5090 Shoreham Pl, Suite 100 (Form D, Cast Investors III, 2025)'),
 'IQHQ': ('Solana Beach', None, '674 Via de la Valle, Suite 206 (Form D, IQHQ, Inc., 2026-09)'),
}
firms = hcg.load('firms'); n = 0
for name, (city, z, note) in FD.items():
    f = hcg.find_firm(firms, {'firm_name': name})
    if not f: print('MISSING', name); continue
    if f.get('hq_city') and f['hq_city'] != city: print('HQ change', name, f['hq_city'], '->', city)
    r = hcg.upsert_firm(dict(firm_name=f['firm_name'], hq_city=city, hq_state='CA', _override=True, found_by='FORMD-SD',
                             notes='SD HQ address from SEC Form D: ' + note + '.'), firms, quiet=True)
    d = r['metros'][M]
    if z: d['hq_zip'] = z
    d['region'] = hcg.zip_region(z, M) if z else hcg.city_region(city, M)
for name, (web, city, z, note) in WEB.items():
    f = hcg.find_firm(firms, {'firm_name': name})
    if not f: print('MISSING', name); continue
    rec = dict(firm_name=f['firm_name'], website=f.get('website') or web, other_sources=web, found_by='SITE-SD')
    if city:
        if f.get('hq_city') and f['hq_city'] != city: print('HQ change', name, f['hq_city'], '->', city)
        rec.update(hq_city=city, hq_state='CA', _override=True, notes='SD site check: HQ ' + note + ', ' + city + '.')
    r = hcg.upsert_firm(rec, firms, quiet=True)
    if city and hcg.presence(r, M) == 'HQ':
        if not r.get('hq_metro'): r['hq_metro'] = M
        d = r['metros'][M]; d['hq_zip'] = z
        reg = hcg.zip_region(z, M)
        if reg: d['region'] = reg
        r['verification'] = 'Verified'
    n += 1
hcg.save('firms', firms); print('websites set', n)
