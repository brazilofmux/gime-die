# Proves with yosys that the dot clock gates give the documented pixel rate in every documented CoCo 3 and CoCo 1/2 mode (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_mode.v gime_dotclock.v check_dotclock.v; hierarchy -check -top check_dotclock; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_dotclock')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
