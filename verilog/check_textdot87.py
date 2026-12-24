# Proves with yosys that the 1987 attribute, underline and blink gates do the same as the 1986 ones (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
src = 'gime_rowdecode.v gime_textpixel.v gime87_textdot.v check_textdot87.v'
cmd = f'read_verilog {src}; hierarchy -check -top check_textdot87; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_textdot87'
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
