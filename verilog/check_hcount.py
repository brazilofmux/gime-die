# Proves with yosys where on the scan line the picture and the outer window start and stop, for both widths (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_hcount.v check_hcount.v; hierarchy -check -top check_hcount; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_hcount')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
