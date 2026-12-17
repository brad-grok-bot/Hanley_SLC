#!/usr/bin/env python3
"""OC step 3b: SEC EDGAR business addresses (submissions JSON, cached in work/_edgar) as HQ evidence for OC public filers.
scripts/pipeline/edgar_filers.py OC (SIC list by state) found KBS REIT III, CareTrust and Linkhome (brokerage tech: excluded);
the rest were looked up by ticker. Ensign Group (San Juan Capistrano) is a skilled-nursing operator, not counted."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
E = lambda cik: f'https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}'
ROWS = [  # firm, CIK, EDGAR business address
 ('KBS', '0001482430', '800 Newport Center Drive, Newport Beach 92660 (KBS Real Estate Investment Trust III)'),
 ('CareTrust REIT', '0001590717', '24901 Dana Point Harbor Dr, Suite A200, Dana Point 92629'),
 ('Sabra Health Care REIT', '0001492298', '1781 Flight Way, Tustin 92782'),
 ('Sunstone Hotel Investors', '0001295810', '15 Enterprise, Aliso Viejo 92656'),
 ('American Healthcare REIT', '0001632970', '18191 Von Karman Avenue, Irvine 92612'),
 ('Five Point Holdings', '0001574197', '2000 FivePoint, 4th Floor, Irvine 92618'),
]
firms = hcg.load('firms')
for name, cik, addr in ROWS:
    f = hcg.find_firm(firms, dict(firm_name=name))
    r = hcg.upsert_firm(dict(firm_name=f['firm_name'], metro='OC', presence='HQ', other_sources=E(cik), found_by='EDGAR-OC',
                             notes=f'EDGAR business address: {addr}.'), firms, quiet=True)
    r['metros']['OC']['hq_zip'] = addr.split()[-1].strip(')') if addr.split()[-1][:1] == '9' else addr.split(' (')[0].split()[-1]
    r['verification'] = 'Verified'
hcg.save('firms', firms); print('EDGAR firms', len(ROWS))
