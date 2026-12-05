#!/usr/bin/env python3
"""cas.py FILE.cas OUTPREFIX  -- parse TRS-80 Model I cassette images.

Level II SYSTEM tapes: leader 00.., A5, 55, 6-char name, then blocks
  3C len lo hi data.. cksum   (len 0 = 256, cksum = lo+hi+sum(data) & FF)
  78 lo hi                    (entry point)
Level I tapes: leader 00.., A5, start(hi,lo), end(hi,lo), data, cksum.
Writes OUTPREFIX.bin (memory image from lowest loaded address) and prints a map.
"""
import sys

data = open(sys.argv[1], 'rb').read()
out = sys.argv[2]
i = 0
while data[i] == 0:
    i += 1
assert data[i] == 0xA5, hex(data[i])
i += 1
mem = {}
if data[i] == 0x55:
    i += 1
    name = data[i:i + 6].decode('latin1')
    i += 6
    print('SYSTEM tape, name %r' % name)
    nblk = 0
    while i < len(data):
        t = data[i]
        if t == 0x3C:
            n = data[i + 1] or 256
            a = data[i + 2] | data[i + 3] << 8
            blk = data[i + 4:i + 4 + n]
            ck = data[i + 4 + n]
            calc = (data[i + 2] + data[i + 3] + sum(blk)) & 0xFF
            if ck != calc:
                print('  block %04X: checksum BAD %02X vs %02X' % (a, ck, calc))
            for k, b in enumerate(blk):
                mem[a + k] = b
            nblk += 1
            i += 5 + n
        elif t == 0x78:
            entry = data[i + 1] | data[i + 2] << 8
            print('  %d blocks, entry %04X, trailing bytes %d' % (nblk, entry, len(data) - i - 3))
            i += 3
            if i < len(data):
                print('  trailing:', data[i:i + 32].hex())
            break
        else:
            print('  unexpected byte %02X at %d' % (t, i))
            break
else:
    s = data[i] << 8 | data[i + 1]
    e = data[i + 2] << 8 | data[i + 3]
    i += 4
    n = e - s + 1
    blk = data[i:i + n]
    ck = data[i + n] if i + n < len(data) else None
    calc = sum(blk) & 0xFF
    print('Level I tape %04X-%04X (%d bytes) cksum %s calc %02X, trailing %d'
          % (s, e, n, ('%02X' % ck) if ck is not None else 'none', calc, len(data) - i - n - 1))
    for k, b in enumerate(blk):
        mem[s + k] = b
lo, hi = min(mem), max(mem)
# contiguous ranges
rng, st, prev = [], lo, lo
for a in sorted(mem)[1:]:
    if a != prev + 1:
        rng.append((st, prev)); st = a
    prev = a
rng.append((st, prev))
print('  loaded ranges:', ', '.join('%04X-%04X' % r for r in rng))
img = bytes(mem.get(a, 0) for a in range(lo, hi + 1))
open(out + '.bin', 'wb').write(img)
print('  wrote %s.bin org %04X len %d' % (out, lo, len(img)))
