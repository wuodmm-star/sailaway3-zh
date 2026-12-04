"""Collect strings that act as identifiers in the assets: GameObject names, asset names,
and every string stored in non-text MonoBehaviours (button actions, window ids...).
A single-word code literal that matches one of these is risky to translate."""
import collections
import json
import os
import re
import struct

import UnityPy

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backup')
TEXT = {'Text', 'TextMeshPro', 'TextMeshProUGUI'}
files = sorted(f for f in os.listdir(B) if f.startswith('level') or f.endswith('.assets'))


def strings(raw):
    out, i, n = [], 0, len(raw)
    while i + 4 <= n:
        ln = struct.unpack_from('<i', raw, i)[0]
        if 1 <= ln <= 200 and i + 4 + ln <= n:
            try:
                s = raw[i + 4:i + 4 + ln].decode('utf-8')
            except UnicodeDecodeError:
                s = None
            if s and re.fullmatch(r'[\x20-\x7e]+', s) and re.search('[A-Za-z]', s):
                out.append(s)
                i += 4 + ((ln + 3) & ~3)
                continue
        i += 4
    return out


ids = collections.defaultdict(set)   # string -> kinds
for f in files:
    env = UnityPy.load(os.path.join(B, f))
    sf = env.file
    scripts = {}
    for o in list(sf.objects.values()):
        t = o.type.name
        if t == 'MonoBehaviour':
            try:
                mb = o.read(check_read=False)
                sp = mb.m_Script
                key = (sp.m_FileID, sp.m_PathID)
                if key not in scripts:
                    scripts[key] = sp.read().m_ClassName
                cls = scripts[key]
            except Exception:
                cls = '?'
            if cls in TEXT:
                continue
            for s in strings(o.get_raw_data()):
                ids[s].add('mb:' + cls)
        elif t in ('GameObject', 'Material', 'Texture2D', 'Sprite', 'Mesh', 'AudioClip', 'Shader', 'Font', 'TextAsset', 'AnimationClip', 'MonoScript'):
            raw = o.get_raw_data()
            # object name: for GameObject it's after the component list; just harvest short strings
            for s in strings(raw[:4096] if t != 'GameObject' else raw):
                if len(s) <= 60:
                    ids[s].add(t)
json.dump({k: sorted(v) for k, v in ids.items()}, open('identifiers.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('identifier strings', len(ids))
for w in ('Sky', 'Weather', 'Sea', 'Cancel', 'Save', 'Boat', 'Settings', 'January', 'Monday'):
    print(w, sorted(ids.get(w, []))[:8])
