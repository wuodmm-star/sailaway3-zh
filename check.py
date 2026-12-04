"""Validate a translated batch: same strings in same order, placeholders intact."""
import json
import re
import sys

name = sys.argv[1]
src = [json.loads(l) for l in open(f'batches/{name}.txt', encoding='utf-8') if l.strip()]
rows = []
for n, line in enumerate(open(f'out/{name}.tsv', encoding='utf-8'), 1):
    line = line.rstrip('\n')
    if not line:
        continue
    en_json, sep, zh = line.partition('\t')
    if not sep:
        sys.exit(f'line {n}: no tab')
    rows.append((json.loads(en_json), zh))

problems = []
if len(rows) != len(src):
    problems.append(f'count {len(rows)} != {len(src)}')
for i, (a, (en, zh)) in enumerate(zip(src, rows)):
    if a != en:
        problems.append(f'#{i+1} source mismatch: {a!r} vs {en!r}')
        continue
    if zh == '-':
        continue
    ph_en = sorted(re.findall(r'\[[A-Za-z]+\]', en))
    ph_zh = sorted(re.findall(r'\[[A-Za-z]+\]', zh))
    if ph_en != ph_zh:
        problems.append(f'#{i+1} placeholders {ph_en} vs {ph_zh}: {en!r}')
    if en.count('\\n') != zh.count('\\n') and en.count('\n') != zh.count('\\n'):
        problems.append(f'#{i+1} newline count differs: {en!r}')
done = sum(1 for _, z in rows if z != '-')
print(f'{name}: {len(rows)} rows, translated {done}, skipped {len(rows)-done}, problems {len(problems)}')
for p in problems[:30]:
    print('  ', p)
