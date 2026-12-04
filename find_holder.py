"""Find which objects (type / script class) hold the given strings. Usage: find_holder.py "str" ..."""
import os
import sys

import UnityPy

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backup')
needles = [a.encode('utf-8') for a in sys.argv[1:]]
for f in sorted(x for x in os.listdir(B) if x.startswith('level') or (x.endswith('.assets') and not x.startswith('global'))):
    blob = open(os.path.join(B, f), 'rb').read()
    if not any(n in blob for n in needles):
        continue
    sf = UnityPy.load(os.path.join(B, f)).file
    for o in sf.objects.values():
        raw = o.get_raw_data()
        hit = [n.decode() for n in needles if n in raw]
        if not hit:
            continue
        cls = ''
        if o.type.name == 'MonoBehaviour':
            try:
                cls = o.read(check_read=False).m_Script.read().m_ClassName
            except Exception:
                cls = '?'
        print(f, o.type.name, cls, o.path_id, hit, len(raw))
