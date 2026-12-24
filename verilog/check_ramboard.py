# Proves with yosys that every byte the GIME takes from RAM is the right one, through the board's 74LS244 and 74LS374 (YOSYS=path to override).
# With the pins one clock behind the chip: all bytes. With no delay: all but the processor's even byte, and that one must fail.
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
def run(d, out):
    cmd = ('read_verilog board_ram.v gime_ramctl.v gime_cpurd.v check_ramboard.v; hierarchy -check -top check_ramboard -chparam D %d; proc; flatten; opt; check -assert; '
           'sat -verify -set-init-zero -seq 1 -maxsteps 70 -prove %s 1 -tempinduct check_ramboard' % (d, out))
    return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
a, b, c = run(1, 'ok'), run(0, 'okodd'), run(0, 'ok')
good = a.returncode == 0 and b.returncode == 0 and c.returncode != 0 and 'proof did fail' in c.stdout + c.stderr
print('proved' if good else '\n'.join(x.stdout[-1800:] + x.stderr for x in (a, b, c))); sys.exit(0 if good else 1)
