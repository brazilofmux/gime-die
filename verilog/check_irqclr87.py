# Steps the 1987 clear circuit through one read of FF92 / FF93: flags hold for the whole read, clear just after (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime87_irqclr.v check_irqclr87.v; hierarchy -check -top sim_irqclr87; proc; flatten; opt; check -assert; clk2fflogic; opt; '
       'sat -verify -seq 1 -set-init-zero -tempinduct-baseonly -maxsteps 60 -prove fail 0 sim_irqclr87')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr); sys.exit(out.returncode)
