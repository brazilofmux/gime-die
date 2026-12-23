# Proves with yosys that a line is 114 counts (0 twice, 1 to 112) and that sync is set at 112 and cleared at 8 (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
for top in ('check_hline', 'check_hreset', 'check_syncout', 'check_burst'):
    cmd = (f'read_verilog gime_hline.v check_hline.v; hierarchy -check -top {top}; proc; flatten; opt; check -assert; '
           f'sat -verify -prove ok 1 {top}')
    out = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
    print(top, 'proved' if out.returncode == 0 else out.stdout[-3000:] + out.stderr)
    if out.returncode: sys.exit(out.returncode)
print('line', 114 * 16, 'crystal clocks =', round(114 * 16 / 28.63636, 2), 'us; sync 112 to 8 =', 1 + 2 + 7, 'counts =', round(160 / 28.63636, 2), 'us')
print('burst 10 to 15 = 5 counts =', 5 * 16 // 8, 'cycles of 3.58 MHz, 2 counts after sync')
