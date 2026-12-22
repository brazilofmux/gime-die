# Proves with yosys the memory mapper (register choice and output selectors), through to the pins Z0-Z8 (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_mmu.v gime_zmux.v check_mmu.v; hierarchy -check -top check_mmu; proc; flatten; opt; check -assert; '
       'sat -verify -prove ok 1 check_mmu')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
