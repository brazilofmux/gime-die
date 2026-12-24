# Proves with yosys that the 1987 picture starts and ends on the same lines as the 1986 (YOSYS=path to override). Swapped wires must fail.
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
def prove(src):
    cmd = f'read_verilog {src} gime_vcount.v check_vcount87.v; hierarchy -check -top check_vcount87; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_vcount87'
    return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True)
good = prove('gime87_vcount.v'); text = open(os.path.join(here, 'gime87_vcount.v')).read()
print('proved' if good.returncode == 0 else good.stdout[-3000:] + good.stderr); bad = good.returncode
tmp = os.path.join(here, 'broken_vcount87.tmp.v')
for old, new in (('(a16 | b9)  & s5', '(a16 | b9)  & s4'), ('(a3 | b3) & s7', '(a3 | b4) & s7'), ('(a17 | b4)', '(a16 | b4)')):
    assert text.count(old) == 1
    try:
        open(tmp, 'w').write(text.replace(old, new)); r = prove(os.path.basename(tmp))
    finally: os.path.exists(tmp) and os.remove(tmp)
    caught = r.returncode != 0 and 'proof did fail' in (r.stdout + r.stderr).lower(); print('broken copy', old, 'fails' if caught else 'NOT CAUGHT'); bad |= not caught
sys.exit(1 if bad else 0)
