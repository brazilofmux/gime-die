# Proves that the 1987 mapper gates (gime87_mmu.v) do what the 1986's do. Five broken copies must fail. (YOSYS=path to override)
import os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/gime87_mmu.v').read()
def run(text):
    with tempfile.TemporaryDirectory(dir=here) as t:
        open(t + '/m.v', 'w').write(text)
        cmd = 'read_verilog %s/m.v gime_mmu.v gime87_palctl.v check_mmu87.v; hierarchy -check -top check_mmu87; proc; flatten; opt; check -assert; sat -verify -prove ok 1 check_mmu87' % os.path.basename(t)
        o = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', cmd], cwd=here, capture_output=True, text=True); return o.returncode, o.stdout + o.stderr
c, out = run(src); bad = c != 0; print(out[-3000:] if c else 'proved')
for a, b in (('a[0] : cpu[13]', 'a[1] : cpu[13]'), ('a[3] : tr', "a[3] : 1'b0"), ('~(mc3 & fexx)', '~fexx'), ("3'b111", "3'b011"), ('~(mmuen & keep)', '~mmuen')):
    assert src.count(a) == 1; c, out = run(src.replace(a, b)); ok = c != 0 and 'proof did fail' in out
    if not ok: bad = True; print('BROKEN COPY NOT CAUGHT:', b)
sys.exit(bool(bad))
