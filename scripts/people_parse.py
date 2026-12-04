"""Parse rendered/fetched team-page text for asset-management people.
Usage: python3 scripts/people_parse.py DIR [DIR...]  -> JSON to stdout {fid: {am:[...], stand:[...]}}"""
import os, re, json, glob, sys
T = re.compile(r'asset manag|portfolio manag|head of asset|asset & portfolio|asset and portfolio|asset officer|asset manager', re.I)
NAME = r"(?:[A-Z][a-zA-Z\.'\-]+(?: [A-Z]\.?)?(?: [A-Z][a-zA-Z\.'\-]+){1,2}|[A-Z][A-Z\.'\-]+(?: [A-Z]\.?)?(?: [A-Z][A-Z\.'\-]+){1,2})"
NM = re.compile('^' + NAME + r"(?:,? (?:CPA|CFA|CCIM|MBA|Jr\.|III|II|CAM|CPM|JD|J\.D\.))*$")
SAME = re.compile('^(' + NAME + r')\s*[,|\-–—]\s*(.{3,90})$')
STAND = re.compile(r'(oversee|oversees|overseeing|leads|lead|manages|managing|responsible for|heads|directs)[^.]{0,80}(asset management|portfolio management)', re.I)
BAD = re.compile(r'^(Board|Investment|Property|Read|Press|Our|Private|Prop|CRE|Wealth|Advisory|Alliance|Wasatch|Highland|Chief|Value|Meet|See|View|Learn|Asset|Portfolio|Senior|Executive|Managing|Vice|Director|President|Development|Acquisitions|Contact|Home|About|Team)\b')
out = {}
for root in sys.argv[1:]:
    for d in sorted(glob.glob(os.path.join(root, 'SLC-*'))):
        fid = os.path.basename(d); am, st = set(), set()
        for p in glob.glob(d + '/*.txt'):
            lines = [l.strip() for l in open(p, errors='ignore').read().split('\n')]
            url = lines[0]
            for i, l in enumerate(lines[1:], 1):
                m = SAME.match(l)
                if m and T.search(m.group(2)) and not BAD.match(m.group(1)):
                    am.add((m.group(1), m.group(2), url)); continue
                if T.search(l) and len(l) < 110:
                    for j in (i - 1, i + 1, i - 2, i - 3):
                        if 0 < j < len(lines) and NM.match(lines[j]) and not T.search(lines[j]) and not BAD.match(lines[j]):
                            am.add((lines[j], re.sub(r'^(he/him|she/her|they/them)\s+', '', l), url)); break
                if STAND.search(l) and len(l) > 60:
                    first = l.split()[0]
                    for j in range(i - 1, max(0, i - 8), -1):
                        if NM.match(lines[j]) and not BAD.match(lines[j]):
                            st.add((lines[j], l[:220], url)); break
        if am or st:
            out.setdefault(fid, {'am': [], 'stand': []})
            out[fid]['am'] += sorted(am); out[fid]['stand'] += sorted(st)
print(json.dumps(out, indent=0))
