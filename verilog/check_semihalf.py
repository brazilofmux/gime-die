# Proves with yosys how the upper/lower half latch of semigraphics runs through a row (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
src = 'gime_semihalf.v check_semihalf.v'
cmd = f'read_verilog {src}; hierarchy -check -top check_semihalf; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_semihalf'
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
