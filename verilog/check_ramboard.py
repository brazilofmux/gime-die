# Proves with yosys that every byte the GIME takes from RAM is the right one, through the board's 74LS244 and 74LS374 (YOSYS=path to override).
# The row half of the address is on the pins when RAS falls, the column half when CAS falls.
# All bytes are right when the RAM data pins follow CAS by 0, 1 or 2 half crystal clocks (0, 17, 35 ns); a latch closing after 3 (52 ns) must miss.
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__))
def run(d):
    cmd = ('read_verilog ring_taps.v board_ram.v gime_ramctl.v gime_cpurd.v check_ramboard.v; hierarchy -check -top check_ramboard -chparam D %d; proc; flatten; opt; check -assert; '
           'sat -verify -set-init-zero -seq 1 -maxsteps 140 -prove ok 1 -tempinduct check_ramboard' % d)
    return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
with ThreadPoolExecutor(4) as ex: rs = list(ex.map(run, range(4)))
good = [r.returncode == 0 for r in rs] == [True, True, True, False] and 'proof did fail' in rs[3].stdout + rs[3].stderr
print('proved' if good else '\n'.join(x.stdout[-1500:] + x.stderr for x in rs)); sys.exit(0 if good else 1)
