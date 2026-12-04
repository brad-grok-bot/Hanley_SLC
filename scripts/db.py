#!/usr/bin/env python3
"""Tiny JSON store for the HCG SLC multifamily list build.
Usage:
  db.py firm  '<json>'      upsert firm (match on firm_name or alias, case-insensitive); merges found_by/other_sources
  db.py lead  '<json>'      add/merge lead
  db.py src   '<json>'      append source-log row
  db.py run   '<json>'      append run-log row
  db.py promote '<lead name>'  remove lead (after firm confirmed)
  db.py stats
"""
import json, sys, os, re, datetime
D = os.path.join(os.path.dirname(__file__), '..', 'data')
TODAY = datetime.date.today().isoformat()
FIRM_FIELDS = ["firm_id","firm_name","aliases","tier","firm_type","asset_class","multifamily_focus","hq_city","hq_state",
 "utah_presence","utah_locations","size_band_units","aum","size_source","website","source_url","other_sources","found_by",
 "status","parent_company","verification","people_found","notes","last_checked"]

def load(n):
    p = os.path.join(D, n + '.json')
    return json.load(open(p)) if os.path.exists(p) else []
def save(n, rows):
    p = os.path.join(D, n + '.json'); tmp = p + '.tmp'
    json.dump(rows, open(tmp, 'w'), indent=1, ensure_ascii=False); os.replace(tmp, p)
def norm(s):
    s = (s or '').lower()
    s = re.sub(r'[^a-z0-9 ]', ' ', s)
    s = re.sub(r'\b(llc|inc|lp|l p|co|corp|corporation|company|the)\b', ' ', s)
    return ' '.join(s.split())
def splitset(s): return [x.strip() for x in (s or '').split(';') if x.strip()]
def merge_list(a, b):
    out = splitset(a)
    for x in splitset(b):
        if x not in out: out.append(x)
    return '; '.join(out)

def find_firm(rows, rec):
    nm = norm(rec.get('firm_name'))
    for r in rows:  # exact name match wins before any alias matching
        if nm and norm(r['firm_name']) == nm: return r
    keys = {nm} | {norm(a) for a in splitset(rec.get('aliases'))}
    keys.discard('')
    for r in rows:
        rk = {norm(r['firm_name'])} | {norm(a) for a in splitset(r.get('aliases'))}
        if keys & rk: return r
    return None

def upsert_firm(rec):
    rows = load('firms')
    r = find_firm(rows, rec)
    if r is None:
        if not rec.get('source_url') or not rec.get('tier'):
            print('SKIP (not on Firms; new firm needs tier and source_url): ' + rec.get('firm_name', '?'))
            return
        n = max([int(x['firm_id'].split('-')[1]) for x in rows] or [0]) + 1
        r = {f: '' for f in FIRM_FIELDS}; r['firm_id'] = f'SLC-{n:03d}'
        r['status'] = 'Active'; r['verification'] = 'Partial'; r['people_found'] = ''
        rows.append(r); new = True
    else: new = False
    for k, v in rec.items():
        if k in ('found_by', 'other_sources', 'aliases'):
            r[k] = merge_list(r.get(k), v)
        elif k == 'notes' and r.get('notes') and v and v not in r['notes']:
            r['notes'] = r['notes'] + ' | ' + v
        elif v not in (None, ''):
            if k == 'source_url' and r.get('source_url') and r['source_url'] != v:
                r['other_sources'] = merge_list(r.get('other_sources'), v); continue
            r[k] = v
    r['last_checked'] = TODAY
    save('firms', rows)
    print(('NEW ' if new else 'UPD ') + r['firm_id'] + ' ' + r['firm_name'])

def add_lead(rec):
    rows = load('leads')
    for r in rows:
        if norm(r['firm_name']) == norm(rec['firm_name']):
            for k in ('where', 'found_by'): r[k] = merge_list(r.get(k), rec.get(k))
            for k in ('reason', 'notes'):
                if rec.get(k): r[k] = rec[k]
            save('leads', rows); print('UPD lead', r['firm_name']); return
    rec.setdefault('last_checked', TODAY); rows.append(rec); save('leads', rows); print('NEW lead', rec['firm_name'])

def main():
    cmd = sys.argv[1]
    if cmd == 'stats':
        f = load('firms'); from collections import Counter
        print('firms', len(f), Counter(x['tier'] for x in f)); print('leads', len(load('leads'))); print('sources', len(load('source_log'))); return
    if cmd == 'promote':
        rows = [r for r in load('leads') if norm(r['firm_name']) != norm(sys.argv[2])]; save('leads', rows); print('removed lead'); return
    data = json.loads(sys.argv[2])
    if isinstance(data, dict): data = [data]
    for rec in data:
        if cmd == 'firm': upsert_firm(rec)
        elif cmd == 'lead': add_lead(rec)
        elif cmd in ('src', 'run'):
            rows = load('source_log' if cmd == 'src' else 'run_log'); rec.setdefault('date', TODAY); rows.append(rec)
            save('source_log' if cmd == 'src' else 'run_log', rows); print('logged', cmd)
main()
