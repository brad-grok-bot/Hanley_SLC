#!/usr/bin/env python3
"""SD people hygiene: drop rows people_parse.py takes from SD team pages that are not people at the firm.
Run after every team_pages.py / people_parse.py run on SD (the parser re-creates these from the saved renders).
Kinds: page headings read as names; affiliate-firm titles shown on a sponsor's page; a wrong-domain render (matched by firm, title
text or source domain, so no personal names sit in this committed script)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
HEADINGS = {'Apply Now', 'Tishman Speyer', 'Transform Your', 'Core Competencies', 'Elevated Investing', 'Elevation Land',
            'Human Resources', 'Responsible Investing', 'Sunroad Enterprises', 'Greatness Follows Passion', 'Pepperdine University'}
DROP_TITLE_IN = {('Breakthrough Properties', 'Aliment Capital'),   # sister-firm title on the Breakthrough page
                 ('LLJ Ventures', 'LM Capital Group'),             # affiliate firm title
                 ('StepStone Group Real Estate', 'Private Equity')}  # StepStone's PE platform, not its real estate team
# manchesterfinancial.com is a wealth-advisory firm, not Manchester Financial Group (the developer): its site was set in error
# (verify_sites.py no longer sets it) and every row read from it is dropped.
DROP_SOURCE = ('manchesterfinancial.com',)


def run():
    names = {f['firm_id']: f['firm_name'] for f in hcg.load('firms')}
    rows = hcg.load('people'); keep = []
    for p in rows:
        fn = names.get(p['firm_id'])
        if p['person_name'] in HEADINGS and fn and hcg.is_local(next(f for f in FIRMS if f['firm_id'] == p['firm_id']), 'SD'): continue
        if any(fn == f and t in (p.get('title') or '') for f, t in DROP_TITLE_IN): continue
        if any(d in (p.get('source_url') or '') for d in DROP_SOURCE): continue
        keep.append(p)
    hcg.save('people', keep)
    print('people', len(rows), '->', len(keep))


FIRMS = hcg.load('firms')
if __name__ == '__main__':
    run()
