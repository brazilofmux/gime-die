# The 12-bit timer: proves the gates, that one clock edge adds 1 through the ripple from every state, and that the
# period is n + 2 clocks for every n; and the clock choice (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
def start(top):
    cmd = (f'read_verilog gime_timer.v check_timer.v; hierarchy -check -top {top}; proc; flatten; opt; '
           f'sat -verify -prove ok 1 {top}')
    return subprocess.Popen([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True)
jobs = [start(t) for t in ('check_timer_gates', 'check_timer_ripple', 'check_timer_period', 'check_timer_clk')]
bad = 0
for j in jobs:
    out = j.communicate()[0]
    if j.returncode: print(out[-1500:]); bad = 1
if bad: sys.exit(1)
print('proved')
