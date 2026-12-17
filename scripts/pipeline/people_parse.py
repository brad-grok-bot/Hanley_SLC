#!/usr/bin/env python3
"""Step 3b (people layer): parse saved firm-site text (team / leadership / about pages) for named people in target functions
(C-suite, asset management, acquisitions, capital markets / IR, finance, portfolio / fund mgmt).
Stores name + title + source page only. No emails, phones, or LinkedIn.
Usage: people2.py ROOT [ROOT...]   (each ROOT holds <id>/*.txt; first line of each txt = page URL)
       ids may be v1 'SLC-xxx' (mapped via db/v1_id_map.json) or v2 'HCG-xxxx'."""
import os, re, sys, json, glob, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import hcg

TITLE = re.compile(r"\b(chief|ceo|cfo|coo|cio|cto|president|founder|co-founder|managing partner|managing director|managing member|"
                   r"principal|partner|vice president|\bvp\b|svp|evp|director|head of|asset manag|portfolio manag|acquisition|"
                   r"investment|capital markets|investor relations|controller|finance|financial|treasurer|fund manag|chairman)\b", re.I)
REJECT_T = re.compile(r"property manag|leasing|community manag|maintenance|marketing|human resources|\bhr\b|recruit|office manag|"
                      r"administrative|assistant to|receptionist|construction manag|superintendent|architect|design|it director|"
                      r"\bsales\b|customer|engineer|operations manager|resident|board of directors|advisory board|director of operations", re.I)
W = r"[A-Z][a-z]+(?:[-'][A-Z]?[a-z]+)?"
NAME = re.compile(rf"^(?:Dr\.\s)?{W}(?:\s[A-Z]\.)?(?:\s(?:{W}|Mc[A-Z][a-z]+|Mac[A-Z][a-z]+|O'[A-Z][a-z]+|De[A-Z][a-z]+)){{1,2}}(?:,?\s(?:Jr\.|Sr\.|II|III|IV|CPA|CFA|MBA|CCIM|JD|J\.D\.|CAIA))*$")
STOPW = set('''About Team Our Leadership Meet Contact Home Investors Investor Portfolio Properties Careers News Press Learn More Read
View Bio Full Strategy Strategies Services Company Executive Senior Management Board Directors Founders Partners People Who We Are
Salt Lake City Utah Park Asset Acquisitions Development Capital Real Estate Group Investment Investments Fund Funds Login Portal
Privacy Policy Terms Close Menu Open Search Next Previous Back Featured Communities Apartments Residential Commercial Industrial
Office Retail Hospitality Multifamily Mission Vision Values History Culture Approach Process Track Record Overview
General Counsel Chief Officer Financial Operations Firm Private Equity Work With Us Join Management Director President Partner
Principal Founder Accounting Finance Legal Compliance Technology Services Vice Managing Associate Analyst Manager Controller
Markets Relations Acquisition Head Executive Chairman Member Staff Department Corporate Marketing Leasing Construction'''.split())


def is_name(s):
    s = s.strip()
    if not NAME.match(s) or len(s) > 40: return False
    words = re.findall(r"[A-Za-z']+", s)
    if any(w in STOPW for w in words): return False
    return True


def is_title(s):
    s = s.strip()
    return (3 <= len(s) <= 90 and TITLE.search(s) and not REJECT_T.search(s) and not re.search(r'[.!?]\s|https?:|@|\d{3}', s)
            and not DEGREE.search(s))


DEGREE = re.compile(r"bachelor|master'?s|\bb\.?s\.?\b|\bm\.?b\.?a\.? (from|in)|university|college|degree|graduated|closes \$|announces", re.I)
FOREIGN = re.compile(r"\b(EMEA|UK|U\.K\.|Europe|European|Asia|APAC|Australia|Japan|Ireland|Spain|Germany|London|Canada|India|China|Latin America)\b")
UNIQUE = re.compile(r"^(chief executive officer|ceo|chief financial officer|cfo|chief operating officer|coo|chief investment officer|cio|president|founder and chairman|chairman|founder & ceo|founder and ceo)$", re.I)


