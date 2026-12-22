# Proves with yosys that CoCo 1/2 graphics bytes give the documented palettes, pixel by pixel (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = 'read_verilog gime_mode.v gime_textcolor.v gime_oldtext.v gime_oldsemi.v gime_gfx.v gime_oldgfx.v check_oldgfx.v; hierarchy -check -top check_oldgfx; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_oldgfx'
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
