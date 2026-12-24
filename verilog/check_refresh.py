# Proves with yosys the low video address in the visible line and in blanking (memory refresh) (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_vsum.v gime_refresh.v check_refresh.v; hierarchy -check -top check_refresh; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_refresh')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
