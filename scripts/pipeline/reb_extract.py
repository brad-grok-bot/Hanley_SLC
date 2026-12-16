#!/usr/bin/env python3
"""Step 1b (large metros, added for LA): turn work/METRO/reb_metro.json into a candidate-firm table so curation can be done
region by region instead of reading every post. It does NOT add firms; it prints candidates for a human/agent to review.

For each post it extracts
  - "based" mentions: "<City>-based <Firm>", "<City>, Calif.-based <Firm>", "<Firm>, a <City>-based ...", "<Firm> is based in <City>"
  - title actors: the subject of the title before Acquires/Buys/Sells/Breaks Ground/Receives/Completes/Plans/... (brokers/lenders dropped)
  - role words in the text (buyer/seller/developer/owner/borrower/sponsor) followed by a capitalised name
  - the property city (title "in <City>") mapped to the metro's sub-region (metros/METRO.json "regions")
Out: work/METRO/reb_candidates.json  and  reb_candidates_<region>.txt (HQ candidates by HQ region; out-of-area actors by deal region)
Usage: reb_extract.py METRO [--since 2022-01-01]"""
import json, os, re, sys, collections
from common import hcg, metro, wdir
code = sys.argv[1]; since = sys.argv[sys.argv.index('--since') + 1] if '--since' in sys.argv else '2000-01-01'
m = metro(code); out = wdir(code)
d = json.load(open(os.path.join(out, 'reb_metro.json')))
CITIES = sorted(m['cities'], key=len, reverse=True)
CITY_RX = '|'.join(re.escape(c) for c in CITIES)
REG = lambda c: hcg.city_region(c, code) if c else ''
BROKER = re.compile(r"^(Marcus & Millichap|JLL|CBRE|Colliers|Newmark|Cushman|Kidder Mathews|Lee & Associates|Northmarq|Berkadia|IPA|Institutional Property Advisors|"
                    r"Walker & Dunlop|Eastdil|Hanley Investment|NAI|Avison Young|Matthews|Greystone|Lument|Bellwether|Hunt|SRS|Stream Realty|Savills|"
                    r"Gantry|George Smith|Mission Capital|Ackman-Ziff|Meridian Capital|Berkadia|Tri Commercial|Voit|Hughes Marino|Coldwell|Keller Williams|"
                    r"Sperry|Cresa|Freddie Mac|Fannie Mae|Capital One|Wells Fargo|JPMorgan|Bank of|"
                    r"Ballard|Beverly Hills Bancorp|Paragon|Granite Commercial|Northpoint|KW Commercial|Blueprint|Dekel|Faris Lee|Progressive Real Estate|"
                    r"Kidder|Investors Real Estate|Wilshire Holding|Nelson Partners|Matthews Real Estate|The Boulder Group|Stan Johnson|Hanley|Lee Associates|"
                    r"Newmark Knight|Cushman & Wakefield|Marcus|Mohr|HFF|Holliday Fenoglio|Berkeley Point|Draper and Kramer|Bellwether|KeyBank|"
                    r"Hunt Real Estate Capital|Ziegler|Lancaster Pollard|Dwight|Thorofare|PCCP|Starwood Mortgage|Rialto|ACORE)\b")
VERB = r"(?:Acquires?|Buys?|Purchases?|Sells|Divests|Breaks Ground|Break Ground|Receives?|Secures?|Obtains?|Completes?|Plans|Proposes|Begins|Starts|Opens|Launches|Unveils|Delivers|Tops Out|Develops?|to Develop|Wins|Closes|Recapitalizes|Refinances|Signs|Expands|Debuts|Raises|Forms|Agrees)"
TITLE_ACTOR = re.compile(r"^(.{3,90}?)\s+" + VERB + r"\b")
NAME = r"((?:[A-Z][\w'’.&-]*|of|and|&|the|de|la)(?:\s+(?:[A-Z][\w'’.&-]*|of|and|&|de|la|LLC|LP|Inc\.?|Co\.)){0,6})"
BASED1 = re.compile(r"\b(" + CITY_RX + r")(?:, Calif(?:ornia|\.)?)?-based\s+(?:(?:real estate|investment|private equity|development|developer|owner|operator|firm|company|investor|private|family|multifamily|industrial|retail|office|hospitality|commercial|capital|asset|management|apartment|housing|nonprofit|affordable|seniors?|self-storage|developer and|owner and|owner,|operator and|investment firm|investment manager|fund manager|REIT|vertically integrated|integrated)\s+){0,5}" + NAME)
BASED2 = re.compile(NAME + r",\s+(?:an?|the)\s+(?:[\w-]+\s+){0,3}?(" + CITY_RX + r")(?:, Calif(?:ornia|\.)?)?-based")
BASED3 = re.compile(NAME + r",?\s+(?:which|who)?\s*(?:is|are)\s+(?:headquartered|based)\s+in\s+(" + CITY_RX + r")")
ROLE = re.compile(r"\b(buyer|seller|developer|owner|borrower|sponsor|purchaser|acquirer)(?:s)?(?:,| is| was|:)?\s+(?:the\s+)?(?:[\w-]+\s+){0,3}?" + NAME)
JUNK = re.compile(r"^(The|A|An|This|That|In|At|Los Angeles|California|Southern California|LLC|Inc|Calif|Local|Private|Undisclosed|Joint Venture|Partnership|"
                  r"Entity|Affiliate|Investor|Developer|Seller|Buyer|Owner|Borrower|Two|Three|Four|Five|Family|Fund|Group|Partners|Capital|Developers?|Investors?)$", re.I)
