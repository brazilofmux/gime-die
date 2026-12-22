# Checks gime_rowdecode.v against tools/lprdecode86.py for all 8 codes x 16 counts, with yosys (YOSYS=path to override).
import os, re, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', 'tools'))
from lprdecode86 import TERMS, UNDER, fires
cmd = 'read_verilog gime_rowdecode.v; prep -top gime_rowdecode; check -assert; '
cmd += ' '.join(f'eval -set lpr {c} -set row {n} -show row_end -show underline -show count11_n;' for c in range(8) for n in range(16))
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
if out.returncode: sys.exit(out.stdout[-2000:] + out.stderr)
val = {k: [int(v) for v in re.findall(r"Eval result: \\" + k + r" = 1'([01])", out.stdout)] for k in ('row_end', 'underline', 'count11_n')}
assert all(len(v) == 128 for v in val.values()), {k: len(v) for k, v in val.items()}
bad = [(c, n) for c in range(8) for n in range(16) if
       (val['row_end'][16*c+n], val['underline'][16*c+n], val['count11_n'][16*c+n]) !=
       (n in fires(TERMS, c), n in fires(UNDER, c), not (c == 6 and n in (11, 15)))]
print('128 cases,', len(bad), 'mismatches', bad); sys.exit(bool(bad))
