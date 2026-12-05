#!/usr/bin/env python3
"""eliza_dump.py IMAGE.bin ORG TABLE  -- walk Talking Eliza's keyword table and
decode every response list (length-prefixed TRS-80 Voice Synthesizer phoneme
strings) into Votrax SC-01 phoneme names.

Keyword entry: len "WORD" {FF len "SYN"}* 04 count index ptrlo ptrhi 00
A bare entry (len 0 word list) is: 00 04 count index ptrlo ptrhi 00 -- the
default / repeat / empty-input lists the code addresses directly.
"""
import sys

img = open(sys.argv[1], 'rb').read()
org = int(sys.argv[2], 16)
tab = int(sys.argv[3], 16)
m = lambda a: img[a - org]

# TRS-80 VS code -> SC-01 phoneme name (from Talker-80 talker.c init_allophones)
TRS = {'@': 'A1', 'A': 'AH2', 'B': 'B', 'C': 'CH', 'D': 'D', 'E': 'E1', 'F': 'F', 'G': 'G',
       'H': 'H', 'I': 'I1', 'J': 'J', 'K': 'K', 'L': 'L', 'M': 'M', 'N': 'N', 'O': 'O1',
       'P': 'P', 'Q': 'THV', 'R': 'R', 'S': 'S', 'T': 'T', 'U': 'U1', 'V': 'V', 'W': 'W',
       'X': 'ZH', 'Y': 'Y', 'Z': 'Z', '[': 'O2', '\\': 'O', ']': 'UH2?', '^': 'A', '_': 'PA0',
       ' ': 'PA1', '!': 'I2', '"': 'I', '#': 'I3', '$': 'OO', '%': 'OO1', '&': 'Y1', "'": 'U',
       '(': 'IU', ')': 'A2', '*': 'AY', '+': 'NG', ',': 'AW', '-': 'STOP', '.': 'E',
       '/': 'ER', '0': '|', '1': 'AW1', '2': 'AW2', '3': 'EH1', '4': 'EH2', '5': 'EH3',
       '6': 'UH1', '7': 'UH2', '8': 'UH3', '9': 'AE1', ':': 'AE', ';': 'AH1', '<': 'THV',
       '=': 'TH', '>': 'SH', '?': 'WIN'}


def words(a):
    """keyword + synonyms starting at a; returns (list, address of the 04 byte)."""
    ws = []
    while True:
        n = m(a)
        ws.append(bytes(m(a + 1 + k) for k in range(n)).decode('latin1'))
        a += 1 + n
        if m(a) == 0xFF:
            a += 1
            continue
        return ws, a


def responses(ptr, count):
    out = []
    a = ptr
    for _ in range(count):
        n = m(a)
        s = bytes(m(a + 1 + k) for k in range(n)).decode('latin1')
        out.append((a, s))
        a += 1 + n
    return out, a


def show(label, mk):
    assert m(mk) == 0x04, '%04X: %02X' % (mk, m(mk))
    count, idx, ptr = m(mk + 1), m(mk + 2), m(mk + 3) | m(mk + 4) << 8
    print('=== %s   (%d responses at %04X)' % (label, count, ptr))
    rs, end = responses(ptr, count)
    for k, (a, s) in enumerate(rs, 1):
        print('  [%d] %04X len %3d  %s' % (k, a, len(s), s))
        print('                     %s' % ' '.join(TRS.get(c, '?%02X' % ord(c)) for c in s))
    print('  list ends at %04X' % end)
    return mk + 6


a = tab
while m(a) != 0:
    ws, mk = words(a)
    a = show(' / '.join(ws), mk)
print('--- end of keyword table at %04X' % a)
# bare entries the code addresses directly (ld de,nnnn before call 4826)
for name, s in zip(('NO KEYWORD (default)', 'REPEATED INPUT', 'EMPTY INPUT'), sys.argv[4:]):
    show(name, int(s, 16))
