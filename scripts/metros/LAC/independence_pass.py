#!/usr/bin/env python3
"""LA County (LAC) build, independence pass (2026-12-16, after Hanley's rule: every metro list lives on its own and is built
separately, so nothing is left off a list because another metro's list already has it).

1. Region placement. LA-city firms with no address defaulted to Central LA. Placed here only with a source: EDGAR address, the
   firm's own site (rendered), or the neighborhood named in LABJ/REB. The rest now show as 'LA city, area not confirmed'
   (config region_unconfirmed) instead of a guessed Central LA.
2. Square House Capital: its own site lists only 15 West 38th St, New York; the LA tie was a 2022 REB "LA-based" mention and an
   Austin deal. Site wins: HQ New York, no LA presence (kept in db).
3. Independent LA check of national firms that came into the db from the SLC build (office_check covered only firms with a
   website). Added only with an opened page. Not confirmed (left out, listed as gaps): Greystar (newsroom page renders no text),
   Clarion Partners (address only on LoopNet, a CoStar site: not used), Stos Partners (San Diego), Alliance Residential.
4. CRM flag on every list: CRM companies matched to SLC/other firms get on_hanley_list 'In CRM' too (reviewed matches; excluded
   as ambiguous: Reserve Capital Partners vs Property Reserve, Clear Capital LLC, Warmington)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
FB = 'INDEP-LAC'

PLACE = {  # firm: (region, hq_zip or '', note)
 'CIM Group': ('Central LA', '', 'Region: EDGAR business address 4700 Wilshire Blvd (Mid-Wilshire).'),
 'Decron Properties': ('Central LA', '90048', 'Region: firm site contact page, 6222 Wilshire Blvd Ste 400, Los Angeles 90048.'),
 'Jamison Properties': ('Central LA', '', 'Region: LABJ "Koreatown-based".'),
 'Jamison Services': ('Central LA', '', 'Region: LABJ "Koreatown-based".'),
 'Praxis Development Group': ('Central LA', '', 'Region: LABJ "Mid-City-based".'),
 'Visionary Developments': ('Central LA', '', 'Region: LABJ "Echo Park-based".'),
 'Hankey Investment Co.': ('Central LA', '', 'Region: directory address 4751 Wilshire Blvd (Koreatown); HQ still unconfirmed on a primary source.'),
 'Gelt Venture Partners': ('San Fernando Valley & North County', '', 'Region: Tarzana per press coverage.'),
}

# (name, presence, locations, source_url, region, verification, note)
NATIONAL = [
 ('Wood Partners', 'Office', 'Los Angeles', 'https://www.woodpartners.com/office/los-angeles/', 'Westside', 'Verified',
  'Site: Los Angeles office, 8929 S. Sepulveda Blvd Ste 308, Los Angeles 90064.'),
 ('Mill Creek Residential', 'Office', 'Los Angeles', 'https://millcreekplaces.com/Ryan-Guthrie/', 'LA city, area not confirmed', 'Verified',
  "Site team page: Senior Managing Director of Development for Mill Creek's Los Angeles office (no street address on the page)."),
 ('PGIM Real Estate', 'Office', 'Los Angeles', 'https://www.pgim.com/us/en/financing/private-credit/working-with-us/locations-regions/los-angeles',
  'Westside', 'Partial',
  'PGIM Los Angeles office, 2029 Century Park East Ste 860 (Century City), founded 2008; page is PGIM private credit, real estate staffing there not confirmed on an opened page.'),
 ('The Richman Group', 'Portfolio only', 'Los Angeles (DTLA); Wilmington',
  'https://prnewswire.com/news-releases/the-richman-group-affordable-housing-corp-opens-largest-housing-development-for-unhoused-in-la-302183216.html',
  '', 'Partial',
  'LIHTC developer/syndicator: Weingart Tower 1, 275u for formerly unhoused, DTLA (2024-06); Las Palmas, 53u supportive housing, Wilmington (2024-10). LA office not confirmed.'),
]
RICHMAN_2 = 'https://prnewswire.com/news-releases/the-richman-group-and-brilliant-corners-announce-grand-opening-of-las-palmas-apartments-302264875.html'

CRM_OTHER = ['Preserve Partners', 'Artemis Real Estate Partners', 'Progress Residential', 'Greystar', 'Bridge Investment Group',
             'Clarion Partners', 'Blue Field Capital', 'Property Reserve', 'Laguna Point Properties', 'Fort Street Partners',
             'NorthRock Companies', 'Peak Capital Partners', 'Silver Lands Management', 'Restore Utah', 'PGIM Real Estate',
             'Lowe Property Group', 'Larry H. Miller Real Estate', 'GEM Realty Capital', 'Westcore', 'Pacific Industrial',
             'Six Ridge Partners']


def addnote(f, note):
    if note not in (f.get('notes') or ''): f['notes'] = ((f.get('notes') or '') + ' | ' + note).strip(' |')


def run():
    firms = hcg.load('firms'); by = {f['firm_name']: f for f in firms}
    for name, (reg, z, note) in PLACE.items():
        f = by[name]; f['metros']['LAC']['region'] = reg
        if z: f['metros']['LAC']['hq_zip'] = z
        addnote(f, note); f['found_by'] = hcg.merge_list(f.get('found_by'), FB)
    sq = by['Square House Capital']
    sq.update(hq_city='New York', hq_state='NY', hq_metro=hcg.presence_metro('New York', 'NY'))
    sq['metros'].pop('LAC', None); sq['other_sources'] = hcg.merge_list(sq.get('other_sources'), 'https://www.squarehousecapital.com/')
    addnote(sq, 'Site lists only 15 West 38th St, New York (2026-12); 2022 REB "LA-based" superseded; no LA asset found -> off the LA list.')
    for name, pres, loc, src, reg, ver, note in NATIONAL:
        f = by[name]; d = f['metros'].setdefault('LAC', {})
        d.update(presence=pres, local_team='Yes' if pres != 'Portfolio only' else 'No', locations=loc)
        if reg: d['region'] = reg
        f['other_sources'] = hcg.merge_list(f.get('other_sources'), src + ('; ' + RICHMAN_2 if name == 'The Richman Group' else ''))
        f['found_by'] = hcg.merge_list(f.get('found_by'), FB); addnote(f, 'LAC: ' + note)
        if f.get('verification') != 'Verified' or ver == 'Verified': f['verification'] = f.get('verification') if f.get('verification') == 'Verified' else ver
    for name in CRM_OTHER:
        f = by[name]; v = f.get('on_hanley_list') or ''
        if 'In CRM' not in v: f['on_hanley_list'] = (v + '; In CRM') if v else 'In CRM'
    hcg.save('firms', firms)
    print('placed', len(PLACE), '| national LA adds', len(NATIONAL), '| CRM flags on other lists', len(CRM_OTHER),
          '| total In CRM', sum(1 for f in firms if 'In CRM' in (f.get('on_hanley_list') or '')))


if __name__ == '__main__':
    run()
