# Proves with yosys the clock of the FF9F counter: rate per row length, and CK/16 in blanking (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_vsum.v gime_vsel.v gime_refresh.v check_xclk.v; hierarchy -check -top check_xclk; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_xclk')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
