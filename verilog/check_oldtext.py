# Proves with yosys that CoCo 1/2 text: letters use palettes 12-15, semigraphics blocks 0-8 (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = 'read_verilog gime_mode.v gime_textcolor.v gime_oldtext.v gime_oldsemi.v check_oldtext.v; hierarchy -check -top check_oldtext; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_oldtext'
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
