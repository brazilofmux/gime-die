# Compares the netlist made by script (hcount86.v) with the Verilog read by hand (../verilog/gime_hcount.v, gime_hline.v).
# 1. the flip-flops: seven toggling stages in a chain, one clear; 2. yosys proves every gate output equal for all 1024 inputs. Deliberately wrong copies must fail.
import os, re, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/hcount86.v').read()
ff = [l.split()[3:] for l in src.splitlines() if re.match(r'//   \d+ \d+:', l)]; assert len(ff) == 7, ff
for i, (inv, q, clr, d, ck) in enumerate(ff):
    assert d == inv and clr == ff[0][2] and (i == 0 or ck == ff[i - 1][0]), ('stage', i, ff[i])
print('ok: 7 stages, each D = its own inverse, each clocked by the inverse of the one before, one clear', ff[0][2], 'clock', ff[0][4])
known = {}; [known.update({f[1]: f'h[{i}]', f[0]: f'~h[{i}]'}) for i, f in enumerate(ff)]; known.update(V6821='x5', H17275_2='idle', V6186='blank')
ins = re.search(r'\(input (.*?), output (.*?)\)', src); I, O = (x.split(', ') for x in ins.groups()); assert set(I) <= set(known), set(I) - set(known)
out = dict(V5324='p_start', V5628b='p_end', V5205='~b_start', V6758='~b_end', H18320='eol_n', H16713='open_n', H16717='close_n', V9150='eight_n', V5628='~p_end'); inner = {'V6302', 'V6331', 'H18183', 'H18461', 'V6792'}
assert set(O) == set(out) | inner, set(O) ^ (set(out) | inner)
top = f'''module t(input [6:0] h, input x5, idle, blank, output ok);
  wire p_start, p_end, b_start, b_end, eol_n, eight_n, open_n, close_n; wire {", ".join("n_" + o for o in O)};
  hcount86 a({", ".join(f".{i}({known[i]})" for i in I)}, {", ".join(f".{o}(n_{o})" for o in O)});
  gime_hgates b(h, x5, idle, p_start, p_end, b_start, b_end); gime_hline_gates c(h, eol_n, eight_n); gime_burst_gates d(h, blank, open_n, close_n);
  assign ok = {" & ".join(f"(n_{k} == {v})" for k, v in out.items())}; endmodule'''
def run(text):
    p = f'{here}/.t{os.getpid()}.v'; open(p, 'w').write(text + '\n' + top)
    try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_hcount.v ../verilog/gime_hline.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
    finally: os.remove(p)
r = run(src); print('proved: all outputs equal' if r.returncode == 0 else r.stdout[-2000:] + r.stderr[-2000:]); bad = r.returncode
for a, b in (('V6852, V6093', 'V6444, V6093'), ('(V7740 | H18183)', '(V7673 | H18183)'), ('~&{V7282, H18425', '~&{V7261, H18425')):
    assert src.count(a); w = run(src.replace(a, b, 1)); ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
sys.exit(bool(bad))
