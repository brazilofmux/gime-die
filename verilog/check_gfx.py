# Proves with yosys that CoCo 3 graphics bytes come out as the documented pixels, for every byte (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = 'read_verilog gime_mode.v gime_textcolor.v gime_gfx.v check_gfx.v; hierarchy -check -top check_gfx; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_gfx'
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
