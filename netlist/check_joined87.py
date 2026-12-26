# The whole 1987 netlist (chip87.csv, joined by joined87.py) in the tests of ../verilog/check_chip87.py and check_video87.py: driven by nothing but 6809 bus cycles and the RAM's data.
# Memory and mapper, frames in text and graphics modes, palette and its mark on the screen, timer, interrupts, start address, and composite video decoded like a TV does it.
# The numbers are the documented ones and those measured on real 1987 chips by Luc Dion (gime-measurements, CC BY 4.0) and Daniel Spears (gime-data, CC BY-SA 4.0).
# Two power-on states. Then copies with one gate the wrong way round, chosen at random: each must fail somewhere, or its gate is listed. usage: check_joined87.py [copies]   (default 24)
import os, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); sys.path[:0] = [root + '/verilog', here]      # both folders have a check_video87.py: here the Verilog one is meant
import joined87 as J, check_frame86 as F, check_chip87 as K, check_chip86 as C, check_video87 as W, check_video86 as V
from blk87 import CL, loads
def make(tmp, tag, seed=1987, fault=None):
    d = f'{tmp}/{tag}'; os.mkdir(d); open(d + '/top.cc', 'w').write(J.top(seed, fault)[1]); b = root + '/verilog/sim86_chip.cc'
    subprocess.run([F.cxx, '-std=c++14', '-O2', '-w', '-Wno-narrowing', '-I' + d, b, '-o', d + '/sim'], check=True); return d
def video(d):
    try: return V.test(d)
    except Exception as e: return ['cannot be decoded: ' + type(e).__name__], ''
if __name__ == '__main__':
    g = random.Random(3); C.ROM = bytes(g.randrange(256) for _ in range(32768)); C.CART = bytes(g.randrange(256) for _ in range(32768)); bad = 0
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(8) as pool:
        open(tmp + '/rom', 'wb').write(C.ROM); open(tmp + '/cart', 'wb').write(C.CART); D = list(pool.map(lambda s: make(tmp, f's{s}', s), (1987, 7))); v = [pool.submit(video, d) for d in D]
        for (s, n), e in zip([(s, t[0]) for s in (1987, 7) for t in C.tests()], pool.map(lambda q: C.one(*q)[1], [(d, t) for d in D for t in C.tests()])): bad += bool(e); print('%-6d%-24s %s' % (s, n, e or 'right'), flush=True)
        for r in v: e, t = r.result(); bad += len(e); print('composite video:', *(e or ['right: ' + t]), sep=' ')
        G = [(i, 0) for i, d in enumerate(CL) if d['kind'] in ('NAND', 'NOR', 'AND', 'OR', 'INV', 'BUF', 'MUX', 'AOI21', 'OAI21', 'OAI211', 'XOR', 'MUX4', 'N87_CNT', 'LAT', 'FF')]
        def one(q):
            k, f = q; d = make(tmp, f'b{k}', 1987, f); few = C.tests(True); more = [t for t in C.tests() if t[0] not in {x[0] for x in few}]
            for t in few + more:
                try: e = C.one(d, t)[1]
                except (subprocess.TimeoutExpired, FileNotFoundError, IndexError, ValueError): e = 'stands still'      # no picture, no answer
                if e: return t[0]
            return 'composite video' if video(d)[0] else None
        B = random.Random(1987).sample(G, int((sys.argv[1:] + ['24'])[0])); got = list(pool.map(one, enumerate(B)))
        for (i, _), r in zip(B, got):
            if not r: print('gate the wrong way round, nothing noticed:', CL[i]['kind'], CL[i]['col'], CL[i]['rows'][0], '' if loads(CL[i]['net'][0]) else '(nothing on the die reads this wire)')
        print('one gate the wrong way round:', sum(map(bool, got)), 'of', len(B), 'copies noticed')
    sys.exit(bool(bad))
