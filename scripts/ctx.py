#!/usr/bin/env python3
"""ctx.py corpus.json "Name1|alt" "Name2" ... -> best snippets (prefers apartment/unit context)"""
import json, sys, re
NOUT = 1
d = json.load(open(sys.argv[1]))
KW = re.compile(r'apartment|units|multifamily|multi-family|residential|homes|housing|rental|townhome', re.I)
for name in sys.argv[2:]:
    pat = re.compile(r'\b(?:' + name + r')\b')
    hits = []
    for o in d:
        t = o['text']
        for m in pat.finditer(t):
            s = t[max(0, m.start()-90): m.end()+130]
            score = len(KW.findall(s))
            hits.append((score, o['date'], o['url'], s.replace('\n', ' ')))
    hits.sort(key=lambda x: (-x[0], x[1]), reverse=False)
    seen = set(); out = []
    for h in sorted(hits, key=lambda x: (-x[0], -int(x[1][:4] or 0))):
        if h[2] in seen: continue
        seen.add(h[2]); out.append(h)
        if len(out) == NOUT: break
    print(f'### {name}  [{len(set(h[2] for h in hits))} posts]')
    for h in out: print(f'  {h[1]} {h[2]}\n    ...{h[3]}...')
