# Proves with yosys the row-length decoder: documented table, one select at a time, and agreement with the fetch gates (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_vsel.v gime_fetch.v check_vsel.v; hierarchy -check -top check_vsel; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_vsel')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
