#!/usr/bin/env python3
"""v2: leadership-change and M&A signals from targeted web searches (free pages opened; CoStar/Bisnow/paywalled not used)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import hcg
rows = hcg.load('firms'); fid = {f['firm_name']: f['firm_id'] for f in rows}
hcg.upsert_firm(dict(firm_name='TruAmerica Multifamily', slc_presence='Office', local_team='Yes', slc_locations='Salt Lake City (regional HQ; Western acquisitions team)',
                     _override=True, other_sources='https://truamerica.com/?p=1480; https://nyrej.com/print/56926', found_by='V2-NEWS',
                     notes='V2: site lists Salt Lake City as a regional headquarters; Western acquisitions team based in SLC (Feb 2026). Upgraded from Portfolio only.'), rows)
hcg.save('firms', rows)
S = [
 ('Cottonwood Communities', 'M&A', '2025-12-19', 'Cottonwood Communities closes ~$500M stock-for-stock acquisition of RealSource Properties (agreement June 2025)', '$500M', 'https://altswire.com/cottonwood-communities-closes-on-500m-realsource-properties-acquisition/'),
 ('RealSource', 'M&A', '2025-12-19', 'RealSource Properties acquired by Cottonwood Communities (~$500M merger); now a Cottonwood subsidiary', '$500M', 'https://altswire.com/cottonwood-communities-closes-on-500m-realsource-properties-acquisition/'),
 ('The Cynosure Group', 'M&A', '2026-03-04', 'Cynosure acquires Park City-based Utah Development and Construction; forms JV with Clyde Capital Group', '', 'https://pulse2.com/the-cynosure-group-acquisition-of-utah-development-and-construction-creates-joint-venture-with-clyde-capital-group/amp/'),
 ('Sterling Realty Organization', 'Leadership change', '2026-08-03', 'Sterling Realty Organization names new Treasurer & CFO (from Kemper Development)', '', 'https://sterlingrealty.com/?p=2184'),
 ('TruAmerica Multifamily', 'Leadership change', '2026-02-18', 'TruAmerica reorganizes acquisitions leadership; Western acquisitions led from Salt Lake City office (promotion + new director hire)', '', 'https://nyrej.com/print/56926'),
]
sig = hcg.load('signals')
for name, t, dt, hl, amt, url in S:
    hcg.add_signal(dict(firm_id=fid[name], signal_type=t, date=dt, headline=hl, amount=amt, source_url=url, found_by='V2-NEWS'), sig)
hcg.save('signals', sig)
people = hcg.load('people')
for nm, title in (('Dylan Barreira', 'Senior Director, Acquisitions (Western Region; based in Salt Lake City)'), ('Colin Riley', 'Director, Acquisitions (Salt Lake City office)')):
    hcg.upsert_person(dict(firm_id=fid['TruAmerica Multifamily'], person_name=nm, title=title, office='Salt Lake City', source_url='https://nyrej.com/print/56926', notes='V2 news'), people)
hcg.save('people', people)
# office-page check of Portfolio-only firms (v2): Vecino lists an SLC office on its site
rows = hcg.load('firms')
hcg.upsert_firm(dict(firm_name='Vecino Group', slc_presence='Office', local_team='Yes', slc_locations='Salt Lake City (774 E 2100 S office)', _override=True,
                     other_sources='https://www.vecinogroup.com/', found_by='V2-OFFICECHECK',
                     notes='V2: firm site footer lists a Salt Lake City office. Upgraded from Portfolio only.'), rows)
hcg.save('firms', rows)
