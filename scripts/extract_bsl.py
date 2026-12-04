import sys, json, re
from bs4 import BeautifulSoup
out = []
for line in open(sys.argv[1]):
    url, f = line.split()
    try: html = open(f, encoding='utf-8', errors='ignore').read()
    except: continue
    s = BeautifulSoup(html, 'html.parser')
    m = s.find('meta', property='article:published_time')
    date = m['content'][:10] if m else ''
    t = s.find('h1'); title = t.get_text(' ', strip=True) if t else ''
    body = s.find(class_=re.compile('entry-content|td-post-content|post-content|article-content'))
    if body is None: body = s.find('article') or s
    for x in body(['script','style','noscript']): x.decompose()
    text = ' '.join(p.get_text(' ', strip=True) for p in body.find_all(['p','li','h2','h3']))
    tags = [a.get_text(strip=True) for a in s.select('a[rel=tag]')]
    out.append(dict(url=url, date=date, title=title, text=text, tags=tags))
json.dump(out, open(sys.argv[2], 'w'))
print(len(out), sum(1 for o in out if o['date']), sum(1 for o in out if len(o['text'])>500))
