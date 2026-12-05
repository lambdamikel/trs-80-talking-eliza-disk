#!/usr/bin/env python3
"""cmdcheck.py FILE.cmd [IMAGE ORG] -- walk a TRS-80 /CMD file's records;
optionally check that IMAGE was loaded byte-exact at ORG."""
import sys
d = open(sys.argv[1], 'rb').read()
i = 0; mem = {}; lens = {}
while i < len(d):
    t, n = d[i], d[i + 1]
    if t == 1:
        cnt = ((n - 2) & 0xFF) or 256          # 00->254, 01->255, 02->256
        a = d[i + 2] | d[i + 3] << 8
        for k in range(cnt): mem[a + k] = d[i + 4 + k]
        lens[n] = lens.get(n, 0) + 1
        i += 4 + cnt
    elif t == 2:
        print('transfer address %04X' % (d[i + 2] | d[i + 3] << 8)); i += 2 + n; break
    else:
        print('other record %02X len %d' % (t, n)); i += 2 + (n or 256)
print('load records by length byte:', lens, ' trailing bytes:', len(d) - i)
rng, st = [], None
for a in sorted(mem):
    if st is None: st = pv = a
    elif a != pv + 1: rng.append((st, pv)); st = a
    pv = a
rng.append((st, pv)); print('loads:', ', '.join('%04X-%04X' % r for r in rng))
if len(sys.argv) > 3:
    img = open(sys.argv[2], 'rb').read(); org = int(sys.argv[3], 16)
    print('image byte-exact at %04X:' % org, all(mem.get(org + k) == b for k, b in enumerate(img)))
