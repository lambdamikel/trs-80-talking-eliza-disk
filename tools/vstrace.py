#!/usr/bin/env python3
"""vstrace.py bus-trace.txt -- rebuild the byte stream Talking Eliza wrote to
the Voice Synthesizer (3FFFH) from a trace filtered on RETTAB (9000H+byte).
Each utterance is framed by 3F ... 3F; prints the phoneme string per utterance."""
import sys, re
bs = [int(m.group(1), 16) for m in re.finditer(r'@90([0-9a-f]{2}) ', open(sys.argv[1]).read())]
utt, cur, depth = [], [], 0
for b in bs:
    if b == 0x3F:
        if cur and depth: utt.append(cur); cur = []; depth = 0
        else: depth = 1
        continue
    if depth: cur.append(b)
for k, u in enumerate(utt, 1):
    print('%2d  %s' % (k, bytes(u).decode('latin1').strip()))
