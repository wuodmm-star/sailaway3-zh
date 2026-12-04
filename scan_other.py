"""List display-looking strings held by MonoBehaviour classes that patch_scenes does not touch."""
import collections
import json
import os
import re
import struct

import UnityPy

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backup')
DONE = {'Text', 'TextMeshPro', 'TextMeshProUGUI', 'UIButton', 'UIMenuItem', 'UIToggle', 'Button', 'Toggle', 'UIWindow', 'UIListbox'}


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


res = collections.defaultdict(list)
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
        if cls in DONE:
            continue
        ss = [s for s in strings(o.get_raw_data()) if re.match(r'[A-Z]', s) and not re.search(r'[_/\\<>{}=]|\.[a-z]{2,4}$', s) and len(s) < 200]
        if ss:
            for s in ss:
                if s not in res[cls]:
                    res[cls].append(s)
json.dump(res, open('scan_other.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for c, ss in sorted(res.items(), key=lambda x: -len(x[1])):
    sp = [s for s in ss if ' ' in s]
    print(c, len(ss), 'with-space', len(sp), json.dumps(sp[:8], ensure_ascii=False))
