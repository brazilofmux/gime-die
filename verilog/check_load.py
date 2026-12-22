# Proves with yosys that the graphics register loads once per byte in every documented mode (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_mode.v gime_dotclock.v gime_load.v check_load.v; hierarchy -check -top check_load; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_load')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
