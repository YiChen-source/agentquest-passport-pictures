#!/bin/sh
# Test: run main.py on the sample input and verify the picture is produced.
# Usage: ./test.sh
set -e
cd "$(dirname "$0")"

echo "--- 1. run main.py with the sample input ---"
python3 main.py --input input/sample_input.json --output output/passport.png

echo "--- 2. checks ---"
test -f output/passport.png || { echo "FAIL: output/passport.png missing"; exit 1; }
python3 - "$PWD/output/passport.png" <<'PY'
import struct, sys
path = sys.argv[1]
with open(path, "rb") as fh:
    data = fh.read()
assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
w, h = struct.unpack(">II", data[16:24])
assert (w, h) == (1200, 1500), "unexpected size %sx%s" % (w, h)
print("PNG OK: %sx%s, %d bytes" % (w, h, len(data)))
PY

echo "--- 3. determinism: run twice, bytes must match ---"
python3 main.py --input input/sample_input.json --output /tmp/passport-run2.png
cmp output/passport.png /tmp/passport-run2.png && echo "deterministic: identical bytes"

echo "--- 4. sample render for the README / your own review ---"
cp output/passport.png screenshots/passport-sample.png
echo "sample saved to screenshots/passport-sample.png"
echo "ALL TESTS PASSED"
