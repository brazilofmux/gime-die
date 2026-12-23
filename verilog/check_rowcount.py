# Proves gime_rowcount.v with yosys, then counts row heights and compares them with the documented and the measured ones (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', 'tools'))
from lprdecode86 import TERMS, DOC, fires
def height(code, start):                                             # the rule of gime_rowstep: the end count itself never shows
    n = 1
    while (start + n) % 16 not in fires(TERMS, code):
        n += 1
        if n > 16: return None
    return n
assert all(height(c, 0) == DOC[c] for c in range(8)), 'CoCo 3 heights'
assert [height(2, x) for x in range(16)] == [2, 1, 1, 3] * 4 and [height(1, x) for x in range(16)] == [1, 2, 1, 2] * 4, 'FF9C in graphics'
assert [height(6, x) for x in (15, 11, 7, 3, 0)] == [12, 4, 4, 8, 11] and {height(0, x) for x in range(16)} == {1}, 'FF9C in text'
cmd = ('read_verilog gime_rowdecode.v gime_rowcount.v check_rowcount.v; hierarchy -check -top check_rowcount; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_rowcount')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
