"""Read a filled entity-trace CSV and propose matches to existing firms / new candidates.

Usage: python3 scripts/import_entity_trace.py handoff/entity_trace_results.csv
Prints a review table; does NOT write to data/ (an agent confirms each match with an opened source first).
"""
import csv, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
firms = json.load(open(os.path.join(ROOT, 'data', 'firms.json')))

def norm(s):
    return re.sub(r'[^a-z0-9 ]', ' ', (s or '').lower())

STOP = {'llc', 'lp', 'inc', 'the', 'group', 'company', 'companies', 'capital', 'partners', 'properties',
        'real', 'estate', 'management', 'holdings', 'investments', 'development', 'residential', 'gp', 'manager'}
index = []
for f in firms:
    names = [f['firm_name']] + [a for a in (f.get('aliases') or '').split(';') if a.strip()]
    toks = {t for n in names for t in norm(n).split() if t not in STOP and len(t) > 2}
    index.append((f, toks))

addr_hint = {}
for f in firms:
    for k in ('notes', 'other_sources'):
        for m in re.finditer(r'\b(\d{2,5} [NSEW]\.? [\w ]{3,30}?(?:St|Street|Blvd|Way|Ave|Dr|Pkwy|Rd)\b)', f.get(k) or '', re.I):
            addr_hint.setdefault(norm(m.group(1))[:18], set()).add(f['firm_name'])

rows = list(csv.DictReader(open(sys.argv[1])))
for r in rows:
    if not any(r.get(c) for c in r if c.startswith('RESULT_')):
        continue
    text = ' '.join(r.get(c, '') for c in ('RESULT_manager_or_member_entities', 'RESULT_registered_agent_entity', 'RESULT_sponsor_firm', 'RESULT_notes'))
    toks = {t for t in norm(text).split() if t not in STOP and len(t) > 2}
    cands = sorted(((len(toks & ft), f['firm_name']) for f, ft in index if toks & ft), reverse=True)[:3]
    addr = norm(r.get('RESULT_principal_business_address', '') + ' ' + r.get('owner_mailing_address', ''))
    amatch = sorted({n for k, v in addr_hint.items() if k and k in addr for n in v})
    print(f"{r['priority']:>3} {r['entity_name'][:40]:40} | sponsor={r.get('RESULT_sponsor_firm','')[:30]:30} | name-match={cands} | addr-match={amatch}")
