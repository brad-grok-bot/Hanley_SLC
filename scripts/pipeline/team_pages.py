#!/usr/bin/env python3
"""Step 3a: render team/leadership pages of LOCAL firms (HQ or Office in METRO) that have a website and no render yet,
using headless Chromium (scripts/pw_team.js stops on any bot wall), then parse names+titles into the People table.
Usage: team_pages.py METRO [--limit N]     Renders go to work/METRO/pw/<firm_id>/; blocked sites are listed for the notes."""
import json, os, subprocess, sys
from common import hcg, metro, wdir, ROOT, ai_disallowed
code = sys.argv[1]; metro(code); lim = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else 999
pw = wdir(code, 'pw')
todo = [dict(id=f['firm_id'], url=f['website']) for f in hcg.load('firms')
        if hcg.is_local(f, code) and f['website'] and not os.path.isdir(os.path.join(pw, f['firm_id']))][:lim]
skip = [t for t in todo if ai_disallowed(t['url'])]
if skip:
    print('robots.txt disallows AI agents, skipped:', ', '.join(t['url'] for t in skip))
    todo = [t for t in todo if t not in skip]
json.dump(todo, open(os.path.join(wdir(code), 'pw_todo.json'), 'w'))
print('rendering', len(todo), 'firm sites')
if todo:
    subprocess.run(['node', os.path.join(ROOT, 'scripts', 'pw_team.js'), os.path.join(wdir(code), 'pw_todo.json'), pw], timeout=3600)
subprocess.run([sys.executable, os.path.join(ROOT, 'scripts', 'pipeline', 'people_parse.py'), pw])
