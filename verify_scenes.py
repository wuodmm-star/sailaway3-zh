"""Compare patched game files against the backup, object by object."""
import os
import re
import sys

import UnityPy

D = r'F:\SteamLibrary\steamapps\common\Sailaway III\Sailaway III Windows desktop 64-bit_Data'
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backup')
files = sys.argv[1:] or sorted(f for f in os.listdir(B) if f.startswith('level') or (f.endswith('.assets') and not f.startswith('global')))
CJK = re.compile('[\u4e00-\u9fff]'.encode('utf-8').decode('utf-8'))
tot_changed = tot_bad = 0
for f in files:
    a = UnityPy.load(os.path.join(B, f)).file
    b = UnityPy.load(os.path.join(D, f)).file
    if set(a.objects) != set(b.objects):
        print(f, 'OBJECT SET DIFFERS')
        tot_bad += 1
        continue
    changed = bad = 0
    for pid, oa in a.objects.items():
        ob = b.objects[pid]
        ra, rb = oa.get_raw_data(), ob.get_raw_data()
        if oa.type != ob.type or oa.class_id != ob.class_id:
            bad += 1
        elif ra != rb:
            changed += 1
            if oa.type.name != 'MonoBehaviour' or not CJK.search(rb.decode('utf-8', 'ignore')):
                bad += 1
            # header (GameObject ptr, enabled, script ptr, name) must be untouched
            elif ra[:28] != rb[:28]:
                bad += 1
    same_size = os.path.getsize(os.path.join(B, f)) == os.path.getsize(os.path.join(D, f))
    print(f'{f:24s} objects {len(a.objects):6d} changed {changed:4d} bad {bad}  externals_same {a.externals == b.externals if hasattr(a, "externals") else "?"}  unity {b.unity_version}')
    tot_changed += changed
    tot_bad += bad
print('TOTAL changed', tot_changed, 'bad', tot_bad)
