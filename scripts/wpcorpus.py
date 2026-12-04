#!/usr/bin/env python3
"""wpcorpus.py SITE OUT.json "term1" "term2" ... : pull WP REST posts (2021+) matching each search term into a corpus."""
import sys, json, subprocess, re, html, os
site, out = sys.argv[1], sys.argv[2]
corpus = {o['url']: o for o in (json.load(open(out)) if os.path.exists(out) else [])}
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36'
for term in sys.argv[3:]:
    page, n = 1, 0
    while page <= 20:
        u = f"https://{site}/wp-json/wp/v2/posts/?search={term.replace(' ', '%20')}&per_page=100&page={page}&after=2021-01-01T00:00:00&_fields=date,link,title,content"
        r = subprocess.run(["curl", "-sL", '-m', '60', '-A', UA, u], capture_output=True, text=True)
        try: data = json.loads(r.stdout)
        except Exception: print('ERR', term, page, r.stdout[:200]); break
        if not isinstance(data, list) or not data: break
        for p in data:
            t = re.sub(r'<[^>]+>', ' ', p['content']['rendered']); t = html.unescape(re.sub(r'\s+', ' ', t))
            corpus[p['link']] = dict(url=p['link'], date=p['date'][:10], title=html.unescape(p['title']['rendered']), text=t)
            n += 1
        if len(data) < 100: break
        page += 1
    print(f'{site} "{term}": {n} posts')
json.dump(list(corpus.values()), open(out, 'w'))
print('corpus size', len(corpus))
