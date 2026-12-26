# A CoCo 3 on the netlist: the joined cells of check_joined86.py in the place of the GIME, on the board of ../verilog/sim86_coco.cc (a 6809, 512K of RAM, two PIAs, a keyboard; the ROM is your own file, it is not part of this project).
# Nothing is given to the cells but what the pins of the chip get: crystal, RESET, TEST, interrupts, address, R/W, data and the RAM's data. E, Q, RAS, CAS, the write enables, S0-S2 and what the processor reads all come out of the cells.
# Not cells: the font ROM and the 16 x 6 bits each of the mapper and the palette (models). The state at power-on is random.
# TRACE=file writes the instructions the 6809 runs, as ../verilog/boot86.py does: the two files must be the same, and so must the pictures.
# usage: boot86.py coco3.rom out.png seconds ['keys, \n = ENTER']            BASIC is ready after 0.75 s of the machine's time; typing starts at 0.9 s. The RAM and the last picture go beside out.png as .ram and .bin
import os, random, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); src = open(here + '/check_joined86.py').read(); sys.path.insert(0, here)
def build(tmp, fault=None):
    J = {'__file__': here + '/check_joined86.py', '__name__': 'x'}; exec(src[:src.index('def run(cells')], J); cells, at, IN = J['cells'], J['at'], J['IN']
    if fault: cells = fault(J)
    c = J['code'](cells); ids = {}; EN = at('bus86', 'V25095')
    # code() numbers the wires as it meets them; the list of watched wires at its end, made longer, tells the numbers
    W = dict(E=EN, Q=at('bus86', 'V24590'), RAS=at('ram86', 'V25127'), CAS=at('ram86', 'W9845'), WA=at('ram86', 'H11065'), WB=at('ram86', 'H11310'), OE=at('bus86', 'H3857'), IRQ=at('irq86', J['IRQ']['out'](14, 3177)[2:]), FIRQ=at('irq86', J['IRQ']['out'](14, 3387)[2:]), LOAD=J['LOAD'])
    W |= {f'Z{i}': at('ram86', n) for i, n in enumerate(J['R86']['Z'])} | {f'S{i}': at('select86', J['SPIN'](*q)) for i, q in enumerate(((19, 9627), (14, 6355), (14, 4083)))} | {f'P{b}': p for b, p in enumerate(J['RP'])} | {f'V{i}': p for i, p in enumerate(J['VID'])} | {f'F{i}': p for i, p in enumerate(J['ROW'][:3] + J['FA'])}
    names = list(W); OUT = J['OUT']; k0 = list(OUT)
    J['OUT'] = OUT | {'boot_' + n: ('', W[n], 0) for n in names}; old = J['root'], J['key']; J['key'] = lambda b, n: n if b == '' else old[1](b, n); J['root'] = lambda k: k if k in W.values() else old[0](k); c = J['code'](cells)
    now = c[c.index('u64 now[]={') + 11:]; now = now[:now.index('};')].split(','); D = dict(zip(names, (x.strip() for x in now[len(k0):]))); assert len(now) == len(k0) + len(names) and all(re.fullmatch(r'v\[\d+\]', x) for x in D.values()), D
    head = c[:c.index('int main(void){')]; init = c[c.index('int main(void){') + 15:c.index('u64 old[')]
    pick = lambda n, inv=0: f'(({D[n]}{"==0" if inv else "!=0"})?1u:0u)'
    bits = lambda f, r, inv=0: '|'.join(pick(f'{f}{i}', inv) + f'<<{i}' for i in r)
    open(tmp + '/top.cc', 'w').write('#include <cstdint>\n#include <cstddef>\n#include <cstdio>\n#include <cstdlib>\n#include <cstring>\nnamespace netlist {\n' + '\n'.join(l for l in head.splitlines() if not l.startswith('#include')).replace('typedef unsigned long long u64;', 'typedef unsigned char u64;').replace('ull', '') + f'''
}}
namespace cxxrtl {{ template <size_t B> struct value {{ uint32_t data[(B + 31) / 32] = {{}}; }}; }}
namespace netlist {{ struct p_gime86__chip {{ template <size_t B> using V = cxxrtl::value<B>;
  V<1> p_ck, p_rst, p_test__pin, p_rw, p_d__oe, p_e, p_q, p_irq__n, p_firq__n, p_ras__n, p_cas__n, p_wea__n, p_web__n, p_hsync__n, p_vsync__n, p_inside, p_hs, p_vs; V<16> p_a; V<8> p_d__in, p_d__out, p_ramd; V<3> p_il, p_s, p_video; V<9> p_z; V<5120> p_font; V<2> p_r, p_g, p_b; bool first = true;
  bool commit() {{ return false; }}
  void eval() {{
    if (first) {{ {init} }}
    ck = p_ck.data[0] ? ~0 : 0; rst = p_rst.data[0] ? 0 : ~0; test = p_test__pin.data[0] ? ~0 : 0; rw = p_rw.data[0] ? ~0 : 0; ff = p_a.data[0] >> 8 == 255 ? ~0 : 0;
    for (int i = 0; i < 16; i++) ab[i] = p_a.data[0] >> i & 1 ? ~0 : 0;
    for (int i = 0; i < 8; i++) {{ db[i] = p_d__in.data[0] >> i & 1 ? ~0 : 0; rb[i] = p_ramd.data[0] >> i & 1 ? ~0 : 0; }}
    for (int i = 0; i < 3; i++) il[i] = p_il.data[0] >> i & 1 ? ~0 : 0;
    if (first) {{ settle(1); settle(1); first = false; }}
    for (int n = 0; n < 8; n++) {{
      if (settle(0) >= 200) {{ fprintf(stderr, "a loop does not settle\\n"); exit(3); }}
      uint32_t f = {bits('F', range(10))}; bool more = false; for (int b = 0; b < 5; b++) {{ u64 x = p_font.data[(f * 5 + b) / 32] >> (f * 5 + b) % 32 & 1 ? ~0 : 0; more |= x != fp[b]; fp[b] = x; }}
      if (e != {D['E']}) {{ e = {D['E']}; more = true; }}      // E's way from its flip-flop to the registers, west across the chip (by eye, NOTES.md)
      if (late != {D['LOAD']}) {{ late = {D['LOAD']}; more = true; }}      // as in check_joined86.py: the race at the first picture line
      if (!more) break;
    }}
    settle2();
    p_e.data[0] = {pick('E')}; p_q.data[0] = {pick('Q')}; p_ras__n.data[0] = {pick('RAS', 1)}; p_cas__n.data[0] = {pick('CAS', 1)}; p_wea__n.data[0] = {pick('WA', 1)}; p_web__n.data[0] = {pick('WB', 1)}; p_d__oe.data[0] = {pick('OE')};
    p_z.data[0] = {bits('Z', range(9), 1)}; p_s.data[0] = {bits('S', range(3), 1)}; p_irq__n.data[0] = {pick('IRQ', 1)}; p_firq__n.data[0] = {pick('FIRQ', 1)}; p_hs.data[0] = {pick('V3')}; p_vs.data[0] = {pick('V4')}; p_hsync__n.data[0] = !p_hs.data[0]; p_vsync__n.data[0] = !p_vs.data[0];
    uint32_t c = {bits('P', range(6), 1)}, d = 0; for (int b = 0; b < 8; b++) d |= (uint32_t)(bu[b] != 0) << b; p_d__out.data[0] = d; p_r.data[0] = (c >> 5 & 1) << 1 | (c >> 2 & 1); p_g.data[0] = (c >> 4 & 1) << 1 | (c >> 1 & 1); p_b.data[0] = (c >> 3 & 1) << 1 | (c & 1);
    p_video.data[0] = {pick('V2', 1)} << 2 | {pick('V0', 1)} << 1 | {pick('V1', 1)};
  }} }}; }}
namespace cxxrtl_design {{ using netlist::p_gime86__chip; }}
''')
    subprocess.run([os.environ.get('CXX', 'c++'), '-std=c++14', '-O2', '-w', '-Wno-narrowing', '-I' + tmp, root + '/verilog/sim86_coco.cc', '-o', tmp + '/sim'], check=True); return len(cells)
