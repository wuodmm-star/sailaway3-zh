"""Replace string literals in global-metadata.dat (IL2CPP v39) with Chinese.

Reads the ORIGINAL from the backup, writes the patched file to the game folder.
The new literal data blob is appended at the end; the index table is rewritten
in place, and the header (offset, size) of the data section is updated.
Single-word literals are skipped: they are often used as identifiers/keys.
"""
import json
import os
import re
import struct
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backup', 'il2cpp_data', 'Metadata', 'global-metadata.dat')
DST = r'F:\SteamLibrary\steamapps\common\Sailaway III\Sailaway III Windows desktop 64-bit_Data\il2cpp_data\Metadata\global-metadata.dat'

table = json.load(open('zh-CN_table.json', encoding='utf-8'))
code_keys = set()
for i in range(1, 12):
    for line in open(f'out/b{i:02d}.tsv', encoding='utf-8'):
        e, _, z = line.rstrip('\n').partition('\t')
        if z and z != '-':
            code_keys.add(json.loads(e))


EXTRA = {'Land/sea floor': '陆地/海床'}
EXTRA.update(json.load(open('single_words.json', encoding='utf-8')))
EXTRA.update(json.load(open('fragments.json', encoding='utf-8')))
table.update(EXTRA)
code_keys.update(EXTRA)


def ok(s):
    if s in EXTRA:
        return True
    if s not in code_keys:
        return False
    if re.search(r'\[[A-Za-z_]+\]', s):
        return True
    return len(s.split()) >= 2


b = bytearray(open(SRC, 'rb').read())
magic, ver = struct.unpack_from('<Ii', b, 0)
assert magic == 0xFAB11BAF and ver == 39, (hex(magic), ver)
tbl_off, tbl_size, tbl_count = struct.unpack_from('<iii', b, 8)
dat_off, dat_size, dat_count = struct.unpack_from('<iii', b, 20)
starts = struct.unpack_from('<%dI' % tbl_count, b, tbl_off)
assert starts[0] == 0 and starts[-1] == dat_size
lits = [bytes(b[dat_off + starts[i]:dat_off + starts[i + 1]]) for i in range(tbl_count - 1)]

new_blob = bytearray()
new_starts = []
n_rep = 0
for raw in lits:
    s = raw.decode('utf-8', 'replace')
    new_starts.append(len(new_blob))
    if ok(s):
        new_blob += table[s].encode('utf-8')
        n_rep += 1
    else:
        new_blob += raw
new_starts.append(len(new_blob))

# append aligned
while len(b) % 8:
    b.append(0)
new_off = len(b)
b += new_blob
while len(b) % 8:
    b.append(0)
struct.pack_into('<%dI' % tbl_count, b, tbl_off, *new_starts)
struct.pack_into('<ii', b, 20, new_off, len(new_blob))

# verify by re-reading
o2, s2, _ = struct.unpack_from('<iii', b, 20)
st2 = struct.unpack_from('<%dI' % tbl_count, b, tbl_off)
chk = [bytes(b[o2 + st2[i]:o2 + st2[i + 1]]).decode('utf-8') for i in range(tbl_count - 1)]
assert len(chk) == len(lits)
expect = [table[r.decode('utf-8', 'replace')] if ok(r.decode('utf-8', 'replace')) else r.decode('utf-8', 'replace') for r in lits]
assert chk == expect
assert b[:20] == open(SRC, 'rb').read(20)  # magic/version/table header unchanged
open(DST, 'wb').write(b)
print(f'literals {len(lits)}, replaced {n_rep}, old size {len(lits) and starts[-1]}, new blob {len(new_blob)}, file {len(b)}')
