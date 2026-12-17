#!/usr/bin/env python3
"""OC step 5b: official websites and HQ addresses for OC HQ/Office firms with no website (2026-12-17).
Candidates from scripts/pipeline/site_find.py OC (work/OC/site_candidates.json, derived domains) and a second --try run on likely
domains (work/OC/site_candidates_try.json). Each reviewed by hand: the page had to carry the firm's name and real estate content.
Rejected as a different business on the domain: reda.co, mig.com, space.com, sb-real.com (German hotel firm), rentmadison.com,
covenant.co (law firm), pendulum.com, primecapital.com, waterfordproperty.com (Kansas City firm), capstonecommercial.com (Dallas
broker), tailwind.com, westport.co, c3d.com, acp-management.com, kairos.com, kairospartners.com (Italy), nelson-partners.com,
capepoint.com, redm.com, realm.co, wood.com, kore.co, pacificsands.com (Tofino resort), kelemenco.com (translation), versity.com,
collegewest.com (unclear tie). rdolson.com is R.D. Olson Construction (Irvine): not used for R.D. Olson Development.
versityinvestments.com redirects to crewenterprises.com: tie not confirmed, not used.
Robots/AI-disallow (logged, not read): caretrustreit.com, spaceip.com.
HQ city changes (firm's own site address wins over a trade-press mention): Greenlaw -> Irvine (2211 Michelson Dr),
Sares Regis -> Newport Beach (3501 Jamboree Rd), West Hive -> Newport Beach (2549 Eastbluff Dr), TRC Retail -> Irvine
(3333 Michelson Dr). Realm Group HQ filled: Newport Beach (1201 Dove St)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
# firm -> (website, hq_city or None (keep), zip or None, address note)   city/zip only when read off the firm's own site
WEB = {
 'Greenlaw Partners': ('https://www.greenlawpartners.com/', 'Irvine', '92612', '2211 Michelson Dr, Suite 200 (site: Greenlaw Headquarters)'),
 'Laguna Point Properties': ('https://laguna-point.com/', None, None, ''),
 'Advanced Real Estate': ('https://www.advancedrealestate.com/', 'Irvine', '92618', '15320 Barranca Pkwy, Suite 150'),
 'BKM Capital Partners': ('https://www.bkmcapitalpartners.com/', 'Newport Beach', '92660', '1701 Quail St, Suite 100'),
 'Redwood West': ('https://www.redwoodwest.com/', 'Newport Beach', '92663', '3388 Via Lido, Second Floor'),
 'Panattoni Development': ('https://www.panattoni.com/', None, None, ''),
 'Shea Properties': ('https://sheaproperties.com/', 'Aliso Viejo', '92656', '130 Vantis, Suite 200'),
 'CIP Real Estate': ('https://www.ciprealestate.com/', 'Irvine', '92612', '19762 MacArthur Blvd, Suite 300'),
 'Passco Companies': ('https://www.passco.com/', 'Irvine', '92614', '2050 Main St, Suite 650'),
 'LBA Logistics': ('https://lbalogistics.com/', 'Irvine', '92612', '3347 Michelson Dr, Suite 200'),
 'RanchHarbor': ('https://ranchharbor.com/', 'Newport Beach', '92660', '1201 Dove St, Suite 500'),
 'Bendetti': ('https://www.bendetti.com/', 'Irvine', '92612', '3333 Michelson Dr, Suite 950'),
 'Bixby Land Company': ('https://bixbycapital.com/', 'Newport Beach', '92660', '1501 Quail St #230'),
 'IRA Capital': ('https://www.iracapital.com/', 'Irvine', '92612', '3121 Michelson Dr, Suite 500'),
 'KBS': ('https://kbs.com/', 'Newport Beach', '92660', '800 Newport Center Dr, Suite 700'),
 'Sage Investco': ('https://sageinvestco.com/', 'Newport Beach', '92660', '4350 Von Karman Ave #200'),
 'Shopoff Realty Investments': ('https://www.shopoff.com/', 'Irvine', '92612', '18565 Jamboree Rd, Suite 200'),
 'Greens Development': ('https://greens.com/focus/development/', 'Irvine', '92618', '16530 Bake Pkwy, Suite 200 (Greens Group)'),
 'Jupiter Holdings': ('https://www.jupiterholdings.com/', 'Newport Beach', '92660', '24 Corporate Plaza, Suite 250'),
 'Mark IV Capital': ('https://markiv.com/', 'Newport Beach', '92660', '4450 MacArthur Blvd, 2nd Floor'),
 'MetroGroup Realty Finance': ('https://www.metrogroupfinance.com/', 'Newport Beach', '92660', '1451 Quail St, Suite 210'),
 'Olen Properties': ('https://olen.com/', None, None, ''),
 'Pacific Castle Management': ('https://pacificcastle.com/', 'Irvine', '92614', '2601 Main St, Suite 900'),
 'Provender Partners': ('https://provenderpartners.com/', 'Newport Beach', '92660', '1600 Newport Center Dr, Suite 140'),
 'Scriba Waldron Capital': ('https://www.scribawaldron.com/', None, None, ''),
 'West Hive Capital': ('https://www.westhivecapital.com/', 'Newport Beach', '92660', '2549 Eastbluff Dr, Suite B211'),
 'Westar Associates': ('https://westarassociates.com/', 'Newport Beach', '92660', '4650 Von Karman Ave (site: Corporate Office)'),
 'Sares Regis Group': ('https://www.sares-regis.com/', 'Newport Beach', '92660', '3501 Jamboree Rd, Suite 3000'),
 'Avenida Partners': ('https://www.avenidapartners.com/', None, None, ''),
 'Sabra Health Care REIT': ('https://sabrahealth.com/', 'Tustin', '92782', '1781 Flight Way'),
 'Pacific Life': ('https://www.pacificlife.com/', None, None, ''),
 'Burnham-Ward Properties': ('https://burnham-ward.com/', 'Newport Beach', '92660', '860 Newport Center Dr, Ste 100'),
 'Avenue Equities': ('https://www.avenue-equities.com/', None, None, ''),
 'City Ventures': ('https://cityventures.com/', None, None, ''),
 '3 Industrial': ('https://3industrial.com/', 'Irvine', '92612', '18650 MacArthur Blvd, Suite 220'),
 'Cress Capital': ('https://www.cresscapital.com/', 'Newport Beach', '92660', '4000 MacArthur Blvd, Suite 600 East Tower'),
 'JH Real Estate Partners': ('https://www.jhrep.com/', 'Newport Beach', '92660', '520 Newport Center Dr, Suite 780'),
 'Surlamer Investments': ('https://www.surlamer.com/', 'Newport Beach', '92660', '4343 Von Karman Ave'),
 'TRC Retail': ('https://trcretail.com/', 'Irvine', '92612', '3333 Michelson Dr, Suite 925'),
 'Khoshbin Company': ('https://www.thekhoshbincompany.com/', 'Costa Mesa', '92626', '3150 Bear St'),
 'Christensen Development': ('https://www.christensendevelopment.com/', None, None, ''),
 '1031 Crowdfunding': ('https://www.1031crowdfunding.com/', 'Irvine', '92614', '2603 Main St #1050'),
 'Kraemer Land Company': ('https://kraemerland.com/', 'Anaheim', '92808', '180 N Riverview Dr, Suite 100'),
 'MCA Realty': ('https://mca-realty.com/', 'Newport Beach', '92660', '1301 Dove St, Suite 650'),
 'Pacifica Hotels': ('https://www.pacificahotels.com/', 'Aliso Viejo', '92656', '39 Argonaut'),
 'Circle Vision': ('https://www.circlevision.com/', None, None, ''),
 'Five Point Holdings': ('https://www.fivepoint.com/', None, None, ''),
 'American Healthcare REIT': ('https://www.americanhealthcarereit.com/', 'Irvine', '92612', '18191 Von Karman Ave, Suite 300'),
 'Strategic Storage Trust': ('https://www.strategicreit.com/', 'Ladera Ranch', '92694', '10 Terrace Rd (Strategic REIT)'),
 'The Bascom Group': ('https://bascomgroup.com/', None, None, ''),
 'Fountainhead Development': ('https://www.fountainheaddev.com/', 'Newport Beach', '92660', '2424 SE Bristol St, Suite 240'),
 'SB Real Estate Partners': ('https://sbrep.com/', None, None, ''),
 'Pendulum Property Partners': ('https://www.pendulumpp.com/', 'Irvine', '92606', 'Suite 140'),
 'Western National Group': ('https://www.wng.com/', None, None, ''),
 'Capstone Commercial Properties': ('https://www.capstonecp.com/', 'Newport Beach', '92660', '14 Corporate Plaza Dr'),
 'Westport Properties': ('https://www.westportproperties.net/', 'Newport Beach', '92660', '660 Newport Center Dr, Suite 1450'),
 'Emerald Real Estate Partners': ('https://emeraldrep.com/', None, None, ''),
 'Mamo Company': ('https://www.mamocompany.com/', 'Santa Ana', '92705', '1823 E 17th St, Suite 120'),
 'Milan Capital Management': ('https://www.milancap.com/', None, None, ''),
 'Cape Point Development': ('https://capepointdev.com/', 'San Clemente', '92672', '1010 S El Camino Real, Suite 200'),
 'Realm Group': ('https://www.realmre.com/', 'Newport Beach', '92660', '1201 Dove St, Suite 520'),
}
firms = hcg.load('firms'); n = 0
for name, (web, city, z, note) in WEB.items():
    f = hcg.find_firm(firms, {'firm_name': name})
    if not f: print('MISSING', name); continue
    rec = dict(firm_name=f['firm_name'], website=web, other_sources=web, found_by='SITE-OC')
    if city:
        if f.get('hq_city') and f['hq_city'] != city: print('HQ change', name, f['hq_city'], '->', city)
        rec.update(hq_city=city, hq_state='CA', _override=True, notes='OC site check: HQ ' + note + ', ' + city + '.')
    r = hcg.upsert_firm(rec, firms, quiet=True)
    if city:
        if not r.get('hq_metro'): r['hq_metro'] = 'OC'
        r['metros']['OC']['hq_zip'] = z; r['verification'] = 'Verified'
    n += 1
hcg.save('firms', firms); print('websites set', n)