def boot(tmp, rom, sec, keys=''):
    out = tempfile.mkdtemp(dir=tmp); r = subprocess.run([tmp + '/sim', rom, root + '/rom/gimecharset.bin', out, str(sec), keys.replace('\\n', '\n'), '0.9'], capture_output=True, text=True); return out, r
def picture(name, png):
    c = np.fromfile(name, np.uint8).reshape(-1, 912) & 63; im = np.stack([((c >> 5 - i & 1) * 2 + (c >> 2 - i & 1)) * 85 for i in range(3)], -1).astype(np.uint8); Image.fromarray(im).resize((912, 2 * len(im)), 0).save(png)
if __name__ == '__main__':
    rom, png, sec = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
    with tempfile.TemporaryDirectory() as tmp:
        n = build(tmp); out, r = boot(tmp, rom, sec, (sys.argv[4:] + [''])[0]); print(r.stdout[-1200:], r.stderr[-500:], sep='')
        s = sorted(f for f in os.listdir(out) if f[0] == 's' and f.endswith('.bin'))
        if r.returncode or not s: sys.exit(f'stopped, code {r.returncode}')
        picture(out + '/' + s[-1], png); [open(png[:-4] + x, 'wb').write(open(out + '/' + f, 'rb').read()) for x, f in (('.ram', 'ram.bin'), ('.bin', s[-1]))]; print(f'{png}: {n} cells')
