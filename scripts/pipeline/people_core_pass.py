#!/usr/bin/env python3
"""Step 6b (Hanley v1.1): second pass over saved team pages for BD-core titles only (COO, CEO/President, owner, founder,
principal, managing partner), with a wider name<->title window (+/-3 lines), and real titles for 'Executive Officer (SEC Form D)'
names found on the firm's own site. Prints candidates and saves work/core_pass_candidates.json. Do NOT bulk --apply on a new
metro without review: page headings and mismatched layouts slip through (SLC: ~25 of 43 kept). Apply reviewed rows with hcg.upsert_person.
Usage: people_core_pass.py ROOT [ROOT...] [--apply]   (ROOT holds <firm id>/*.txt, first line = page URL; v1 SLC ids mapped)"""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import hcg
import importlib.util as _u  # load the pipeline parser explicitly (scripts/people_parse.py is the old v1 parser)
_sp = _u.spec_from_file_location('pp', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'people_parse.py'))
_pp = _u.module_from_spec(_sp); _sp.loader.exec_module(_pp)
is_name, REJECT_T, DEGREE = _pp.is_name, _pp.REJECT_T, _pp.DEGREE
CORE = re.compile(r"chief operating|\bcoo\b|chief executive|\bceo\b|^president\b|[,&/] ?president\b|founder|owner|^principal\b|managing partner|managing member", re.I)
apply = '--apply' in sys.argv; roots = [a for a in sys.argv[1:] if a != '--apply']
idmap = json.load(open(os.path.join(hcg.D, 'v1_id_map.json')))
firms = {f['firm_id']: f for f in hcg.load('firms')}; people = hcg.load('people')
have = {(p['firm_id'], hcg.norm(p['person_name'])): p for p in people}
generic = {(p['firm_id'], p['person_name']) for p in people if p['title'].startswith('Executive Officer (SEC Form D)')}
def ok_title(t):
    return 3 <= len(t) <= 80 and CORE.search(t) and not REJECT_T.search(t) and not DEGREE.search(t) and 'vice president' not in t.lower() \
        and not re.search(r'[.!?]\s|https?:|@|\d{3}|\b(our|we|he|she|his|her|their)\b', t, re.I)
cands = []
for root in roots:
    for d in sorted(glob.glob(os.path.join(root, '*'))):
        fid = idmap.get(os.path.basename(d), os.path.basename(d))
        if fid not in firms: continue
        for p in sorted(glob.glob(d + '/*.txt')):
            L = [l.strip() for l in open(p, errors='ignore').read().split('\n')]; url = L[0] if L and L[0].startswith('http') else ''
            L = L[1:]
            for i, t in enumerate(L):
                if not ok_title(t) or is_name(t): continue
                best = None
                for dist in (1, 2, 3):
                    for j in (i - dist, i + dist):
                        if 0 <= j < len(L) and is_name(L[j]) and not ok_title(L[j]): best = L[j]; break
                    if best: break
                if not best: continue
                k = (fid, hcg.norm(best)); cur = have.get(k)
                if cur and not cur['title'].startswith('Executive Officer (SEC Form D)'): continue
                cands.append((fid, best, t, url, 'retitle Form D' if cur else 'new'))
seen = set(); out = []
for c in cands:
    if (c[0], c[1]) in seen: continue
    seen.add((c[0], c[1])); out.append(c)
for fid, nm, t, url, why in out: print(f"{why:15} {firms[fid]['firm_name'][:28]:28} | {nm:24} | {t[:60]}")
print(len(out), 'candidates')
json.dump(out, open(os.path.join(os.path.dirname(hcg.D), 'work', 'core_pass_candidates.json'), 'w'), indent=0)
if apply:
    for fid, nm, t, url, why in out:
        hcg.upsert_person(dict(firm_id=fid, person_name=nm, title=t, source_url=url, notes='core-title pass (v1.1)',
                               function=hcg.classify_title(t)[0], seniority=hcg.classify_title(t)[1]), people, quiet=True)
    hcg.save('people', people); print('applied')
