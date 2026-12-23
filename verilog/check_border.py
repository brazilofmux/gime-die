# Proves with yosys the border colour, blanking and switch gates against the documented colours (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_border.v check_border.v; hierarchy -check -top check_border; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_border')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
