# Proves with yosys that the 1986's E and Q circuit does the same as the 1987's; check_eq87.py then holds for both (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_eq.v gime87_eq.v check_eq86.v; hierarchy -check -top check_eq86; proc; flatten; opt; check -assert; '
       'sat -verify -set-init-zero -seq 1 -maxsteps 80 -prove ok 1 -tempinduct check_eq86')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-2500:] + out.stderr); sys.exit(out.returncode)
