#!/usr/bin/env python3
"""scr.py VRAM.bin -- show a 64x16 TRS-80 Model I text screen dump."""
import sys
d = open(sys.argv[1], 'rb').read()
for r in range(16):
    row = d[r * 64:r * 64 + 64]
    print('|' + ''.join(chr(b) if 32 <= b < 127 else ('#' if b >= 128 else chr(b + 64) if b < 32 else '.') for b in row).rstrip() + '')
