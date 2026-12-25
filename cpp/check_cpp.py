# Checks this folder against the Verilog: (1) model86 and model87 are what the Verilog gives today, (2) gimerun draws the same frames, dot for dot, as the
# bench that ../verilog/check_chip86.py and check_chip87.py use, on random modes, palettes and RAM, (3) the RAM keeps its cycles while RESET is held (resetcheck).   usage: YOSYS=path python check_cpp.py
import os, random, re, subprocess, sys, tempfile
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(here, '..', 'verilog'))
import check_frame86 as F, check_chip86 as C, check_chip87 as D
subprocess.run(['make', '-s', '-C', here, 'gimerun', 'resetcheck'], check=True); bad = subprocess.run([os.path.join(here, 'resetcheck')]).returncode != 0
bare = lambda t: [l for l in t.split('\n') if not re.match(r'\s*//', l) and l.strip()]
with tempfile.TemporaryDirectory() as tmp:
    for year, top, files in (('86', 'gime86_chip', C.FILES), ('87', 'gime87_chip', D.FILES)):
        d = F.build(tmp, year, '', None, top, files, 'sim86_chip.cc')
        same = bare(open(os.path.join(d, 'top.cc')).read()) == bare(open(os.path.join(here, 'model' + year, 'top.cc')).read()); bad += not same
        print('19' + year, 'model is up to date' if same else 'MODEL IS NOT WHAT THE VERILOG GIVES: run make_cpp.py')
        rnd = random.Random(int(year)); ram = bytes(rnd.randrange(256) for _ in range(1 << 19)); open(os.path.join(d, 'ram'), 'wb').write(ram)
        for f in ('rom', 'cart'): open(os.path.join(d, f), 'wb').write(bytes(32768))
        ps = []
        for k in range(8):
            w = lambda a, v: 'W %04x %02x' % (a, v)
            t = [w(0xff90, rnd.choice([0x44, 0x44, 0xc4])), w(0xff98, rnd.choice([0x80, 0x03, 0x04, 0x87, 0x23])), w(0xff99, rnd.randrange(128) & 0x7f), w(0xff9a, rnd.randrange(64)), w(0xff9c, rnd.randrange(16)),
                 w(0xff9d, rnd.randrange(256)), w(0xff9e, rnd.randrange(256)), w(0xff9f, rnd.choice([0, rnd.randrange(256)]))] + [w(0xffb0 + i, rnd.randrange(64)) for i in range(16)]
            o = os.path.join(d, 'o%d' % k); os.mkdir(o); late = ['N %d' % 9000] + [w(0xffb0 + i, rnd.randrange(64)) for i in range(16)] + [w(0xff9a, rnd.randrange(64))]
            hexn = lambda l: 'N %x' % int(l[2:]) if l[0] == 'N' else l                      # the bench counts in hex
            old = subprocess.Popen([os.path.join(d, 'sim'), os.path.join(d, 'ram'), C.FONT, os.path.join(d, 'rom'), os.path.join(d, 'cart'), o], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True)
            old.stdin.write('\n'.join(t + ['CAP a'] + [hexn(l) for l in late] + ['WAIT']) + '\n'); old.stdin.close()
            new = subprocess.Popen([os.path.join(here, 'gimerun'), year, '-font', C.FONT, '-'], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, text=True)
            new.stdin.write('\n'.join(['LOAD 0 ' + os.path.join(d, 'ram')] + t + ['FRAME ' + os.path.join(o, 'a.ppm')] + late + ['WAIT']) + '\n'); new.stdin.close(); ps.append((k, o, old, new))
        for k, o, old, new in ps:
            assert old.wait() == 0 and new.wait() == 0
            c = np.fromfile(os.path.join(o, 'a.bin'), np.uint8).reshape(-1, 912) & 63; want = np.stack([((c >> 5 - i & 1) * 2 + (c >> 2 - i & 1)) * 85 for i in range(3)], -1)
            raw = open(os.path.join(o, 'a.ppm'), 'rb').read().split(b'\n', 1)[1]; got = np.frombuffer(raw, np.uint8).reshape(-1, 912, 3)[::2]
            n = -1 if got.shape != want.shape else int((got != want).any(2).sum()); bad += n != 0
            print('  picture %d: %s lines, %s' % (k, len(want), 'equal in every dot, %d colours' % len(np.unique(c)) if n == 0 else 'DIFFERENT: %d' % n))
print('FAILED' if bad else 'all equal'); sys.exit(bad != 0)
