"""List code literals with leading/trailing spaces that look like UI text fragments."""
import json
import re

L = json.load(open('literals.json', encoding='utf-8'))
BAD = re.compile(
    r"[:=_<>{}\\/\[\]()'\"@#$%^&*;|]|(?-i:[a-z][A-Z])|\d{3}|rror|xception|ailed|null|invalid|shader|texture|buffer|param|index"
    r"|version|must |cannot|could not|expected|unsupported|unity|system|assembly|not found|missing|unable|illegal|token|handle"
    r"|thread|socket|stream|byte|type|method|class|object|array|property|field|argument|value |render|pass |layout|binding",
    re.I)
out = []
for s in L:
    if s == s.strip() or not s.strip():
        continue
    if not re.fullmatch(r'[\x20-\x7e]+', s) or not re.search('[A-Za-z]{2}', s):
        continue
    if len(s) > 50 or BAD.search(s):
        continue
    out.append(s)
print(len(out))
print(json.dumps(out, ensure_ascii=False))
