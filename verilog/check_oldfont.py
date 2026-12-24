# Proves with yosys that CoCo 1/2 letters use the documented characters, inverse and colours (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
src = 'gime_mode.v gime_oldtext.v gime_textcolor.v gime_oldfont.v check_oldfont.v'
cmd = f'read_verilog {src}; hierarchy -check -top check_oldfont; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_oldfont'
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