def clean(n):
    n = re.sub(r"\s+(has|have|had|is|was|were|and|of|the|LLC|LP|Inc\.?)$", '', (n or '').strip(' ,.;:'))
    n = re.sub(r"^(?:an?|the|an affiliate of|affiliates? of|entity doing business as|entities affiliated with)\s+", '', n, flags=re.I)
    n = re.sub(r"\s+(?:has|have|is|was|recently|announced|plans|will|in|on|for|to)\b.*$", '', n)
    return n.strip(' ,.;:')
def ok(n): return 3 <= len(n) <= 60 and not JUNK.match(n) and not BROKER.match(n) and n[0].isupper() and not re.match(r'^(Calif|Los|Southern|North|South|East|West)\b$', n)
def prop_city(t):
    x = re.search(r"\bin (?:the )?(?:Metro |Greater )?(" + CITY_RX + r")\b", t)
    return x.group(1) if x else ''
C = collections.defaultdict(lambda: dict(n=0, based=collections.Counter(), roles=collections.Counter(), regions=collections.Counter(), idx=[], ex=''))
for i, o in enumerate(d):
    if o['date'] < since: continue
    t = o['title']; txt = o['text'][:2500]; pc = prop_city(t) or prop_city(txt[:400]); pr = REG(pc)
    found = {}
    a = TITLE_ACTOR.match(t)
    if a:
        for part in re.split(r",\s*| and |\s+&\s+(?=[A-Z][a-z]+\s+(?:Capital|Partners|Group|Properties|Development|Companies|Investments|Realty|Holdings|Ventures))", a.group(1)):
            p = clean(part)
            if ok(p): found.setdefault(p, set()).add('title-actor')
    for rx, ni, ci in ((BASED1, 2, 1), (BASED2, 1, 2), (BASED3, 1, 2)):
        for x in rx.finditer(t + ' . ' + txt):
            n = clean(x.group(ni))
            if ok(n): found.setdefault(n, set()).add('based:' + x.group(ci))
    for x in ROLE.finditer(txt):
        n = clean(x.group(2))
        if ok(n) and len(n.split()) >= 2: found.setdefault(n, set()).add(x.group(1).lower())
    for n, tags in found.items():
        c = C[n]; c['n'] += 1; c['idx'].append(i)
        for tg in tags:
            if tg.startswith('based:'): c['based'][tg[6:]] += 1
            else: c['roles'][tg] += 1
        if pr: c['regions'][pr] += 1
        if not c['ex']: c['ex'] = f"[{i}] {o['date']} {t[:120]}"
firms = hcg.load('firms')
rows = []
for n, c in C.items():
    hit = hcg.find_firm(firms, dict(firm_name=n))
    hq = c['based'].most_common(1)[0][0] if c['based'] else ''
    rows.append(dict(name=n, posts=c['n'], hq_city=hq, hq_region=REG(hq), based=dict(c['based']), roles=dict(c['roles']),
                     deal_regions=dict(c['regions']), idx=c['idx'][:12], example=c['ex'], in_db=hit['firm_name'] if hit else ''))
rows.sort(key=lambda r: (-r['posts'], r['name']))
json.dump(rows, open(os.path.join(out, 'reb_candidates.json'), 'w'), indent=0, ensure_ascii=False)
groups = collections.defaultdict(list)
for r in rows:
    if r['hq_region']: groups['HQ ' + r['hq_region']].append(r)
    elif r['deal_regions']: groups['DEALS ' + max(r['deal_regions'], key=r['deal_regions'].get)].append(r)
    else: groups['UNPLACED'].append(r)
for g, rs in groups.items():
    fn = os.path.join(out, 'reb_candidates_' + re.sub(r'\W+', '_', g).strip('_') + '.txt')
    with open(fn, 'w') as fh:
        for r in rs:
            fh.write(f"{r['posts']:3d} {r['name'][:44]:44} hq={r['hq_city'][:16]:16} roles={','.join(f'{k}{v}' for k, v in r['roles'].items())[:40]:40} "
                     f"deals={','.join(f'{k[:8]}{v}' for k, v in r['deal_regions'].items())[:40]} idx={r['idx'][:6]} {'DB:' + r['in_db'] if r['in_db'] else ''}\n")
    print(f'{g:45} {len(rs):4d} -> {fn}')
print(len(rows), 'candidate names from', len(d), 'posts')
