#!/usr/bin/env python3
"""Step 2a: pull Western/Texas/etc. Real Estate Business (rebusinessonline.com) posts for a metro via the public WordPress API.
Usage: reb_pull.py METRO [--after 2021-01-01]
Out: work/METRO/reb_corpus.json (all hits), reb_metro.json (filtered to the metro), reb_review.txt (date-desc, numbered, key sentences)
The numbering in reb_review.txt is what the curated add-firms script refers to ([i] = index in reb_metro.json)."""
import json, re, sys, subprocess, html
from common import metro, wdir, BROWSER_UA
code = sys.argv[1]; after = sys.argv[sys.argv.index('--after') + 1] if '--after' in sys.argv else '2021-01-01'
m = metro(code); out = wdir(code)
corpus = {}
for term in m['reb']['search_terms']:
    page, n = 1, 0
    while page <= 20:
        u = f"https://{m['reb']['site']}/wp-json/wp/v2/posts/?search={term.replace(' ', '%20')}&per_page=100&page={page}&after={after}T00:00:00&_fields=date,link,title,content"
        r = subprocess.run(['curl', '-sL', '-m', '60', '-A', BROWSER_UA, u], capture_output=True, text=True)
        try: data = json.loads(r.stdout)
        except Exception: print('ERR', term, page, r.stdout[:150]); break
        if not isinstance(data, list) or not data: break
        for p in data:
            t = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', p['content']['rendered'])))
            corpus[p['link']] = dict(url=p['link'], date=p['date'][:10], title=html.unescape(p['title']['rendered']), text=t)
            n += 1
        if len(data) < 100: break
        page += 1
    print(f'"{term}": {n} posts')
json.dump(list(corpus.values()), open(f'{out}/reb_corpus.json', 'w'))
rx = re.compile(m['reb']['filter_regex'])
d = sorted([o for o in corpus.values() if rx.search(o['title']) or rx.search(o['text'][:1500])], key=lambda o: o['date'], reverse=True)
json.dump(d, open(f'{out}/reb_metro.json', 'w'))
K = re.compile(r'\b(buyer|seller|developer|owner|sponsor|borrower|acquired|purchased|sold|based|headquartered)\b', re.I)
with open(f'{out}/reb_review.txt', 'w') as fh:
    for i, o in enumerate(d):
        fh.write(f"[{i}] {o['date']} {o['title']}\n")
        for s in [s for s in re.split(r'(?<=[.!?])\s+', o['text'])[:12] if K.search(s)][:2]: fh.write('   - ' + s[:260] + '\n')
print(f'{code}: corpus {len(corpus)}, metro posts {len(d)} -> {out}/reb_review.txt')
