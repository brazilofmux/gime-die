# Proves with yosys that the text modules together behave as documented, for every input (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
src = 'gime_rowdecode.v gime_mode.v gime_textpixel.v gime_textcolor0.v check_text.v'
cmd = f'read_verilog {src}; hierarchy -check -top check_text; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_text'
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
