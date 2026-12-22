# Proves with yosys what the screen start address counter loads in both modes, and that stages A9-A18 count and clear (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_vstart.v check_vstart.v; hierarchy -check -top check_vstart; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_vstart')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
