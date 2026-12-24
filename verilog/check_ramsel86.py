# Proves with yosys that the 1986 decides "this address is RAM" like the 1987 and like the documents (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_ramsel.v gime87_cpurd.v check_ramsel86.v; hierarchy -check -top check_ramsel86; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_ramsel86')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-2500:] + out.stderr); sys.exit(out.returncode)
