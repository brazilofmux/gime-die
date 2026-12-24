# Proves with yosys when the 1986 reads and writes its palette and MMU registers (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_arrayrw.v check_arrayrw.v; hierarchy -check -top check_arrayrw; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_arrayrw')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-2500:] + out.stderr); sys.exit(out.returncode)
