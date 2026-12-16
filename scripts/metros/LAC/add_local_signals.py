#!/usr/bin/env python3
"""LA County (LAC) build, step 7b: BD signals from LA Business Journal real estate headlines + excerpts (work/LAC/wp_labj.json),
since 2024-12-16. Paywalled: headline and public excerpt only. Rows cite the post by a unique title/excerpt substring.
REB-sourced deals already in signals (reb_signals.py) are not repeated here."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, 'scripts')); import hcg
LABJ = json.load(open(os.path.join(ROOT, 'work', 'LAC', 'wp_labj.json')))
FB = 'LABJ-LAC'

# (firm, type, cite, amount, headline override or None)
ROWS = [
 ('Eagle Partners', 'Growth', 'Eagle Partners Acquires', '$71M', None),
 ('Hackman Capital Partners', 'Exit / Sale', 'Hackman Capital Sells a Culver', '$30M', None),
 ('Hackman Capital Partners', 'Exit / Sale', 'Hackman Loses Culver', '', 'Hackman loses control of former Sony Pictures Animation campus, Culver City'),
 ('Regent Properties', 'New project', 'Regent Plans 303', '', 'Regent Properties files plans for 303 homes on 19-acre Valley Village site'),
 ('J.P. Morgan Asset Management', 'Growth', 'J.P. Morgan Pays', '$176.5M', None),
 ('Welltower', 'Growth', 'Welltower Pays', '$230.3M', None),
 ('Decron Properties', 'Growth', 'Decron Pays $114M', '$114M', None),
 ('Jamison Properties', 'New project', 'Pair Team Up', '', 'Jamison and Kennedy Wilson team up on 4,000+ affordable units (ground-up + office conversions)'),
 ('Kennedy-Wilson', 'New project', 'Pair Team Up', '', 'Kennedy Wilson and Jamison team up on 4,000+ affordable units (ground-up + office conversions)'),
 ('Kennedy-Wilson', 'Growth', 'Kennedy Wilson Makes', '$237M', None),
 ('MDNI Group', 'Growth', 'MDNI Wins', '$26M', None),
 ('SoLa Impact', 'Capital raise', 'SoLa Impact Lands', '$105M', 'SoLa Impact closes $105M bond financing backed by 14 affordable properties'),
 ('MJW Investments', 'Capital raise', 'MJW Debuts', '$75M-$100M', 'MJW Investments launches first fund (student housing), $75M-$100M target'),
 ('Stockdale Capital Partners', 'Hiring', 'Stockdale Capital Scales', '', 'Stockdale Capital: surge in senior-level hires, upcoming fund'),
 ('Arselle Investments', 'New project', 'Firms Pair Up to Start Acquisition', '$500M', 'Arselle Investments and Amoroso Cos. launch Amonte Living MF acquisition platform (up to $500M)'),
 ('Ascent Developer Solutions', 'Hiring', 'Ascent Enters', '', 'Ascent Developer Solutions hires EVP of CRE strategies; enters manufactured housing'),
 ('Logos Faith Development', 'Capital raise', 'Logos Faith Nabs', '$11M', None),
 ('Ashkenazy Acquisition Corp.', 'Exit / Sale', 'Cedars Seizes', '$270M', 'Ashkenazy sells Beverly Connection to Cedars-Sinai (~$270M)'),
 ('Ashkenazy Acquisition Corp.', 'Growth', 'Ashkenazy Buys Neiman', '', None),
 ('Concord Capital Partners', 'Growth', 'Concord Capital Lands', '$79M', None),
 ('The Bascom Group', 'Growth', 'Apartment Complex Sells for $127', '$127M', 'Bascom Group buys Highridge Apartments, Rancho Palos Verdes (257u)'),
 ('Brixton Capital', 'Growth', 'Brixton Picks Up', '$100M', None),
 ('Phillips Edison & Co.', 'Growth', 'Retail Center in San Gabriel Valley', '$26M', None),
 ('Lincoln Property Company', 'New project', 'Developers Score $132.7', '$132.7M', 'Lincoln Property Co. and McCourt Partners get $132.7M loan to restart Culver City multifamily'),
 ('McCourt Partners', 'New project', 'Developers Score $132.7', '$132.7M', 'Lincoln Property Co. and McCourt Partners get $132.7M loan to restart Culver City multifamily'),
 ('Uncommon Developers', 'Growth', 'Exclusive: Newmark Closes', '$210M', None),
 ('Dedeaux Properties', 'New project', 'Dedeaux Properties Looks', '', 'Dedeaux Properties builds north and east of LA for industrial demand'),
 ('KPC Development Co.', 'New project', 'KPC Seeks Hotel', '', 'KPC Development and Lendlease seek LA hotel tax break to finish Oceanwide Plaza hotel'),
]

# Targeted leadership / M&A pass on top LA firms (pages opened 2026-12-16): (firm, type, date, headline, url)
NEWS = [
 ('Kilroy Realty', 'Leadership change', '2026-08-11', 'Kilroy CFO Jeffrey Kuehling departs; CIO Eliott Trencher interim CFO; CFO search retained with Russell Reynolds (8-K Ex. 99.1)',
  'https://www.sec.gov/Archives/edgar/data/1025996/000119312526344730/d64354dex991.htm'),
 ('Hudson Pacific Properties', 'Leadership change', '2026-12-07', 'Hudson Pacific names Shawn McGarry and Chris Pearson co-COOs',
  'https://finviz.com/news/430890/hudson-pacific-properties-appoints-shawn-mcgarry-and-chris-pearson-as-co-chief-operating-officers'),
 ('Jamison Properties', 'Leadership change', '2026-04-16', 'Garrett Lee named CEO of Jamison, succeeding Jaime Lee (CEO since 2020)', 'https://en.koreadaily.com/?p=64603'),
 ('Kennedy-Wilson', 'M&A', '2026-06-16', 'Kennedy Wilson completes take-private with Fairfax and senior management (~$1.65B)',
  'https://ir.kennedywilson.com/press-releases/2026/06-16-2026-134216957'),
 ('TruAmerica Multifamily', 'Leadership change', '2025-10-17', 'TruAmerica executive promotions incl. Noah Hochman to CIO',
  'https://www.multifamilydive.com/news/truamerica-promotions-executive-apartment-acquisitions/803146/'),
]


def url(k):
    h = [o for o in LABJ if k in o['title'] + ' ' + o['excerpt']]
    if len(h) != 1: raise SystemExit(f'cite {k!r}: {len(h)} matches')
    return h[0]


def run():
    firms = hcg.load('firms'); by = {f['firm_name']: f['firm_id'] for f in firms}; sig = hcg.load('signals'); n = 0
    for firm, typ, cite, amt, head in ROWS:
        if not typ: continue
        if firm not in by: raise SystemExit('no firm ' + firm)
        o = url(cite)
        hcg.add_signal(dict(firm_id=by[firm], signal_type=typ, date=o['date'][:10], headline=head or o['title'], amount=amt,
                            source_url=o['url'], found_by=FB), sig, quiet=True); n += 1
    for firm, typ, dt, head, u in NEWS:
        hcg.add_signal(dict(firm_id=by[firm], signal_type=typ, date=dt, headline=head, amount='', source_url=u, found_by='NEWS-LAC'), sig, quiet=True); n += 1
    hcg.save('signals', sig); print('LABJ + news signals', n)


if __name__ == '__main__':
    run()
