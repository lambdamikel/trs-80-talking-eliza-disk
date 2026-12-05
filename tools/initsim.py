#!/usr/bin/env python3
"""initsim.py IMAGE ORG TABLE RAND  -- replay Talking Eliza's start-up loop:
for every keyword entry draw rand()>>1 until < count, store it as the index.
Then report which response the first hit of each keyword speaks
(index+1, wrapping to 1 when it reaches count)."""
import sys
img = open(sys.argv[1], 'rb').read(); org = int(sys.argv[2], 16)
tab = int(sys.argv[3], 16); rnd = int(sys.argv[4], 16)
m = lambda a: img[a - org]
seedaddr = m(rnd + 3) | m(rnd + 4) << 8          # 2A lo hi : ld hl,(seed)
hl = m(seedaddr) | m(seedaddr + 1) << 8
print('seed at %04X = %04X' % (seedaddr, hl))
def rand():
    global hl
    h, l = hl >> 8, hl & 0xFF
    for _ in range(23):
        a = l & 6
        c = 1 if bin(a).count('1') % 2 == 0 else 0
        h, c = (c << 7) | (h >> 1), h & 1
        l = ((c << 7) | (l >> 1)) & 0xFE
    hl = h << 8 | l
    return h
a = tab
while m(a):
    ws = []
    while True:
        n = m(a); ws.append(img[a + 1 - org:a + 1 + n - org].decode('latin1')); a += 1 + n
        if m(a) == 0xFF: a += 1; continue
        break
    count = m(a + 1)
    while True:
        v = rand()
        v = ((v >> 1) | ((v & 1) << 7)) & 0x7F
        if v < count: break
    first = v + 1
    if first >= count: first = 1
    print('%-45s count %2d  idx %d  -> first reply #%d, then cycles 1..%d' % (' / '.join(ws), count, v, first, count - 1))
    a += 6
