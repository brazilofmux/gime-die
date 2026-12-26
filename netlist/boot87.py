# A CoCo 3 on the 1987 netlist: every cell of chip87.csv, joined by joined87.py, in the place of the GIME on the board of ../verilog/sim86_coco.cc (a 6809, 512K of RAM, two PIAs, a keyboard;
# the ROM is your own file, it is not part of this project). Only the pins of the chip are given: crystal, RESET, TEST, interrupts, address, R/W, data and the RAM's data.
# usage: boot87.py coco3.rom out.png seconds ['keys, \n = ENTER']            typing starts at 0.9 s. The RAM and the last picture go beside out.png as .ram and .bin. TRACE=file writes the instructions the 6809 runs
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); sys.path.insert(0, here)
import joined87
def build(tmp, seed=1987, fault=None):
    M, text = joined87.top(seed, fault); open(tmp + '/top.cc', 'w').write(text)
    subprocess.run([os.environ.get('CXX', 'c++'), '-std=c++14', '-O2', '-w', '-Wno-narrowing', '-I' + tmp, root + '/verilog/sim86_coco.cc', '-o', tmp + '/sim'], check=True); return len(joined87.CL)
def boot(tmp, rom, sec, keys=''):
    out = tempfile.mkdtemp(dir=tmp); r = subprocess.run([tmp + '/sim', rom, root + '/rom/gimecharset.bin', out, str(sec), keys.replace('\\n', '\n'), '0.9'], capture_output=True, text=True); return out, r
def picture(name, png):
    c = np.fromfile(name, np.uint8).reshape(-1, 912) & 63; im = np.stack([((c >> 5 - i & 1) * 2 + (c >> 2 - i & 1)) * 85 for i in range(3)], -1).astype(np.uint8); Image.fromarray(im).resize((912, 2 * len(im)), 0).save(png)
if __name__ == '__main__':
    rom, png, sec = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
    with tempfile.TemporaryDirectory() as tmp:
        n = build(tmp, int(os.environ.get('SEED', 1987))); out, r = boot(tmp, rom, sec, (sys.argv[4:] + [''])[0]); print(r.stdout[-1200:], r.stderr[-500:], sep='')
        s = sorted(f for f in os.listdir(out) if f[0] == 's' and f.endswith('.bin'))
        if s: picture(out + '/' + s[-1], png); open(png[:-4] + '.bin', 'wb').write(open(out + '/' + s[-1], 'rb').read())
        if os.path.exists(out + '/ram.bin'): open(png[:-4] + '.ram', 'wb').write(open(out + '/ram.bin', 'rb').read())
        if r.returncode: sys.exit(f'stopped, code {r.returncode}')
        print(f'{png}: {n} cells')