CAPS = re.compile(r"^[A-Z][A-Z'\-]+(?: [A-Z]\.)?(?: [A-Z][A-Z'\-]+){1,2}$")


ACR = {'CEO', 'CFO', 'COO', 'CIO', 'CTO', 'CAO', 'CCO', 'SVP', 'EVP', 'VP', 'LLC', 'IR', 'II', 'III', 'IV', 'CPA', 'CFA', 'MBA', 'USA', 'US'}
def tc(s):  # title-case an ALL-CAPS line, keeping acronyms
    return ' '.join(w if w.strip('.,&()') in ACR else w.title() for w in s.split())


def parse_file(path):
    lines = [l.strip() for l in open(path, errors='ignore').read().split('\n')]
    url = lines[0] if lines and lines[0].startswith('http') else ''
    out = set()
    L = lines[1:]
    for i, l in enumerate(L):
        if not l: continue
        m = re.match(r"^(.{5,40}?)\s*(?:,|\||–|—|-)\s+(.{3,90})$", l)
        if m and is_name(m.group(1)) and is_title(m.group(2)):
            out.add((m.group(1).strip(), m.group(2).strip())); continue
        nm = l.title() if CAPS.match(l) else l  # ALL-CAPS name lines (several SLC sites); v1.3a
        if is_name(nm):
            j = i + 1
            while j < len(L) and not L[j]: j += 1  # renders often put a blank line between name and title; v1.3a
            if j < len(L) and is_title(L[j]) and not is_name(L[j].title() if CAPS.match(L[j]) else L[j]):
                t = tc(L[j]) if L[j].isupper() else L[j]
                out.add((nm, re.sub(r'^(he/him|she/her|they/them)\s+', '', t, flags=re.I).rstrip(':').strip()))
    return url, out


def main(roots):
    idmap = json.load(open(os.path.join(hcg.D, 'v1_id_map.json')))
    firms = {f['firm_id']: f for f in hcg.load('firms')}
    people = hcg.load('people')
    before = len(people); per = collections.Counter(); seen = set()
    for root in roots:
        for d in sorted(glob.glob(os.path.join(root, '*'))):
            fid = os.path.basename(d); fid = idmap.get(fid, fid)
            if fid not in firms: continue
            found = {}
            for p in sorted(glob.glob(d + '/*.txt')):
                url, pairs = parse_file(p)
                for nm, t in pairs:
                    found.setdefault(nm, (t, url))
            if len(found) > 40:  # a directory page of property staff, not a leadership page - skip noisy firms
                print('SKIP noisy', fid, firms[fid]['firm_name'], len(found)); continue
            tcount = collections.Counter(t.lower() for t, u in found.values())
            local = any(hcg.is_local(firms[fid], m) for m in (firms[fid].get('metros') or {}))
            for nm, (t, url) in found.items():
                if UNIQUE.match(t.strip()) and tcount[t.lower()] > 1: continue  # misaligned layout: one unique title on many names
                if FOREIGN.search(t): continue
                func, sen = hcg.classify_title(t)
                if not local and sen not in ('Founder / Principal', 'C-suite', 'Head / EVP-SVP'): continue  # out-of-market firms: decision makers only
                if func in ('Other', 'Development'): continue
                if (fid, nm) in seen: continue
                seen.add((fid, nm))
                hcg.upsert_person(dict(firm_id=fid, person_name=nm, title=t, function=func, seniority=sen, source_url=url,
                                       notes='site parse'), people, quiet=True)
                per[fid] += 1
    hcg.save('people', people)
    print('people', before, '->', len(people), '| firms with new rows', len(per))
    return per


if __name__ == '__main__':
    main(sys.argv[1:])
