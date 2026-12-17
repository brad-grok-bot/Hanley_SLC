#!/usr/bin/env python3
"""OC people hygiene: drop rows people_parse.py takes from OC team pages that are not people at the firm.
Run after every team_pages.py / people_parse.py run on OC (the parser re-creates these from the saved renders).
Kinds: page headings read as names; outside figures shown on a firm page with their own outside title (matched by firm + title
text, so no personal names sit in this committed script)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
HEADINGS = {'Market Officers', 'Value-Add Storage', 'Marketable Securities', 'Healing Ink Tattoos', 'Current Opportunities',
            'Explore Available', 'Loan Information', 'Wasatch Taylormade Builders', 'Distressed Debt',
            'Share Your Goals', 'Third Party Annual', 'Case Studies', 'The Avenue Advantage', 'Transitional Financing', 'Bridge Loans', 'Mbk Companies', 'Regional Teams', 'Western United States', 'Parkview Insights', 'Broadshore Advantage', 'Get In Touch', 'Dynamic Market', 'Patient Enrollment Cap', 'Hollenbeck Terrace', 'Amcal Advantage', 'United States', 'Oakhurst Advisors', 'Los Angeles', 'Past Chair'}
DROP_TITLE = {('Sabra Health Care REIT', 'Cadia Healthcare'),   # tenant-operator executive quoted on the REIT's site
              # operating-partner / JV firm principals listed on the sponsor's partners page (v1.3a)
              ('The Bascom Group', 'Harbor Associates'), ('The Bascom Group', 'Spirit Investment'), ('The Bascom Group', 'Chenco'),
              ('The Bascom Group', 'Premier W'), ('The Bascom Group', 'Reda'), ('The Bascom Group', 'Bg Pea'), ('The Bascom Group', ', Mer'),
              ('The Bascom Group', 'Bascom Northwest'),
              # event speakers from other firms (v1.3a)
              ('Buchanan Street Partners', 'Rimrock'), ('Buchanan Street Partners', 'CBRE'), ('Buchanan Street Partners', 'JLL')}
DROP_EXACT = {('Buchanan Street Partners', 'Capital Markets')}  # speaker list, no firm title


def run():
    names = {f['firm_id']: f['firm_name'] for f in hcg.load('firms')}
    rows = hcg.load('people'); keep = []
    for p in rows:
        fn = names.get(p['firm_id'])
        if p['person_name'] in HEADINGS or any(fn == f and t in p['title'] for f, t in DROP_TITLE) or (fn, p['title'].strip()) in DROP_EXACT: continue
        keep.append(p)
    hcg.save('people', keep)
    print('people', len(rows), '->', len(keep))


if __name__ == '__main__':
    run()
