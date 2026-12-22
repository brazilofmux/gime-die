# Proves with yosys the video address adder and the split of the 18 address bits over Z0-Z8 (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_vsum.v gime_zmux.v check_vsum.v; hierarchy -check -top check_vsum; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_vsum')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
