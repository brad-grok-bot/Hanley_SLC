#!/usr/bin/env python3
"""Asset-class completeness from the firm's own site (Hanley, 2026-12-17: lists must show the mix of MF and commercial).
Most asset classes were first set from one or two deals, so diversified owners look single-class. This reads the rendered pages
already saved by team_pages.py (work/METRO/pw/<firm_id>/pw_*.txt: homepage, about, team, portfolio) for LOCAL firms and adds an
asset class when strict phrases for it appear at least MIN_HITS times. It never removes a class. Phrases are chosen to avoid
'our office', 'retail investors', 'industrial-strength' and similar false hits. Prints every change; writes only with --apply.
Reviewed false hits go in metros/METRO_asset_mix_reject.json. Lender-only firms are skipped.
Usage: asset_mix.py METRO [--apply] [--firms "A|B"]"""
import glob, os, re, sys
from common import hcg, metro, wdir, ROOT
code = sys.argv[1]; metro(code); APPLY = '--apply' in sys.argv
ONLY = set(sys.argv[sys.argv.index('--firms') + 1].split('|')) if '--firms' in sys.argv else None
MIN_HITS = 2
PAT = {
 'Multifamily': r'\b(multi-?family|apartment (communities|community|homes|buildings|properties|portfolio)|rental (communities|housing|apartments)|residential (communities|rental))\b',
 'Affordable housing': r'\b(affordable (housing|rental|apartments|communities)|LIHTC|low-income housing)\b',
 'Senior housing': r'\b(senior (housing|living)|seniors housing|assisted living|memory care|active adult)\b',
 'Student housing': r'\bstudent (housing|living)\b',
 'Office': r'\b(office (buildings?|properties|property|campus(es)?|assets|portfolio|parks?|towers?|projects?|developments?|investments?)|class[- ]a office|creative office)\b',
 'Medical office': r'\b(medical office|MOBs?\b|healthcare real estate)',
 'Industrial': r'\b(industrial (properties|property|buildings?|parks?|assets|portfolio|real estate|development|outdoor storage)|logistics (properties|facilities|centers?|buildings?|parks?)|warehouses?|distribution (centers?|facilities|buildings?)|last[- ]mile)\b',
 'Retail': r'\b(shopping (centers?|malls?)|retail (centers?|properties|property|assets|portfolio|real estate|developments?|space)|grocery[- ]anchored|neighborhood (shopping )?centers?|outlet (centers?|malls?)|strip (centers?|malls?))\b',
 'Hospitality': r'\b(hotels? (properties|portfolio|investments?|developments?|assets|ownership)|hospitality (properties|assets|real estate|portfolio|investments?|development)|(boutique|full-service|select-service|luxury|lifestyle) hotels?)\b',
 'Self-storage': r'\bself[- ]storage\b',
 'Mixed-use': r'\bmixed[- ]use\b',
 'Data center': r'\bdata cent(er|re)s?\b',
}
NEG = r'retail (investors?|capital|clients|distribution|platform|channel|brokerage)|resort-style|hotel-style'
SKIP_URL = r'/(team|our-team|people|leadership|executive|management-team|staff|bios?|principals|news|press|blog|insights|media|articles?)\b'
HITS = {'Data center': 3, 'Hospitality': 2}  # per-class minimum where stray mentions are common
import json
RJ = os.path.join(ROOT, 'metros', f'{code}_asset_mix_reject.json')
REJECT = json.load(open(RJ)) if os.path.exists(RJ) else {}  # {"Firm": ["Class", ...]} reviewed false hits
firms = hcg.load('firms'); changed = 0
for f in firms:
    if not hcg.is_local(f, code) or (ONLY and f['firm_name'] not in ONLY): continue
    if (f.get('business_model') or '').strip() in ('Lender / Debt Fund',): continue  # lenders list every type they lend on
    files = sorted(glob.glob(os.path.join(wdir(code, 'pw'), f['firm_id'], 'pw_*.txt')))
    if not files: continue
    # team bios list past employers; news pages describe other firms' deals
    files = [fn for fn in files if not re.search(SKIP_URL, open(fn, encoding='utf-8', errors='ignore').readline(), re.I)]
    text, first_url = '', {}
    for fn in files:
        raw = open(fn, encoding='utf-8', errors='ignore').read(); url, _, body = raw.partition('\n')
        body = re.sub(NEG, ' ', body, flags=re.I); text += '\n' + body
        for k, p in PAT.items():
            if k not in first_url and re.search(p, body, re.I): first_url[k] = url
    have = [a.strip() for a in (f.get('asset_classes') or '').split(';') if a.strip()]
    add = [k for k, p in PAT.items() if k not in have and k not in REJECT.get(f['firm_name'], [])
           and len(re.findall(p, text, re.I)) >= HITS.get(k, MIN_HITS)]
    if not add: continue
    changed += 1
    print(f"{f['firm_name'][:40]:40} | had: {'; '.join(have)[:45]:45} | +{'; '.join(add)} | {first_url[add[0]][:70]}")
    if APPLY:
        f['asset_classes'] = '; '.join(have + add)
        f['notes'] = ((f.get('notes') or '') + f" | Asset classes added from own site ({code} asset_mix): {'; '.join(add)}").lstrip(' |')
        srcs = [first_url[k] for k in add]
        f['other_sources'] = hcg.merge_list(f.get('other_sources'), '; '.join(dict.fromkeys(srcs)))
print(code, 'firms with added classes:', changed, '(applied)' if APPLY else '(dry run)')
if APPLY: hcg.save('firms', firms)
