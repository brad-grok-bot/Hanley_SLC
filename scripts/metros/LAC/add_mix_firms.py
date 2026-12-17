#!/usr/bin/env python3
"""LA County MF + commercial completeness pass (Hanley, 2026-12-17: lists must cover 'a mix of MF and commercial').
Known LA multifamily, affordable, office, retail and mixed-use owners with little deal-press flow were checked one by one on their
own sites (robots-checked homepage + contact/about) or in the REB / Registry archives on disk. Only firms with an LA County HQ,
office or named LA asset on a source opened here are added. Not added: Topa Equities, Sandstone Properties, Highridge Costa (no
connection), Kor Group (403), Jamison (500), Greystar and Alliance Residential LA offices (location pages are JS-only, no LA address
found), Moss & Company (no site). Run after the other LAC scripts."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
FB = 'MIX-LAC'
REG = 'https://theregistrysocal.com/'

# (name, presence, hq_city, hq_state, zip, la_city, business_model, asset_classes, source_url, other_sources, website, aliases, notes)
NEW = [
 ('Watt Companies', 'HQ', 'Santa Monica', 'CA', '90405', 'Santa Monica', 'Developer; Owner-Operator', 'Office',
  'https://www.wattcompanies.com/contact', '', 'https://www.wattcompanies.com/', 'Watt Capital Partners',
  'Site: 2716 Ocean Park Blvd Ste 2025, Santa Monica; Watt Plaza (Class-A office, Century City). Other asset classes not stated on the pages read.'),
 ('The Ratkovich Company', 'HQ', 'Alhambra', 'CA', '91803', 'Alhambra', 'Developer; Owner-Operator', 'Mixed-use; Office; Retail',
  'https://www.ratkovich.com/contact', 'https://www.ratkovich.com/', 'https://www.ratkovich.com/', 'Ratkovich Company',
  'Site: 1000 S. Fremont Ave, Alhambra; urban transformation projects in LA incl. West Harbor (42-acre San Pedro waterfront district).'),
 ('Worthe Real Estate Group', 'HQ', 'Santa Monica', 'CA', '90401', 'Santa Monica', 'Developer; Owner-Operator', 'Office; Mixed-use',
  'https://worthe.com/', '', 'https://worthe.com/', 'Worthe',
  'Site: 7MM+ SF in the LA area incl. Second Century (Class A office, Burbank) and Ocean Avenue Project (mixed-use, Santa Monica); '
  '100 Wilshire Blvd Ste 2100, Santa Monica.'),
 ('Halferty Development Co.', 'HQ', 'Pasadena', 'CA', '91101', 'Pasadena', 'Developer; Owner-Operator', 'Office; Retail',
  'https://halferty.com/contact', 'https://halferty.com/', 'https://halferty.com/', 'Halferty Development',
  'Site: founded 1980 to develop mid-rise office buildings and neighborhood shopping centers held long term; 199 S. Los Robles Ave Ste 840, Pasadena.'),
 ('Veleta Capital', 'HQ', 'El Segundo', 'CA', '90245', 'El Segundo', 'Fund Manager / PE; Lender / Debt Fund', 'Multifamily; RE debt',
  'https://www.veletacapital.com/contact', 'https://www.veletacapital.com/about', 'https://www.veletacapital.com/', 'Veleta Capital Partners',
  'Site: headquartered in Los Angeles (134 Lomita St, El Segundo); RE private equity and lending; multifamily and commercial track record.'),
 ('Abode Communities', 'HQ', 'Los Angeles', 'CA', '90033', 'Los Angeles', 'Public / Nonprofit; Developer', 'Affordable housing',
  'https://abodecommunities.org/contact/', '', 'https://abodecommunities.org/', '',
  'Site: main office 2420 E. Cesar E. Chavez Ave #101, Los Angeles; affordable housing developer/owner.'),
 ('Onni Group', 'Office', 'Vancouver', 'BC', '', 'Los Angeles', 'Developer; Owner-Operator', 'Multifamily; Office; Retail; Mixed-use',
  'https://onni.com/', '', 'https://onni.com/', 'Onni',
  'Site: offices incl. Los Angeles (1031 S Broadway Ste 400, 90015); commercial property and rental apartments across North America. HQ Vancouver.'),
 ('Lyon Living', 'Portfolio only', 'Newport Beach', 'CA', '', 'Lakewood', 'Owner-Operator; Property Manager', 'Multifamily; Retail',
  REG + 'pacific-retail-capital-partners-lyon-living-and-silverpeak-purchase-2mm-sqft-lakewood-center-from-macerich/', '', 'https://lyonliving.com/', '',
  'Registry (2025-08): JV with Pacific Retail Capital Partners and Silverpeak bought 2MM SF Lakewood Center (Lakewood) from Macerich for $332.1MM.'),
 ('Arnel & Affiliates', 'Portfolio only', '', '', '', 'City of Industry', 'Owner-Operator; Developer', 'Multifamily; Office; Retail; Industrial',
  'https://arnel.com/contact', '', 'https://arnel.com/', 'Arnel',
  'Site: Puente Hills Business Center, 17800 Castleton St, City of Industry (on-site leasing office).'),
]
OFFICE_REGION = {'Onni Group': '90015'}
UPGRADE = [
 ('Lincoln Property Company', 'El Segundo', '90245', 'https://lpc.com/office/los-angeles/', 'LA office 390 N. Pacific Coast Hwy Ste 3100, El Segundo.'),
 ('Related California', 'Los Angeles', '90025', 'https://www.relatedcalifornia.com/contact', 'LA regional office 11601 Wilshire Blvd Ste 2020.'),
]
IN_CRM = ['Abode Communities']  # CRM read-only match (company list read 2026-12-17)
SIGNALS = [
 ('Lyon Living', 'Growth', '2025-08-26', 'Lyon Living JV (with Pacific Retail Capital Partners, Silverpeak) buys 2MM SF Lakewood Center from Macerich',
  '$332.1MM', REG + 'pacific-retail-capital-partners-lyon-living-and-silverpeak-purchase-2mm-sqft-lakewood-center-from-macerich/'),
]


def reg(z, city):
    return (hcg.zip_region(z, 'LAC') if z else None) or hcg.city_region(city, 'LAC')


def run():
    firms = hcg.load('firms'); n = 0
    for name, pres, city, st, z, lacity, bm, ac, src, oth, web, al, notes in NEW:
        rec = dict(firm_name=name, metro='LAC', presence=pres, hq_city=city, hq_state=st, business_model=bm, asset_classes=ac,
                   source_url=src, other_sources=oth, website=web, aliases=al, found_by=FB, notes='LAC MF/commercial check: ' + notes)
        if pres != 'HQ': rec['locations'] = lacity
        r = hcg.upsert_firm(rec, firms, quiet=True); n += 1
        la = r['metros']['LAC']
        if pres == 'HQ' and z: la['hq_zip'] = z
        rg = reg(OFFICE_REGION.get(name) or (z if pres == 'HQ' else ''), lacity)
        if rg: la['region'] = rg
        if pres == 'HQ' and st == 'CA': r['hq_metro'] = 'LAC'
        if pres != 'Portfolio only': r['verification'] = 'Verified'
    for name, city, z, url, note in UPGRADE:
        r = hcg.upsert_firm(dict(firm_name=name, metro='LAC', presence='Office', locations=city, _override=True, other_sources=url,
                                 notes='LAC office (site): ' + note), firms, quiet=True)
        r['metros']['LAC']['locations'] = city; r['metros']['LAC']['local_team'] = 'Yes'
        rg = reg(z, city)
        if rg: r['metros']['LAC']['region'] = rg
    by = {f['firm_name']: f for f in firms}
    for x in IN_CRM:
        v = by[x].get('on_hanley_list') or ''
        if 'In CRM' not in v: by[x]['on_hanley_list'] = (v + '; In CRM') if v else 'In CRM'
    hcg.save('firms', firms)
    sig = hcg.load('signals')
    for fname, typ, d, head, amt, url in SIGNALS:
        hcg.add_signal(dict(firm_id=by[fname]['firm_id'], signal_type=typ, date=d, headline=head, amount=amt, source_url=url,
                            found_by='REG-LAC'), sig, quiet=True)
    hcg.save('signals', sig)
    print('LAC MF/commercial pass: new or updated', n, '| upgrades', len(UPGRADE))


if __name__ == '__main__':
    run()
