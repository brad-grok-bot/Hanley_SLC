#!/usr/bin/env python3
"""OC step 5c: OC offices of firms already in the database (national, LA and SLC firms), so the OC list stands on its own.
Source: scripts/pipeline/office_check.py OC --all (249 firm sites checked 2026-12-17), plus the firms' own office pages for
Lincoln Property Company (lpc.com/office/orange-county) and Greystar (greystar.com regional offices).
Only a street address with a suite/floor listed as an office counts; property addresses on portfolio pages do not.
Property addresses that show an OC asset (Portfolio only): Ocean West (The Strand Newport Beach, West Bay Costa Mesa,
2600 Michelson Irvine), InSite (2700 E Imperial Hwy Brea), William Warren (StorQuest Anaheim).
North Palisade Partners: its contact page now lists 'Orange County | Headquarters 1301 Dove St., Suite 640, Newport Beach' and a
Los Angeles office in Burbank, so HQ moves to Newport Beach (OC HQ) and the LA list keeps it as an LA Office (Burbank).
Not confirmed (left as gaps): Trammell Crow Newport Beach office (address only on LoopNet, a CoStar site: not used); Lennar
Irvine division office (job page 404, only directory listings); J.F. Shea (OC addresses are Shea Properties and Shea Mortgage);
BLT Enterprises 15 Argonaut Irvine (listed among properties). Bot wall, not read: hines.com, weidner.com, kayneanderson.com,
housingconnect, edgehomes.com, extraspace.com, sandlotpartners.com, marblepartners, storm-properties.com."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
OFF = [  # firm, OC city, source page, note
 ('The Richman Group', 'Newport Beach', 'https://www.therichmangroup.com/contact', 'California development office, 2727 Newport Blvd, Suite 203.'),
 ('Bridge Investment Group', 'Newport Beach', 'https://www.bridgeig.com/contact', 'Newport Beach office, 1501 Quail St, Suite 110.'),
 ('The Wasatch Group', 'Mission Viejo', 'https://www.wasatchgroup.com/contact', 'Wasatch Advantage Group office, 26440 La Alameda, Suite 370.'),
 ('Alliance Residential', 'Irvine', 'https://allresco.com/locations', 'Southern California office, 2462 Dupont Dr.'),
 ('Lowe', 'Orange', 'https://www.lowe-re.com/contact-us', 'Orange office, 725 Town and Country Rd #140.'),
 ('Thorofare Capital', 'Newport Beach', 'https://www.thorofarecapital.com/contact', 'Newport Beach office, 3421 N Via Oporto, Suite 201.'),
 ('Rexford Industrial', 'Costa Mesa', 'https://www.rexfordindustrial.com/contact', 'Orange County office, 555 Anton Blvd, Suite 910.'),
 ('The Resmark Companies', 'Irvine', 'https://www.resmark.com', 'Irvine office, 15635 Alton Pkwy, Suite 360.'),
 ('IDS Real Estate Group', 'Costa Mesa', 'https://www.idsrealestate.com', 'Orange County office, 2915 Red Hill Ave, Ste F200.'),
 ('New Urban West', 'Irvine', 'https://www.newurbanwest.com', 'NUWI OC office, 100 Spectrum Center #1400.'),
 ('Lincoln Property Company', 'Newport Beach', 'https://lpc.com/office/orange-county/', 'Orange County office, 4041 MacArthur Blvd, Suite 510.'),
 ('Greystar', 'Newport Beach', 'https://www.greystar.com/contact-us/regional-offices', 'Newport Beach regional office, 620 Newport Center Dr, 15th Floor.'),
]
PORT = [
 ('Ocean West Capital Partners', 'Costa Mesa; Newport Beach; Irvine', 'https://www.oceanwestcp.com', 'Site portfolio: West Bay Apartments Costa Mesa, The Strand Newport Beach, 2600 Michelson Irvine.'),
 ('InSite Property Group', 'Brea', 'https://www.insitepg.com', 'Site projects: 2700 E Imperial Hwy, Brea (95,875 SF).'),
 ('William Warren Group', 'Anaheim', 'https://www.williamwarren.com/locations', 'StorQuest Self Storage locations in Anaheim (1431 S Sunkist St; 500 S Walnut Ave).'),
]
firms = hcg.load('firms')
for name, city, url, note in OFF:
    r = hcg.upsert_firm(dict(firm_name=name, metro='OC', presence='Office', locations=city, _override=True, other_sources=url,
                             found_by='OFFICE-OC', notes='OC office (firm site): ' + note), firms, quiet=True)
    r['metros']['OC']['region'] = hcg.city_region(city, 'OC')
for name, locs, url, note in PORT:
    hcg.upsert_firm(dict(firm_name=name, metro='OC', presence='Portfolio only', locations=locs, other_sources=url,
                         found_by='OFFICE-OC', notes='OC: ' + note), firms, quiet=True)
# North Palisade: HQ per its own contact page
u = 'https://www.northpalisade.com'
r = hcg.upsert_firm(dict(firm_name='North Palisade Partners', metro='OC', presence='HQ', hq_city='Newport Beach', hq_state='CA',
                         _override=True, other_sources=u, found_by='OFFICE-OC',
                         notes='Site contact page: Orange County | Headquarters 1301 Dove St., Suite 640, Newport Beach 92660; Los Angeles office Burbank.'), firms, quiet=True)
r['hq_metro'] = 'OC'; r['metros']['OC']['hq_zip'] = '92660'; r['metros']['OC'].pop('locations', None)
la = r['metros']['LAC']; la['presence'] = 'Office'; la['locations'] = 'Burbank (N. Glenoaks Blvd, Suite 340)'; la.pop('hq_zip', None)
hcg.save('firms', firms); print('OC offices', len(OFF), '+ portfolio', len(PORT), '+ North Palisade HQ')
