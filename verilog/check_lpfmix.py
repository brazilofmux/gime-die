# FF99 lines-per-field changed INSIDE the frame: runs gime_vcount.v line by line through the eight cases Luc Dion measured on a 1986
# and a 1987 (github.com/Frozenbeefpie/gime-measurements, section 13, CC BY 4.0) and compares the picture's first and last lines.
# Lines are counted from field sync, which starts on the last line: FS + 0 = the line that sets the end flip-flop, FS + 1 and 2 = line 0.
# The gates are evaluated by yosys (all 512 lines, the four settings used); only the walk through the frame is Python. (YOSYS=path to override.)
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__))
SET = [(0, 0), (0, 2), (0, 3), (1, 0)]                    # (50 Hz bit, lines per field) used by the cases
top = '''module lpfmix_table(output [511:0] last_n, first, final_);
  genvar i; generate for (i = 0; i < 512; i = i + 1) begin : g
    wire [8:0] k = i; wire [7:0] s;
    gime_vcount u(k, 1'd%d, 2'd%d, last_n[i], first[i], final_[i], s);
  end endgenerate
endmodule'''
def table(st):
    with tempfile.TemporaryDirectory() as d:
        open(f'{d}/t.v', 'w').write(top % st)
        r = subprocess.run([os.environ.get('YOSYS', 'yosys'), '-p', f'read_verilog gime_vcount.v {d}/t.v; hierarchy -top lpfmix_table; proc; flatten; opt; '
                            f'write_json {d}/t.json'], cwd=here, capture_output=True, text=True)
        if r.returncode: print(r.stdout[-2000:] + r.stderr); sys.exit(1)
        p = json.load(open(f'{d}/t.json'))['modules']['lpfmix_table']['ports']
        return {n: [int(b) for b in p[n]['bits']] for n in p}   # fails if anything did not reduce to a constant 0 or 1
with ThreadPoolExecutor(4) as ex: T = dict(zip(SET, ex.map(table, SET)))
at = lambda n, line, h50, lpf: T[h50, lpf][n][line]
def frame(setting, frames=4):
    line, end, border = 0, 0, 1; edges = []                # border latch: reset leaves it high
    # find the last line first, so that FS + 0 is known
    while at('last_n', line, 0, 0): line += 1
    for f in range(frames):
        edges = []; fs = 0
        while True:
            h50, lpf = setting(fs)
            new = 1 if at('final_', line, h50, lpf) else 0 if at('first', line, h50, lpf) else border
            if new != border: edges.append((fs, 'border' if new else 'picture'))
            border = new
            end_next = 1 - at('last_n', line, h50, lpf); line = 0 if end or end_next else line + 1; end = end_next
            fs += 1
            if not at('last_n', line, *setting(0)): break
    return edges, border, fs
L192, L225, NONE = (0, 0), (0, 3), (0, 2)
cases = [('192', lambda n: L192, 43, 235), ('225', lambda n: L225, 26, 251),
  ('225, 192 from 100', lambda n: L225 if n < 100 else L192, 26, 235), ('192, 225 from 100', lambda n: L192 if n < 100 else L225, 43, 251),
  ('192, 10 from 100, 225 from 245', lambda n: L192 if n < 100 else NONE if n < 245 else L225, 43, 251),
  ('192, 10 from 100, 192 from 245', lambda n: L192 if n < 100 else NONE if n < 245 else L192, 'picture', None),
  ('10, 192 from 120', lambda n: NONE if n < 120 else L192, 'border', None),
  ('10, 192 + 50 Hz from 60 to 90, 10', None, 70, 235)]
bad = 0
for name, s, a, b in cases:
    if s is None: s = lambda n: NONE if n < 60 else (1, 0) if n < 90 else L192
    e, last, n = frame(s); got = dict((k, v) for v, k in e)
    ok = (not e and last == (a == 'border')) if b is None else (got == {'picture': a, 'border': b})
    bad |= not ok or n != 263; print('ok  ' if ok else 'FAIL', name, e or ('border' if last else 'picture') + ' everywhere', f'{n} lines')
print('all eight as measured' if not bad else 'NOT the same as measured'); sys.exit(1 if bad else 0)
