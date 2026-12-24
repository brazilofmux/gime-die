# Proves with yosys what the processor data pin slice does in every kind of cycle (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
cmd = ('read_verilog gime_ramsel.v gime_cpurd.v gime_cpuport.v check_cpuport.v; hierarchy -check -top check_cpuport; proc; flatten; opt; '
       'sat -verify -seq 1 -set-init-zero -maxsteps 8 -tempinduct -prove ok 1 check_cpuport')
out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
print('proved' if out.returncode == 0 else out.stdout[-2500:] + out.stderr); sys.exit(out.returncode)
