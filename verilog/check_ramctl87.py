# Proves with yosys the 1987's RAM cycle clock by clock: RAS low from 1.0 to 6.0, CAS 3.0 to 6.5, write enable 1.0 to 6.5 of each 8 crystal clocks; the picture's half always,
# the processor's only for a RAM address, and at 0.89 MHz only every second time (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog ring_taps.v gime87_ramctl.v gime87_we.v check_ramctl87.v; hierarchy -check -top check_ramctl87; proc; flatten; opt; check -assert; '
       'sat -verify -set-init-zero -seq 1 -maxsteps 75 -prove ok 1 -tempinduct check_ramctl87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-2500:] + out.stderr); sys.exit(out.returncode)
