# Proves with yosys that the 1987 takes the start address on the last line of vertical sync (YOSYS=path to override).
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
def prove(src):
    cmd = f'read_verilog {src} check_step87.v; hierarchy -check -top check_step87; proc; flatten; opt; sat -verify -prove ok 1 check_step87'
    return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
out = prove('gime87_step.v')
bad = os.path.join(here, 'broken_step87.tmp.v')              # the 1986 way, a load without a step, must fail
try:
    text = open(os.path.join(here, 'gime87_step.v')).read(); wrong = text.replace('~step ? q : border ? start', 'border ? start : ~step ? q'); assert wrong != text
    open(bad, 'w').write(wrong); fails = prove('broken_step87.tmp.v').returncode != 0
finally:
    os.path.exists(bad) and os.remove(bad)
ok = out.returncode == 0 and fails
print('proved' if ok else out.stdout[-3000:] + out.stderr); sys.exit(0 if ok else 1)
