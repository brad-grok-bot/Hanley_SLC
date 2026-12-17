#!/usr/bin/env python3
"""LA County (LAC) people hygiene: drop rows people_parse.py takes from team pages that are not people at the firm.
Run after every team_pages.py / people_parse.py run (the parser re-creates these from the saved renders).
Kinds: page headings read as names; board members / community figures shown on a firm page with their outside title;
duplicate spellings of a person already kept (Angela M. Aman, Percy Vaz)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
HEADINGS = {'Additional Resources', 'All Projects', 'Frequently Asked Questions', 'Global Organization', 'Recent Posts',
            'Supplier Diversity', 'Transaction Value', 'Wealth Solutions', 'Rising Offices'}
# (firm, person): outside board/community figures and duplicate spellings
DROP = {('Kilroy Realty', 'Daryl J. Carter'), ('Kilroy Realty', 'Jolie A. Hunt'), ('Majestic Realty Co.', 'Jane Taylor'),
        ('Kilroy Realty', 'Angela Aman'), ('AMCAL Housing', 'Percival Vaz')}
# board-officer titles on nonprofit people pages (board, not staff); match on firm + exact title, no names
DROP_TITLE = {('Abode Communities', 'Treasurer'), ('Abode Communities', 'Secretary')}


def run():
    names = {f['firm_id']: f['firm_name'] for f in hcg.load('firms')}
    rows = hcg.load('people'); keep = []
    for p in rows:
        if p['person_name'] in HEADINGS or (names.get(p['firm_id']), p['person_name']) in DROP or (names.get(p['firm_id']), p['title'].strip()) in DROP_TITLE: continue
        keep.append(p)
    hcg.save('people', keep)
    print('people', len(rows), '->', len(keep))


if __name__ == '__main__':
    run()
