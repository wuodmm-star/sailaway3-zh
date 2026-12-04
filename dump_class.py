"""Dump the strings held by MonoBehaviours of the given script classes (from backup).
Usage: dump_class.py Class[,Class...] -> prints JSON list of [file, class, [strings]]"""
import json
import os
import re
import struct
import sys

import UnityPy

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backup')
want = set(sys.argv[1].split(','))


def strings(raw):
    out, i, n = [], 0, len(raw)
    while i + 4 <= n:
        ln = struct.unpack_from('<i', raw, i)[0]
        if 2 <= ln <= 4000 and i + 4 + ln <= n:
            try:
                s = raw[i + 4:i + 4 + ln].decode('utf-8')
            except UnicodeDecodeError:
                s = None
            if s is not None and re.search(r'[A-Za-z]{2}', s) and not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', s):
                out.append(s)
                i += 4 + ((ln + 3) & ~3)
                continue
        i += 4
    return out


res = []
for f in sorted(x for x in os.listdir(B) if x.startswith('level') or (x.endswith('.assets') and not x.startswith('global'))):
    sf = UnityPy.load(os.path.join(B, f)).file
    scripts = {}
    for o in sf.objects.values():
        if o.type.name != 'MonoBehaviour':
            continue
        try:
            sp = o.read(check_read=False).m_Script
            key = (sp.m_FileID, sp.m_PathID)
            if key not in scripts:
                scripts[key] = sp.read().m_ClassName
            cls = scripts[key]
        except Exception:
            continue
        if cls in want:
            ss = strings(o.get_raw_data())
            if ss:
                res.append([f, cls, ss])
json.dump(res, open('dump_' + sys.argv[1].replace(',', '_') + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(res))
