# Proves with yosys that the fetch slots supply exactly the bytes the graphics register and the attributes need (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_mode.v gime_dotclock.v gime_load.v gime_fetch.v check_fetch.v; hierarchy -check -top check_fetch; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_fetch')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
