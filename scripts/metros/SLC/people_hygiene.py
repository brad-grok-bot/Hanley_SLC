#!/usr/bin/env python3
"""SLC people hygiene: drop rows people_parse.py takes from team pages that are not people at the firm.
Run after every team_pages.py / people_parse.py run on SLC (the parser re-creates these from the saved renders).
Kinds: page headings and buttons read as names; board / advisory figures shown with an outside title."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
HEADINGS = {'Property Oversight', 'Wasatch Taylormade Build', 'Operational Excellence', 'Morgan Stanley Bank', 'Define Your Profile',
            'Your First Step', 'Building Engineer', 'Regional Teams', 'Check It Out'}
TITLE_DROP = ('SkyWest', 'Board Treasurer', 'Board Secretary', 'Board Chair', 'Board Member')  # outside / board-only titles


def run():
    rows = hcg.load('people'); keep = []
    for p in rows:
        if p['person_name'] in HEADINGS: continue
        if any(p['title'].startswith(t) or t in p['title'] for t in TITLE_DROP[:1]) or p['title'].startswith(TITLE_DROP[1:]): continue
        keep.append(p)
    hcg.save('people', keep)
    print('people', len(rows), '->', len(keep))


if __name__ == '__main__':
    run()
