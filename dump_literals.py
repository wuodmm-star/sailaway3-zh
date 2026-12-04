"""Dump IL2CPP v39 string literals from global-metadata.dat (read-only).

Header after magic+version is a list of (offset, size, count) triples.
Triple 0: string-literal index table (uint32 start offsets, count = n+1)
Triple 1: string-literal data blob (UTF-8)
"""
import json
import struct
import sys

src, out = sys.argv[1], sys.argv[2]
b = open(src, 'rb').read()
magic, ver = struct.unpack_from('<Ii', b, 0)
assert magic == 0xFAB11BAF and ver == 39, (hex(magic), ver)

tbl_off, tbl_size, tbl_count = struct.unpack_from('<iii', b, 8)
dat_off, dat_size, dat_count = struct.unpack_from('<iii', b, 20)
assert tbl_off + tbl_size == dat_off
starts = struct.unpack_from('<%dI' % tbl_count, b, tbl_off)
assert starts[0] == 0 and starts[-1] == dat_size, (starts[0], starts[-1], dat_size)

lits = []
for i in range(tbl_count - 1):
    raw = b[dat_off + starts[i]: dat_off + starts[i + 1]]
    lits.append(raw.decode('utf-8', 'replace'))

json.dump(lits, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('literals:', len(lits), 'blob bytes:', dat_size)
