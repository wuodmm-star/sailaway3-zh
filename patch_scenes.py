"""Replace UI text in scene/asset files with Chinese (reads backup, writes game dir).

Only MonoBehaviours whose script class is a text-bearing UI component are touched.
Strings are Unity-serialized: int32 length + UTF-8 bytes + pad to 4.
Usage: patch_scenes.py [file ...]   (default: all level*/sharedassets*/resources)
"""
import json
import os
import re
import struct
import sys

import UnityPy

D = r'F:\SteamLibrary\steamapps\common\Sailaway III\Sailaway III Windows desktop 64-bit_Data'
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backup')
CLASSES = {'Text', 'TextMeshPro', 'TextMeshProUGUI', 'UIButton', 'UIMenuItem', 'UIToggle', 'Button', 'Toggle', 'UIWindow', 'UIListbox'}

table = {}
for i in range(1, 6):
    for line in open(f'out/s{i:02d}.tsv', encoding='utf-8'):
        e, _, z = line.rstrip('\n').partition('\t')
        if z and z != '-':
            table[json.loads(e)] = z.replace('\\n', '\n').replace('\\t', '\t')
# code-table phrases may also appear as scene labels
for k, v in json.load(open('zh-CN_table.json', encoding='utf-8')).items():
    if len(k.split()) >= 2 and not re.search(r'\[[A-Za-z_]+\]', k):
        table.setdefault(k, v)


TEXT_ONLY = json.load(open('s06_text_only.json', encoding='utf-8'))
TEXT_CLASSES = {'Text', 'TextMeshPro', 'TextMeshProUGUI'}
# dropdown options: only translate strings the code cannot compare against
# (i.e. not present as a code literal), plus phrases patched identically in metadata
_LITS = set(json.load(open('literals.json', encoding='utf-8')))
LISTBOX = {k: v for k, v in {**TEXT_ONLY, **json.load(open('s07_listbox.json', encoding='utf-8'))}.items() if k not in _LITS}

OTHER = json.load(open('s09_other.json', encoding='utf-8'))
CLASSES |= set(OTHER)
WINDOW = {**table, **TEXT_ONLY, **json.load(open('s08_windows.json', encoding='utf-8'))}


def rewrite(raw: bytes, table=table, skip_first=False):
    out = bytearray()
    i, n, changed, k = 0, len(raw), 0, 0
    while i + 4 <= n:
        ln = struct.unpack_from('<i', raw, i)[0]
        if 2 <= ln <= 4000 and i + 4 + ln <= n:
            try:
                s = raw[i + 4:i + 4 + ln].decode('utf-8')
            except UnicodeDecodeError:
                s = None
            if s is not None and re.search(r'[A-Za-z]{2}', s) and not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', s):
                padded = (ln + 3) & ~3
                k += 1
                if s in table and not (skip_first and k == 1):
                    nb = table[s].encode('utf-8')
                    out += struct.pack('<i', len(nb)) + nb + b'\0' * (((len(nb) + 3) & ~3) - len(nb))
                    changed += 1
                else:
                    out += raw[i:i + 4 + padded]
                i += 4 + padded
                continue
        out += raw[i:i + 4]
        i += 4
    out += raw[i:]
    return bytes(out), changed, k


files = sys.argv[1:] or sorted(f for f in os.listdir(B) if f.startswith('level') or (f.endswith('.assets') and not f.startswith('global')))
total = 0
for f in files:
    env = UnityPy.load(os.path.join(B, f))
    sf = env.file
    scripts, n_obj, n_str = {}, 0, 0
    for o in list(sf.objects.values()):
        if o.type.name != 'MonoBehaviour':
            continue
        try:
            mb = o.read(check_read=False)
            sp = mb.m_Script
            key = (sp.m_FileID, sp.m_PathID)
            if key not in scripts:
                scripts[key] = sp.read().m_ClassName
            cls = scripts[key]
        except Exception:
            continue
        if cls not in CLASSES:
            continue
        raw = o.get_raw_data()
        if cls == 'UIWindow':
            # [internal id, display title]: never touch the id; a lone string is a title only if multiword
            _, _, k = rewrite(raw, {})
            if k == 2:
                new, c, _ = rewrite(raw, WINDOW, skip_first=True)
            elif k == 1:
                new, c, _ = rewrite(raw, {a: b for a, b in WINDOW.items() if ' ' in a})
            else:
                new, c = raw, 0
        elif cls in OTHER:
            new, c, _ = rewrite(raw, OTHER[cls])
        else:
            new, c, _ = rewrite(raw, {**table, **TEXT_ONLY} if cls in TEXT_CLASSES else ({**table, **LISTBOX} if cls == 'UIListbox' else table))
        if c:
            o.set_raw_data(new)
            n_obj += 1
            n_str += c
    if n_str:
        n_before = len(sf.objects)
        data = sf.save()
        # verify: reload from bytes, object count matches
        chk = UnityPy.load(data)
        assert len(chk.file.objects) == n_before
        open(os.path.join(D, f), 'wb').write(data)
    print(f'{f:24s} objects {n_obj:4d} strings {n_str:4d}', flush=True)
    total += n_str
print('total strings replaced', total)
