# Proves with yosys that the 1987 composite gates give the 1986 level code for every input (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = 'read_verilog gime_composite.v gime87_composite.v check_composite87.v; hierarchy -check -top check_composite87; proc; async2sync; flatten; opt; check -assert; sat -verify -tempinduct -seq 1 -maxsteps 20 -set-init-undef -set-def-inputs -prove ok 1 check_composite87'
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
