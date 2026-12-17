#!/usr/bin/env python3
"""OC MF + commercial completeness pass (Hanley, 2026-12-17: lists must cover 'a mix of MF and commercial').
Known OC multifamily, affordable, retail, office/industrial and mixed owners that had little deal-press flow were checked one by
one on their own sites (robots-checked homepage + contact/about; scratch check script, not committed) or in the REB / Registry
archives already on disk. Only firms with an OC HQ, OC office or named OC asset on a source opened here are added.
Not added: Donahue Schriber (TLS certificate mismatch), Alere Property Group, Topa, Highridge Costa, Sandstone (no connection),
Kor Group (403), Tarsadia (site is JS-only, no address), Thompson National Properties (401), Community Development Partners
(no site found), The Muller Company (site describes third-party services only), Waterford site (no connection; firm already in db).
Run after add_crm_firms.py."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
FB = 'MIX-OC'
REG = 'https://theregistrysocal.com/'
REB = 'https://rebusinessonline.com/'

# (name, presence, hq_city, hq_state, zip, oc_city, business_model, asset_classes, source_url, other_sources, website, aliases, notes)
NEW = [
 ('Steadfast Companies', 'HQ', 'Irvine', 'CA', '92612', 'Irvine', 'Owner-Operator; Fund Manager / PE', 'Multifamily',
  'https://steadfastcompanies.com/contact', '', 'https://steadfastcompanies.com/', '',
  'Site: 18100 Von Karman Ave Ste 500, Irvine; apartment communities owned and/or managed.'),
 ('Lyon Living', 'HQ', 'Newport Beach', 'CA', '92660', 'Newport Beach', 'Owner-Operator; Property Manager', 'Multifamily; Retail',
  'https://lyonliving.com/', REG + 'pacific-retail-capital-partners-lyon-living-and-silverpeak-purchase-2mm-sqft-lakewood-center-from-macerich/',
  'https://lyonliving.com/', 'Lyon Management Group',
  'Site: Lyon Management Group, Inc., 4901 Birch St, Newport Beach (apartment communities). Registry (2025-08): JV with Pacific Retail '
  'Capital Partners and Silverpeak bought 2MM SF Lakewood Center from Macerich for $332.1MM.'),
 ('Arnel & Affiliates', 'Office', '', '', '', 'Costa Mesa', 'Owner-Operator; Developer', 'Multifamily; Office; Retail; Industrial',
  'https://arnel.com/', 'https://arnel.com/contact', 'https://arnel.com/', 'Arnel',
  'Site: privately owned diversified RE company (est. 1968), develops and manages residential and commercial property in Southern '
  'California: 20 apartment communities (5,500+ units) and 2MM SF office, retail and industrial. OC: Metro Pointe Business Center '
  '(949 South Coast Dr, Costa Mesa) and Central Pointe Business Centers (Santa Ana). Corporate HQ not labeled on site.'),
 ('Jamboree Housing Corporation', 'HQ', 'Irvine', 'CA', '92614', 'Irvine', 'Public / Nonprofit; Developer', 'Affordable housing',
  'https://www.jamboreehousing.com/', '', 'https://www.jamboreehousing.com/', 'Jamboree Housing',
  'Site: affordable housing developer; 17701 Cowan Ave Ste 200, Irvine.'),
 ('Craig Realty Group', 'HQ', 'Newport Beach', 'CA', '92660', 'Newport Beach', 'Developer; Owner-Operator', 'Retail',
  'https://www.craigrealtygroup.com/contact', '', 'https://www.craigrealtygroup.com/', '',
  'Site: full-service RE development and management company based in Newport Beach (corporate HQ 4100 MacArthur Blvd Ste 100); '
  'outlet centers incl. Outlets at San Clemente.'),
 ('The Koll Company', 'HQ', 'Irvine', 'CA', '92614', 'Irvine', 'Developer; Owner-Operator; Fund Manager / PE', 'Office; Industrial',
  'https://www.koll.com/', '', 'https://www.koll.com/', 'Koll',
  'Site: full-service RE operating company headquartered in Irvine (17755 Sky Park Circle); current strategy value-add industrial '
  'and office acquisitions and Class A/B office and industrial development in nine western states.'),
 ('Dahn Corporation', 'HQ', 'Newport Beach', 'CA', '', 'Newport Beach', 'Developer; Owner-Operator; Syndicator', 'Self-storage; Manufactured housing',
  'https://dahncorporation.com/about', '', 'https://dahncorporation.com/', 'Dahn Corp',
  'Site: private RE development and asset management company headquartered in Newport Beach; 120+ self-storage properties '
  'developed or acquired; also mobile home parks; investor programs.'),
 ('Avenida Partners', 'HQ', 'Newport Beach', 'CA', '', 'Newport Beach', 'Developer', 'Senior housing',
  REB + 'know-what-your-consumers-want-and-expect-advise-active-adult-developers/', REB + 'mcshane-to-build-138-unit-seniors-housing-property-near-nashville-for-avenida-partners/',
  'https://www.avenidapartners.com/', '',
  'Already in db as Newport Beach-based (REB). REB (2024-03): national RE development firm with offices in Newport Beach, CA and Nashville, TN; active adult communities.'),
]

# Existing firms: presence upgrades read off the firm's own site
UPGRADE = [
 ('Related California', 'Office', 'Newport Beach', 'https://www.relatedcalifornia.com/contact',
  'Site regional offices: Orange County, 660 Newport Center Dr Ste 1250, Newport Beach; Related Affordable, 3719 S. Plaza Dr, Santa Ana.'),
]
SIGNALS = [
 ('Lyon Living', 'Growth', '2025-08-26', 'Lyon Living JV (with Pacific Retail Capital Partners, Silverpeak) buys 2MM SF Lakewood Center from Macerich',
  '$332.1MM', REG + 'pacific-retail-capital-partners-lyon-living-and-silverpeak-purchase-2mm-sqft-lakewood-center-from-macerich/'),
]


def run():
    firms = hcg.load('firms'); n = 0
    for name, pres, city, st, z, occity, bm, ac, src, oth, web, al, notes in NEW:
        rec = dict(firm_name=name, metro='OC', presence=pres, hq_city=city, hq_state=st, business_model=bm, asset_classes=ac,
                   source_url=src, other_sources=oth, website=web, aliases=al, found_by=FB, notes='OC MF/commercial check: ' + notes)
        if pres != 'HQ': rec['locations'] = occity
        r = hcg.upsert_firm(rec, firms, quiet=True); n += 1
        oc = r['metros']['OC']
        if z: oc['hq_zip'] = z
        oc['region'] = hcg.city_region(occity, 'OC')
        if pres == 'HQ' and st == 'CA': r['hq_metro'] = 'OC'
        r['verification'] = 'Verified'
    for name, pres, city, url, note in UPGRADE:
        r = hcg.upsert_firm(dict(firm_name=name, metro='OC', presence=pres, locations=city, _override=True, other_sources=url,
                                 notes='OC office (site): ' + note), firms, quiet=True)
        r['metros']['OC']['region'] = hcg.city_region(city, 'OC'); r['metros']['OC']['local_team'] = 'Yes'
    hcg.save('firms', firms)
    by = {f['firm_name']: f for f in firms}
    sig = hcg.load('signals')
    for fname, typ, d, head, amt, url in SIGNALS:
        hcg.add_signal(dict(firm_id=by[fname]['firm_id'], signal_type=typ, date=d, headline=head, amount=amt, source_url=url,
                            found_by='REG-OC'), sig, quiet=True)
    hcg.save('signals', sig)
    print('OC MF/commercial pass: new or updated', n, '| upgrades', len(UPGRADE))


if __name__ == '__main__':
    run()
