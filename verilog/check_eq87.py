# Proves with yosys where the 1987's E and Q rise and fall, that every processor cycle ends with its own RAM byte in the latches (also when
# the speed bit changes at any rise of E), and that no E pulse is shorter than 8 crystal clocks (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime87_eq.v gime87_ramtake.v check_eq87.v; hierarchy -check -top check_eq87; proc; flatten; opt; check -assert; '
       'sat -verify -set-init-zero -seq 1 -maxsteps 170 -prove ok 1 -tempinduct check_eq87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3500:] + out.stderr); sys.exit(out.returncode)
