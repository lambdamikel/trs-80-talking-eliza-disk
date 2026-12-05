#!/bin/sh
# Rebuild disk/ELIZA.CMD from the original tape image.
# Needs python3 and zmac (http://48k.ca/zmac.html); set ZMAC=/path/to/zmac if it is not on PATH.
# Writing the file onto a disk image is a separate, manual step (see README).
set -e
cd "$(dirname "$0")"
python3 tools/cas.py tape/elizat2.cas src/eliza          # -> src/eliza.bin (4600H-7C00H)
(cd src && "${ZMAC:-zmac}" --oo cmd elizacmd.asm)
cp src/zout/elizacmd.cmd disk/ELIZA.CMD
echo "disk/ELIZA.CMD rebuilt"
