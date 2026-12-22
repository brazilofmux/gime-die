# Proves the gates around the interrupt flags against the documented rules, then steps the whole block, flip-flops
# included, through the script in sim_irq: 34 solver steps, enough for all of it (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
def run(top, end):
    cmd = f'read_verilog gime_irq.v check_irq.v; hierarchy -check -top {top}; proc; flatten; opt; check -assert; {end}'
    r = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
    if r.returncode: print(r.stdout[-3000:] + r.stderr); sys.exit(r.returncode)
run('check_irq', 'sat -verify -prove ok 1 check_irq')
run('sim_irq', 'clk2fflogic; opt; sat -verify -seq 1 -set-init-zero -tempinduct-baseonly -maxsteps 34 -prove fail 0 sim_irq')
print('proved')
