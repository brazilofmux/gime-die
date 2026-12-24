# Proves with yosys that the 1987 colour gates (letters, attributes, blocks, old and new graphics) do the same as the 1986 ones (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
src = 'gime_mode.v gime_textcolor.v gime_oldtext.v gime_oldsemi.v gime_gfx.v gime_oldgfx.v gime87_gfx.v gime87_color.v check_color87.v'
cmd = f'read_verilog {src}; hierarchy -check -top check_color87; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_color87'
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
