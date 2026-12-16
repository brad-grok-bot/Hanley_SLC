#!/usr/bin/env python3
"""LA County (LAC) build, step 5b: official websites and HQ addresses for local firms, plus SEC EDGAR public-filer HQs.
Websites: candidates from scripts/pipeline/site_find.py (work/LAC/site_candidates*.json), each reviewed by hand: the page had to
carry the firm's name and real estate content; generic-domain hits (haven.com, champion.com, eagle.com, ...) were rejected.
HQ address: only when the firm's own site shows a street address with Suite/Floor (property addresses ignored).
EDGAR: browse-edgar State=CA for SIC 6798/6500/6512/6513/6531/6552 with a 10-K/10-Q since 2025, business address in an LAC city
(work/LAC/edgar_lac.json). Brokers (Marcus & Millichap), mortgage REITs in Ventura County (PennyMac, Townsgate Rd) and shells excluded.
Robots/AI-disallow (logged, not fetched further): imtcapital.com, gortikovcapital.com, havenrc.com."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
KH = ' HQ city from prior knowledge, not the post: confirm on firm site.'
EDGAR = 'https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK='

# firm -> (website, hq_city or None, zip or None, note)   hq_city/zip only when read off the firm's own site
WEB = {
 'Lincoln Avenue Communities': ('https://lincolnavenue.com/', None, None, ''),
 'CIM Group': ('https://www.cim.com/', None, None, ''),
 'CenterCal Properties': ('https://www.centercalproperties.com/', 'El Segundo', '90245', ''),
 'Dunleer': ('https://www.dunleer.com/', None, None, ''),
 'Parkview Financial': ('https://www.parkviewfinancial.com/', 'Los Angeles', '90049', 'San Vicente Blvd'),
 'Banyan Residential': ('https://www.banyanresidential.com/', 'El Segundo', '90245', '381 Rosecrans Ave, Suite 425'),
 'ShainRealty Capital': ('https://www.shainrealty.com/', 'Los Angeles', '90067', 'Century Park East, Suite 2400'),
 'Stockdale Capital Partners': ('https://www.stockdalecapitalpartners.com/', 'Los Angeles', '90025', 'Wilshire Blvd, Suite 1750'),
 'Trion Properties': ('https://www.trionproperties.com/', 'Los Angeles', '90034', ''),
 'JRK Property Holdings': ('https://www.jrk.com/', 'Los Angeles', '90025', 'Suite 1500'),
 'Decron Properties': ('https://www.decron.com/', None, None, ''),
 'Macerich': ('https://www.macerich.com/', 'Santa Monica', '90401', 'Wilshire Blvd, Suite 700'),
 'Broadshore Capital Partners': ('https://www.broadshore.com/', 'Los Angeles', '90025', 'Wilshire Blvd, Suite 1350'),
 'Cohen Asset Management': ('https://www.cohenasset.com/', None, None, ''),
 'Entrada Partners': ('https://www.entradapartners.com/', 'Los Angeles', '90025', 'S Sepulveda Blvd, Suite 218'),
 'IMT Capital': ('', 'Sherman Oaks', '91403', '15303 Ventura Blvd, Ste 200 per affiliate IMT Residential site (imtresidential.com); imtcapital.com robots.txt disallows AI agents, not read'),
 'MJW Investments': ('https://www.mjwinvestments.com/', 'Los Angeles', '90025', 'Wilshire Blvd, Ste 1900'),
 'McCourt Partners': ('https://www.mccourtpartners.com/', 'Los Angeles', '90012', '1201 N Broadway'),
 'Meta Housing Corp.': ('https://www.metahousing.com/', 'Los Angeles', '90064', 'W Olympic Blvd, Suite 620'),
 'North Palisade Partners': ('https://www.northpalisade.com/', 'Burbank', '91502', 'N. Glenoaks Blvd, Suite 340'),
 'Pro Residential': ('https://www.proresidential.com/', None, None, ''),
 'Tides Equities': ('https://www.tidesequities.com/', None, None, ''),
 'Uncommon Developers': ('https://www.uncommondevelopers.com/', 'Chatsworth', '91311', '9220 Winnetka Ave'),
 'BLDG Partners': ('https://www.bldgpartners.com/', 'Beverly Hills', '90212', 'Beverly Drive, Suite 309'),
 'Barker Pacific Group': ('https://www.barkerpacific.com/', 'Los Angeles', '90028', 'Sunset Blvd, Suite 620'),
 'Cypress Equity Investments': ('https://www.cypressequity.com/', None, None, ''),
 'Gomel Capital Partners': ('https://www.gomelcapital.com/', None, None, ''),
 'Hackman Capital Partners': ('https://www.hackmancapitalpartners.com/', 'Culver City', '90232', '4060 Ince Blvd'),
 'Kearny Real Estate Co.': ('https://www.kearny.com/', 'Los Angeles', '90025', 'Santa Monica Blvd, Suite 300'),
 'Lunada Rose Partners': ('https://www.lunadarose.com/', 'Beverly Hills', '90212', 'Wilshire Blvd #220'),
 'Manhattan West': ('https://www.manhattanwest.com/', 'Los Angeles', '90067', 'Avenue of the Stars, Suite 2500'),
 'Metrobloks': ('https://www.metrobloks.com/', None, None, ''),
 'Muinzer': ('https://www.muinzer.com/', None, None, ''),
 'Primestor Development': ('https://www.primestor.com/', 'Culver City', '90232', 'Jefferson Blvd, Building 2'),
 'Square House Capital': ('https://www.squarehousecapital.com/', None, None, ''),
 'Stanton Road Capital': ('https://www.stantonroadcapital.com/', 'El Segundo', '90245', 'Pacific Coast Hwy, Suite 500'),
 'VMG Properties': ('https://www.vmgproperties.com/', 'Long Beach', '90806', 'E Spring Street, Suite 150'),
 'Kilroy Realty': ('https://www.kilroyrealty.com/', None, None, ''),
 'Tryperion Holdings': ('https://www.tryperion.com/', 'Beverly Hills', '90212', 'Wilshire Blvd, Suite 800'),
 'BLT Enterprises': ('https://www.blt-enterprises.com/', 'Santa Monica', '90404', '1714 16th Street'),
 'Bolour Associates': ('https://www.bolourassociates.com/', 'Beverly Hills', '90211', 'Wilshire Blvd, Suite 460'),
 'Anderson Real Estate': ('https://www.andersonrealestate.com/', 'Los Angeles', '90067', 'Avenue of the Stars, Suite 200'),
 'Combined Properties': ('https://www.combinedproperties.com/', None, None, ''),
 'Omninet Capital': ('https://www.omninet.com/', 'Beverly Hills', '90212', '9420 Wilshire Blvd, 4th Floor'),
 'Turner Impact Capital': ('https://www.turnerimpact.com/', None, None, ''),
 'Storm Properties': ('https://www.storm-properties.com/', 'Torrance', '90502', 'West 190th Street, #995'),
 'DPI Retail': ('https://www.dpiretail.com/', 'El Segundo', '90245', '445 S. Douglas St. #100'),
 'The Klabin Co.': ('https://www.klabin.com/', 'Torrance', '90502', 'S. Vermont Ave, Suite 100'),
 'Chase Partners': ('https://www.chasepartners.com/', 'Glendale', None, ''),
 'Gemdale USA': ('https://www.gemdaleusa.com/', 'Pasadena', '91101', 'Colorado Blvd, Suite 300'),
 'ExchangeRight': ('https://www.exchangeright.com/', 'Pasadena', '91106', 'E. Colorado Blvd, Suite 310'),
 'Halferty Development Co.': ('https://www.halferty.com/', 'Pasadena', '91101', 'Suite 840'),
 'Hudson Pacific Properties': ('https://www.hudsonpacificproperties.com/', 'Los Angeles', '90025', '11601 Wilshire Blvd'),
 'AMCAL Housing': ('https://www.amcalhousing.com/', 'Agoura Hills', '91301', '30141 Agoura Rd, Ste 100'),
 'Reliable Properties': ('https://www.reliableproperties.com/', 'Los Angeles', '90048', 'Wilshire Blvd, Suite 1500'),
 'Universe Holdings': ('https://www.universeholdings.com/', 'Los Angeles', '90067', 'Century Park E, Suite 1800'),
 'NewMark Merrill Companies': ('https://www.newmarkmerrill.com/', 'Calabasas', '91302', '24025 Park Sorrento, Suite 300'),
 'Concord Capital Partners': ('https://www.concordcapitalpartners.com/', None, None, ''),
 'Dedeaux Properties': ('https://www.dedeauxproperties.com/', None, None, ''),
 'PCCP': ('https://www.pccp.com/', 'Los Angeles', '90067', 'Santa Monica Blvd, Suite 1000 (also El Segundo office)'),
 'Thorofare Capital': ('https://www.thorofarecapital.com/', 'El Segundo', '90245', 'Pacific Coast Hwy, Suite 1850'),
 'Mesa West Capital': ('https://www.mesawestcapital.com/', 'Los Angeles', '90025', 'Wilshire Blvd, Suite 2100'),
 'Rexford Industrial': ('https://www.rexfordindustrial.com/', 'Los Angeles', '90025', '11620 Wilshire Blvd, 10th Floor'),
 'Oaktree Capital Management': ('https://www.oaktreecapital.com/', 'Los Angeles', '90071', 'S. Grand Ave, 28th Floor'),
 'Thrive Living': ('https://www.thrive-living.com/', None, None, ''),
 'Majestic Realty Co.': ('https://www.majesticrealty.com/', 'City of Industry', '91746', 'Sixth Floor'),
 'Worthe Real Estate Group': ('https://www.wortherealestate.com/', 'Santa Monica', '90401', 'Wilshire Blvd, Suite 2100'),
 'G.H. Palmer Associates': ('https://www.ghpalmer.com/', 'Beverly Hills', '90210', 'Penthouse'),
 'Alagem Capital Group': ('https://www.alagemcapital.com/', 'Los Angeles', '90067', 'Century Park East, Ste 420'),
 'Alta West Partners': ('https://www.altawestpartners.com/', 'Los Angeles', '90067', 'Century Park East, Suite 200'),
 'iBorrow': ('https://www.iborrow.com/', None, None, ''),
 'Griffin Capital Company': ('https://www.griffincapital.com/', 'El Segundo', '90245', '1520 E. Grand Ave'),
 'William Warren Group': ('https://www.williamwarren.com/', None, None, ''),
 'Alexandria Real Estate Equities': ('https://www.alexandria.com/', None, None, ''),
 'Arixa Capital': ('https://www.arixacapital.com/', 'Los Angeles', '90024', 'Wilshire Blvd, Suite 1050'),
 'DealPoint Merrill': ('https://www.dealpointmerrill.com/', None, None, ''),
 'K3 Holdings': ('https://k3holdings.com/', None, None, 'site: family-owned RE investment group based in Los Angeles'),
 'Regent Properties': ('https://www.regentproperties.com/', 'Los Angeles', '90025', 'Wilshire Blvd, Suite 1750'),
 'Arselle Investments': ('https://www.arselleinvestments.com/', None, None, ''),
 'Ascent Developer Solutions': ('https://www.ascentdevelopersolutions.com/', 'Encino', '91436', '15821 Ventura Blvd, Suite 200'),
 'Visionary Developments': ('https://www.visionary-developments.com/', None, None, ''),
 'Tova Capital': ('https://www.tovacapital.com/', 'Los Angeles', '90024', '10456 Lindbrook Dr'),
 'Logos Faith Development': ('https://www.logosfaithdevelopment.com/', 'Los Angeles', '90071', 'S. Figueroa St, Suite 1470 (site; LABJ said Westchester)'),
 'Mushmel Properties': ('https://www.mushmel.com/', 'Sherman Oaks', '91403', '15445 Ventura Blvd'),
 'Canyon Partners Real Estate': ('https://www.canyonpartnersrealestate.com/', None, None, ''),
 'Stotan Industrial': ('https://www.stotanindustrial.com/', None, None, 'site lists El Segundo office: 840 Apollo St, Suite 100'),
 'Industrial Realty Group': ('https://www.industrialrealtygroup.com/', 'Los Angeles', '90025', 'Santa Monica Blvd, Suite 800'),
 'Marble Partners Management': ('https://www.marblepartners.com/', 'Los Angeles', '90004', '137 N Larchmont Blvd #231'),
 'American Realty Advisors': ('https://www.aracapital.com/', 'Los Angeles', '90071', '515 S. Flower St, 49th Floor'),
 'Welcome Group': ('https://www.welcomegroup.com/', None, None, ''),
 'InSite Property Group': ('https://www.insitepg.com/', 'Redondo Beach', '90278', 'Beach Blvd, Suite 104'),
 'Lowe': ('https://www.lowe-re.com/', 'Los Angeles', '90049', '11777 San Vicente Blvd #900'),
 'Relevant Group': ('https://www.relevantgroup.com/', 'Los Angeles', '90028', '6417 Selma Ave, 2nd Floor'),
 'GPI Companies': ('https://www.gpicompanies.com/', 'Los Angeles', '90049', '11777 San Vicente Blvd, Suite 550'),
 'MDNI Group': ('https://www.mdnigroup.com/', 'Sherman Oaks', '91423', '12925 Riverside Dr, Ste 302'),
 'Vista Investment Group': ('https://www.vistainvestmentgroup.com/', None, None, 'CONFLICT: site footer shows San Diego, CA 92110; REB called it LA-based. HQ unconfirmed'),
 'Avant Real Estate': ('https://www.avantrealestate.com/', None, None, 'site address 2875 Pomona Blvd, Pomona (no suite; may be a property). HQ Glendale unconfirmed'),
}

# EDGAR filers with LAC business address: name -> (firm_name in db or None for new, fields)
EDGAR_ROWS = [
 ('Douglas Emmett', '1364250', dict(hq_city='Santa Monica', zip='90401', business_model='Public REIT', asset_classes='Office; Multifamily',
   website='https://www.douglasemmett.com/', notes='NYSE: DEI. Office/multifamily REIT; 1299 Ocean Ave, Suite 1000, Santa Monica (EDGAR business address).')),
 ('Peakstone Realty Trust', '1600626', dict(hq_city='El Segundo', zip='90245', business_model='Public REIT', asset_classes='Industrial; Office',
   notes='Formerly Griffin Realty Trust; 400 N. Continental Blvd, El Segundo (EDGAR business address). Latest periodic filing 2026-05.')),
 ('InterGroup Corp', '69422', dict(hq_city='Los Angeles', zip='90025', business_model='Owner-Operator', asset_classes='Multifamily; Hospitality',
   aliases='InterGroup; Portsmouth Square Inc', notes='Nasdaq: INTG; with Portsmouth Square (PRSI). Apartments + Hilton SF; 11620 Wilshire Blvd (EDGAR).')),
]
EDGAR_FIX = [
 ('CIM Group', '908311', dict(aliases='Creative Media & Community Trust', notes='CIM-managed public REIT Creative Media & Community Trust (CMCT), 4700 Wilshire Blvd (EDGAR).')),
 ('Kennedy-Wilson', '1408100', dict(zip='90212', notes='EDGAR: 151 S El Camino Dr, Beverly Hills.')),
 ('Kilroy Realty', '1025996', dict(hq_city='Los Angeles', zip='90064', notes='EDGAR: 12200 W. Olympic Blvd, Suite 200, LA 90064.')),
 ('Alexandria Real Estate Equities', '1035443', dict(zip='91101', notes='EDGAR: 26 N. Euclid Ave, Pasadena.')),
 ('Macerich', '912242', dict(zip='90401', notes='EDGAR: 401 Wilshire Blvd, Santa Monica.')),
 ('ExchangeRight', '1771514', dict(notes='EDGAR: ExchangeRight Income Fund files 10-K/10-Q from 1055 E. Colorado Blvd, Pasadena.')),
]


def run():
    firms = hcg.load('firms'); by = {f['firm_name']: f for f in firms}; n = 0
    for name, (site, city, z, note) in WEB.items():
        f = by.get(name)
        if not f: raise SystemExit('no firm ' + name)
        if site: f['website'] = site; f['other_sources'] = hcg.merge_list(f.get('other_sources'), site)
        if city:
            f['hq_city'] = city; f['hq_state'] = 'CA'; f['hq_metro'] = hcg.presence_metro(city, 'CA')
            f['notes'] = f.get('notes', '').replace(KH, '')
            if 'HQ confirmed on firm site' not in f['notes']:
                f['notes'] += f' | HQ confirmed on firm site: {note}, {city} {z or ""}'.rstrip()
            f['verification'] = 'Verified'
            if f['metros'].get('LAC', {}).get('presence') != 'HQ' and f['hq_metro'] == 'LAC':
                f['metros'].setdefault('LAC', {})['presence'] = 'HQ'; f['metros']['LAC']['local_team'] = 'Yes'
        elif note:
            f['notes'] = f.get('notes', '') + ' | Site check: ' + note
        if z:
            f['metros'].setdefault('LAC', {})['hq_zip'] = z
            r = hcg.zip_region(z, 'LAC') or hcg.city_region(city, 'LAC')
            if r: f['metros']['LAC']['region'] = r
        elif city and f['metros'].get('LAC', {}).get('region') and hcg.city_region(city, 'LAC') and city != 'Los Angeles':
            f['metros']['LAC']['region'] = hcg.city_region(city, 'LAC')
        n += 1
    for name, cik, fl in EDGAR_ROWS:
        fl = dict(fl); z = fl.pop('zip')
        rec = dict(firm_name=name, metro='LAC', presence='HQ', hq_state='CA', source_url=EDGAR + cik, found_by='EDGAR-LAC', **fl)
        r = hcg.upsert_firm(rec, firms, quiet=True); r['metros']['LAC']['hq_zip'] = z
        r['verification'] = 'Verified'
        reg = hcg.zip_region(z, 'LAC') or hcg.city_region(fl['hq_city'], 'LAC')
        if reg: r['metros']['LAC']['region'] = reg
    for name, cik, fl in EDGAR_FIX:
        f = by[name]; fl = dict(fl)
        f['other_sources'] = hcg.merge_list(f.get('other_sources'), EDGAR + cik); f['found_by'] = hcg.merge_list(f.get('found_by'), 'EDGAR-LAC')
        if fl.get('aliases'): f['aliases'] = hcg.merge_list(f.get('aliases'), fl['aliases'])
        if fl.get('hq_city'): f['hq_city'] = fl['hq_city']
        if fl.get('zip'):
            f['metros']['LAC']['hq_zip'] = fl['zip']; reg = hcg.zip_region(fl['zip'], 'LAC') or hcg.city_region(f.get('hq_city'), 'LAC')
            if reg: f['metros']['LAC']['region'] = reg
        f['notes'] = f.get('notes', '').replace(KH, '')
        if fl['notes'] not in f['notes']: f['notes'] += ' | ' + fl['notes']
    # Public Storage: EDGAR business address is now Frisco, TX -> no longer LA HQ; keeps LA portfolio
    ps = by['Public Storage']
    ps.update(hq_city='Frisco', hq_state='TX', hq_metro=hcg.presence_metro('Frisco', 'TX'))
    ps['metros']['LAC'] = {'presence': 'Portfolio only', 'local_team': 'No', 'locations': 'LA County'}
    ps['other_sources'] = hcg.merge_list(ps.get('other_sources'), EDGAR + '1393311')
    note = 'EDGAR business address now 2811 Internet Blvd, Frisco TX (HQ moved from Glendale); Glendale staffed office not confirmed -> Portfolio only.'
    if note not in ps['notes']: ps['notes'] += ' | ' + note
    hcg.save('firms', firms); print('sites', n, '| edgar new/upd', len(EDGAR_ROWS), '| edgar fixes', len(EDGAR_FIX))


# kh firms resolved by web search + opened pages (2026-12-16). 'out' = HQ outside LAC, keep LA portfolio.
KH_RESOLVE = [
 ('Thrive Living', 'confirm', 'https://labusinessjournal.com/real-estate/thrive-to-build-affordable-apartment-complex/',
  dict(region='Westside'), 'LABJ: "Brentwood-based Thrive Living" (affiliate of Magnum Real Estate Group); plans $1B+ workforce housing in CA.'),
 ('SoLa Impact', 'confirm', 'https://www.solaimpact.com/', dict(website='https://www.solaimpact.com/'),
  'Site: South Central Los Angeles affordable housing developer; 1,500+ apartments owned/managed in South LA; OZ fund.'),
 ('Linc Housing', 'confirm', 'https://therealdeal.com/la/2026/06/24/linc-housing-to-raze-long-beach-headquarters-for-apartments/',
  dict(hq_city='Long Beach', business_model='Public / Nonprofit'), 'TRD (2026-06): Linc Housing plans to replace its Long Beach headquarters with 100+ affordable units. linchousing.org is bot-walled (skipped).'),
 ('Canyon Partners Real Estate', 'out', 'https://www.sec.gov/foia-services/frequently-requested-documents/form-adv-data', dict(hq_city='Dallas', hq_state='TX'),
  'SEC adviser roster (ia120126): Canyon Capital Advisors LLC main office 2728 N. Harwood St, Dallas TX 75201. Founded in LA; LA office not confirmed (canyonpartners.com 403) -> Portfolio only (LA bridge loans 2025).'),
 ('California Commercial Investment Group', 'out', 'https://sosbes.sos.ky.gov/BusSearchNProfile/Profile.aspx/?ctr=602202', dict(hq_city='Thousand Oaks'),
  'Affiliate The CCI Property Management Co. principal office 4530 E. Thousand Oaks Blvd, Ste 100, Westlake Village 91362 (KY SOS record) = Thousand Oaks city, Ventura County (Census geocoder). Keeps LA County Portfolio only (Woodland Hills seniors project).'),
]
UNRESOLVED = {  # stay Partial: HQ city unconfirmed on a primary source
 'Luzzatto Co.': 'LABJ calls it Santa Monica-based; a broker profile lists LA 90036; LABJ page timed out. Unconfirmed.',
 'Hankey Investment Co.': 'Firm site hiclp.com is behind Cloudflare (skipped). Directory lists 4751 Wilshire Blvd (Koreatown); not opened. Unconfirmed.',
 'Champion Real Estate': 'No official site found; profiles say Santa Monica-based, one lists 11620 Wilshire. Unconfirmed.',
 'Montana Avenue Capital Partners': 'No official site found (montanaavenue.com is unrelated); profiles say Santa Monica with Scottsdale office. Unconfirmed.',
}


def promote():
    """Set Verified on firms whose LA HQ was confirmed on the firm site or an EDGAR business address (run() missed this before
    2026-12-16; this fixes the stored rows without re-running the note edits)."""
    firms = hcg.load('firms'); n = 0
    for f in firms:
        if f.get('verification') == 'Verified' or hcg.presence(f, 'LAC') == 'None': continue
        edgar = 'EDGAR-LAC' in (f.get('found_by') or '') and hcg.presence(f, 'LAC') == 'HQ' and f.get('metros', {}).get('LAC', {}).get('hq_zip')
        if 'HQ confirmed on firm site' in (f.get('notes') or '') or edgar:
            f['verification'] = 'Verified'; n += 1
    hcg.save('firms', firms); print('promoted to Verified', n)


def resolve_kh():
    firms = hcg.load('firms'); by = {f['firm_name']: f for f in firms}
    for name, kind, src, fl, note in KH_RESOLVE:
        f = by[name]; f['notes'] = f.get('notes', '').replace(KH, '')
        if note not in f['notes']: f['notes'] += ' | ' + note
        f['other_sources'] = hcg.merge_list(f.get('other_sources'), src)
        for k, v in fl.items():
            if k == 'region': f['metros']['LAC']['region'] = v
            elif k == 'business_model': f['business_model'] = hcg.merge_list(f.get('business_model'), v)
            else: f[k] = v
        if 'hq_city' in fl:
            f['hq_state'] = fl.get('hq_state', 'CA'); f['hq_metro'] = hcg.presence_metro(f['hq_city'], f['hq_state'])
        if kind == 'out':
            f['metros']['LAC'] = {'presence': 'Portfolio only', 'local_team': 'No', 'locations': 'LA County'}
        elif 'hq_city' in fl and hcg.city_region(fl['hq_city'], 'LAC'):
            f['metros']['LAC']['region'] = hcg.city_region(fl['hq_city'], 'LAC')
    for name, note in UNRESOLVED.items():
        f = by[name]; f['verification'] = 'Partial'
        if note not in f['notes']: f['notes'] += ' | HQ check: ' + note
    hcg.save('firms', firms); print('kh resolved', len(KH_RESOLVE), '| unresolved', len(UNRESOLVED))


if __name__ == '__main__':
    promote() if '--promote' in sys.argv else resolve_kh() if '--kh' in sys.argv else run()
