# The whole 1987 list (chip87.csv) as one simulation: every cell is its own small model, an event goes from a wire to the cells that read it, and each cell answers after a delay.
# The delays are not measured: 1 step for clock cells, inverters and buffers, 2 for other gates, 3 for storage cells. They only keep the order of things on one clock edge. A pulse shorter than a cell's delay does not get through it.
# Only the pins of the chip are given from outside. Models, not cells: font ROM, palette, mapper, the inside of the data port. At power-on every wire and storage cell is random.
# Two cross-coupled gates that are let go in the same step would swing for ever, as no real pair does: after 1000 steps some gates are made one step slower.
# Tied wires: pins that end on a supply tap. The output is a C++ class with the ports of ../verilog/gime87_chip.v, for the test boards in ../verilog.
import os, random
from blk87 import *
def one(p): i, j = pinof(p); return CL[i]['net'][j]
RAMP = ['10,3284,BUF', '13,3910,BUF', '13,5344,BUF', '13,3666,BUF', '12,3283,BUF', '10,3738,BUF', '12,3561,BUF', '13,4261,BUF']               # input cells, pin 1 = the pad's wire
AP = ['16,19917', '14,19599', '15,19400', '20,19110', '36,20678', '37,20505', '37,20787', '37,20018', '31,20013', '25,19989', '34,17686', '37,17089', '37,17333', '37,13771', '37,13527', '37,14017']
BUSP = ['21,18528', '20,18070', '20,18524', '19,17584', '15,18457', '17,17097', '16,18000', '18,14095']                                           # the inner data wires
RLAT = ['9,4562', '7,10949', '7,11509', '7,6760', '9,3481', '9,4039', '7,7321', '8,11271']; RTRI = ['9,4640', '7,11039', '7,11599', '7,6850', '9,3571', '9,4129', '7,7411', '8,11355']
FLAG = ['22,17854', '22,19009', '22,20310', '19,17373', '18,17088', '17,18074', '17,19353', '16,19333', '14,18873', '19,19282', '18,19881', '18,19576']
FTRI = ['22,18486', '22,19641', '22,19683', '19,16750', '18,17717', '17,17454', '17,19989', '16,18712', '14,19499', '19,19915', '18,20509', '18,18950']
ZP = ['20,20586', '22,20936', '30,20476', '30,20893', '30,20194', '27,20020', '35,20686', '37,19886', '37,20373']                               # last inverters; the pad inverts once more
SP = ['20,20302,BUF', '20,20823,BUF', '34,16922,BUF']; RGBP = ['5,5933', '8,3255', '8,3421', '8,4616', '7,3170', '9,7714']                      # S0-S2; R1 G1 B1 R0 G0 B0
def near(col, row, kind): return min((abs(y - row), i, j) for i, d in enumerate(CL) if d['kind'] == kind and d['col'] == col for j, y in enumerate(d['rows']))[1:]
def cin(p, kind=None):                         # the wire on pin 1 of an input cell
    c, r = map(int, p.split(',')[:2]); k = p.split(',')[2] if p.count(',') == 2 else 'BUF'; i, j = min(((abs(d['rows'][0] - r), i, 1) for i, d in enumerate(CL) if d['col'] == c and d['kind'] == k))[1:]; return CL[i]['net'][1]
CE = {'NAND': '!({})', 'NOR': '!({})', 'AND': '{}', 'OR': '{}'}
def cexpr(k, a, o):
    if k in CE: return CE[k].format(('&' if 'AND' in k else '|').join(a[1:]))
    if k in ('N87_ADD1', 'N87_ADD2', 'N87_CNT', 'N87_DIV', 'XOR', 'MUX', 'MUX4', 'BUF', 'N87_SEL', 'AOI21', 'AOI22', 'AOI211', 'OAI21', 'OAI211', 'INV', 'CKB', 'N87_CLK', 'N87_GRP', 'N87_NUM'): return '1&(' + expr(k, a, o) + ')'
    if k == 'N87_DEC': return f"!(({a[6]}<<2|{a[8]}<<1|{a[7]})=={'013457'[o]})"
    if k == 'N87_M8': return '((' + '|'.join(f'{a[4 + i]}<<{i}' for i in range(8)) + f')>>({a[3]}<<2|{a[2]}<<1|{a[1]}))&1'
    raise KeyError(k)
def model(cells=None, fault=None):
    C = cells or CL; bad = C[fault[0]]['net'][fault[1]] if fault else None; ids = {}; I = lambda n: ids.setdefault(n, len(ids)); V = lambda n: f'v[{I(n)}]'; case = []; fan = {}; ns = [0]
    def st(): ns[0] += 1; return ns[0] - 1
    def cell(ins, body): case.append(body); [fan.setdefault(I(n), []).append(len(case) - 1) for n in dict.fromkeys(ins)]
    out = lambda n, e, d: f'put({I(n)},{e if n != bad else f"!({e})"},{d});'
    P = {}
    for r, t in zip(RLAT, RTRI): P[pinof(t + ',TRI')[0]] = C[pinof(r + ',LAT')[0]]['net'][0], 1                                                      # the short strip between a latch or a flag and its read gate is inside the row, no wire
    for f, t in zip(FLAG, FTRI): P[pinof(t + ',TRI')[0]] = C[pinof(f + ',FF')[0]]['net'][1], 2
    bus = [one(p + ',LAT') for p in BUSP]; tri = {n: [] for n in bus}; con = []
    for x, d in enumerate(C):
        k, n = d['kind'], d['net']; a = [V(m) for m in n]
        if k == 'TRI':
            q, s = P[x]; tri[n[0]].append((n[s], q)); continue
        if k == 'N87_PORT': con.append(n); continue
        if k in ('N87_FONT', 'N87_PAL', 'N87_MAP'): continue
        if k == 'CKH': cell([n[2]], out(n[0], f'!{a[2]}', 1) + out(n[1], a[2], 1)); continue
        if k in ('LAT', 'DLA', 'RFF', 'FF', 'TFF', 'DFF', 'SFF', 'N87_CNT', 'N87_DIV', 'N87_PH', 'N87_RSS', 'N87_RSF', 'N87_TXT', 'N87_TX0'):
            s = st(); S = f's[{s}]'
            rise = lambda c, e, clr: (lambda o: (f'{{u8 c={c}; if(c&&!s[{o}]){S}={e}; s[{o}]=c;}}' + (f'if(!{clr}){S}=0;' if clr else '')))(st())
            if k == 'LAT': b, ins = f'if({a[3]}){S}={a[5]}; if(!{a[2]}){S}=0;', n[2:]; q = (0, 1)
            elif k == 'DLA': b, ins, q = f'if({a[2]}){S}={a[1]};', n[1:], (0,)
            elif k == 'N87_PH': b, ins, q = f'if({a[3]}){S}={a[2]};', n[2:4], (0, 1)
            elif k == 'RFF': m = st(); b, ins, q = f'if({a[3]})s[{m}]={a[5]}; if(!{a[2]})s[{m}]=0; if({a[4]}){S}=s[{m}]; if(!{a[2]}){S}=0;', n[2:], (1, 0)
            elif k == 'FF': b, ins, q = rise(a[4], a[3], a[2]), n[2:], (1, 0)
            elif k == 'DFF': b, ins, q = rise(a[3], a[2], None), n[2:], (1, 0)
            elif k == 'TFF': b, ins, q = rise(a[3], '!' + S, a[2]), n[2:], (1, 0)
            elif k == 'SFF': b, ins, q = rise(a[4], '!' + S, None) + f'if(!{a[2]}){S}=1; if(!{a[3]}){S}=0;', n[2:], (1, 0)
            elif k == 'N87_CNT': b, ins, q = rise(a[8], f'{a[5]}?{a[6]}:{a[4]}^{S}', a[2]), [n[2]] + n[4:7] + [n[8]], (1, 0)
            elif k == 'N87_DIV': b, ins, q = rise(a[6], f'{a[4]}^{S}', a[2]), [n[2], n[4], n[6]], (1, 0)
            elif k == 'N87_RSS': b, ins, q = rise(a[3], f'{a[4]}?{a[6]}:{a[5]}', a[2]), n[2:], (0, 1)
            elif k == 'N87_RSF': b, ins, q = rise(a[3], '!' + a[4], a[2]), n[2:], (0, 1)              # the clear drives output 1 high
            elif k == 'N87_TXT': b, ins, q = rise(a[5], f'{a[1]}?{a[2]}:{a[3]}', a[6]), n[1:4] + n[5:7], (0,)
            else: b, ins, q = rise(a[3], a[1], a[4]), [n[1], n[3], n[4]], (0,)
            if k[4:] in ('TXT', 'TX0'): b += f'if({a[-2]})odd|=1;'; ins = ins + [n[-2]]
            cell(ins, b + out(n[q[0]], S, 3) + (out(n[q[1]], '!' + S, 3) if len(q) > 1 else ''))
            if k in ('N87_CNT', 'N87_DIV'): cell([n[1], n[4]], out(n[3], cexpr(k, a, 3), 2))
            continue
        for o in range(2 if k in ('CKB', 'N87_CLK') else 2 if k == 'N87_ADD1' else 3 if k == 'N87_ADD2' else 6 if k == 'N87_DEC' else 4 if k in ('N87_GRP', 'N87_NUM') else 1):
            cell([m for m in INP(x)], out(n[o], cexpr(k, a, o), 1 if k in ('CKB', 'N87_CLK', 'INV', 'BUF') else 2))
    mem = {k: C[next(i for i, d in enumerate(C) if d['kind'] == k)]['net'] for k in ('N87_FONT', 'N87_PAL', 'N87_MAP')}; f = mem['N87_FONT']; bits = lambda L: '|'.join(f'{V(n)}<<{len(L) - 1 - i}' for i, n in enumerate(L))
    cell(f[5:15], f'{{unsigned g=({bits(f[5:15])})*5; ' + ''.join(out(f[n], f'fontp[(g+{4 - n})/32]>>((g+{4 - n})%32)&1', 3) for n in range(5)) + '}')
    for k, m in (('N87_PAL', 'pal'), ('N87_MAP', 'map')):
        n = mem[k]; cell(n[6:10] + n[11:18], f'{{unsigned g={bits(n[6:10])}; if({V(n[11])}){m}[g]={bits(n[12:18])}; ' + ''.join(out(n[o], f'{m}[g]>>{5 - o}&1', 3) for o in range(6)) + '}')
    port = {n[0]: n[1] for n in con}; assert set(port) == set(bus)
    for b, n in enumerate(bus):
        d = [(p, q) for p, q in tri[n]] + ([(mem[k][10], mem[k][5 - b]) for k in ('N87_PAL', 'N87_MAP')] if b < 6 else []); on = '+'.join(V(p) for p, _ in d); val = '|'.join(f'({V(p)}&{V(q)})' for p, q in d)
        cell([port[n], f'pin_d{b}'] + [x for pq in d for x in pq], f'{{u8 h={V(port[n])}; int k={on}; if(!h)k++; if(k){{u8 y={val}|(!h&{V(f"pin_d{b}")}); ' + out(n, 'y', 3) + f'}} if(k>1)clash=1; else if(clash==1&&0)clash=0;}}')
    ext = {f'pin_a{i}': cin(p) for i, p in enumerate(AP)} | {f'pin_r{i}': cin(p) for i, p in enumerate(RAMP)}
    ext |= {'pin_rw': cin('10,4540,BUF'), 'pin_ck': cin('11,3560,BUF'), 'pin_rst_n': cin('14,13603,BUF'), 'pin_test': cin('34,20719,BUF'), 'pin_il0': cin('16,18353,INV'), 'pin_il1': cin('15,19820,INV'), 'pin_il2': cin('15,20625,INV')}
    free = sorted({n for d in C for j, n in enumerate(d['net']) if n not in DRV} - set(bus) - set(ext.values()) - {n for n in ids if n[0] == 'P'} - {n for n in {m for d in C for m in d['net']} if n[0] == 'P'})
    look = dict(e='9,11524', q='8,9739', ras='10,3456', cas='10,4222', wa='11,4182', wb='10,4014', irq='16,16810', firq='14,15107', hs='11,4405,BUF', vs='36,13427,BUF', oe='16,13366,BUF', bh='7,4051,DFF', bv='24,16918', a='35,13631', b='10,5268', c='35,13422')
    return dict(case=case, fan=fan, ids=ids, ns=ns[0], ext=ext, bus=bus, free=free, look={k: one(p) for k, p in look.items()} | {f'z{i}': one(p + ',INV') for i, p in enumerate(ZP)} | {f's{i}': one(p) for i, p in enumerate(SP)} | {f'c{5 - i}': one(p) for i, p in enumerate(RGBP)}, out=out, V=V, I=I)
def top(seed=1987, fault=None, name='p_gime86__chip'):
    M = model(fault=fault); I = M['I']; t1 = set(); t0 = set()
    for n in M['free']:
        use = [(CL[i]['kind'], CL[i]['col'], CL[i]['rows'][0], j) for i, j in loads(n)]
        k = {(u[0], u[3]) for u in use}
        if k <= {('FF', 3), ('N87_CNT', 4), ('N87_DIV', 4), ('MUX', 3)}: t1.add(n)
        else: t0.add(n)
    M['t1'], M['t0'] = t1, t0
    for n in list(M['ext'].values()) + M['bus'] + list(M['look'].values()) + sorted(t1 | t0) + [f'pin_d{b}' for b in range(8)]: I(n)
    N = len(M['ids']); L = lambda k: f'v[{I(M["look"][k])}]'; rnd = random.Random(seed); R = (lambda n: rnd.getrandbits(n)) if seed else (lambda n: 0); off = []; fl = []
    for i in range(N): off.append(len(fl)); fl += M['fan'].get(i, [])
    off.append(len(fl)); known = set(M['ext'].values()) | t0 | t1
    init = ''.join(f'v[{i}]={R(1)};' for n, i in M['ids'].items() if n not in known) + ''.join(f'v[{I(n)}]=1;' for n in sorted(t1)) + ''.join(f's[{i}]={R(1)};' for i in range(M['ns'])) + ''.join(f'pal[{i}]={R(6)};map[{i}]={R(6)};' for i in range(16))
    fan = f'static const unsigned short off[]={{{",".join(map(str, off))}}},fl[]={{{",".join(map(str, fl))}}};'; e = M['ext']; X = lambda k: I(e[k]); half = 400
    return M, f'''#include <cstdint>
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <cstring>
namespace cxxrtl {{ template <size_t B> struct value {{ uint32_t data[(B + 31) / 32] = {{}}; }}; }}
namespace netlist {{ typedef unsigned char u8; {fan}
static const int N={N},NC={len(M['case'])}; struct {name} {{ template <size_t B> using V = cxxrtl::value<B>;
  V<1> p_ck, p_rst, p_test__pin, p_rw, p_d__oe, p_e, p_q, p_irq__n, p_firq__n, p_ras__n, p_cas__n, p_wea__n, p_web__n, p_hsync__n, p_vsync__n, p_inside, p_hs, p_vs; V<16> p_a; V<8> p_d__in, p_d__out, p_ramd; V<3> p_il, p_s, p_video; V<9> p_z; V<5120> p_font;
  V<2> p_r, p_g, p_b; bool commit() {{ return false; }}
  u8 v[N]={{}},nx[N],s[{M['ns']}],pal[16],map[16],mark[NC]={{}}; bool first=true; int odd=0,clash=0,longest=0; long evals=0,clashes=0; const uint32_t *fontp=p_font.data;
  unsigned at[N]={{}}; struct Ev {{ unsigned short n; u8 x; unsigned at; }}; Ev w[8][8192]; int c[8]={{0}}, t=0, k=0; unsigned short todo[NC]; int nt=0;
  inline void put(int n,u8 x,int d) {{ if(nx[n]==x) return; nx[n]=x; at[n]++; if(v[n]==x) return; if(k>1000)d+=n>>(k>>6&7)&1; int j=(t+d)&7; w[j][c[j]++]={{(unsigned short)n,x,at[n]}}; }}
  void ask(int n) {{ for(int j=off[n];j<off[n+1];j++) if(!mark[fl[j]]) {{ mark[fl[j]]=1; todo[nt++]=fl[j]; }} }}
  void cell(int i) {{ switch(i) {{
{chr(10).join(f"case {i}: {b} break;" for i, b in enumerate(M['case']))}
  }} }}
  void work() {{ for(int i=0;i<nt;i++) {{ int k=todo[i]; mark[k]=0; cell(k); }} evals+=nt; nt=0; }}
  void eval() {{
    if(first) {{ {init} memcpy(nx,v,N); for(int i=0;i<NC;i++) {{ mark[i]=1; todo[nt++]=i; }} first=false; }}
    #define IN(n,x) {{ u8 y=(x); if(v[n]!=y) {{ v[n]=nx[n]=y; ask(n); }} }}
    IN({X('pin_ck')},p_ck.data[0]) IN({X('pin_rst_n')},!p_rst.data[0]) IN({X('pin_test')},p_test__pin.data[0]) IN({X('pin_rw')},p_rw.data[0])
    {"".join(f"IN({X(f'pin_a{i}')},p_a.data[0]>>{i}&1) " for i in range(16))}{"".join(f"IN({X(f'pin_r{i}')},p_ramd.data[0]>>{i}&1) " for i in range(8))}{"".join(f"IN({I(f'pin_d{i}')},p_d__in.data[0]>>{i}&1) " for i in range(8))}{"".join(f"IN({X(f'pin_il{i}')},p_il.data[0]>>{i}&1) " for i in range(3))}
    clash=k=0; work();
    for(;c[0]|c[1]|c[2]|c[3]|c[4]|c[5]|c[6]|c[7];k++) {{ t=(t+1)&7; int m=c[t]; c[t]=0; for(int i=0;i<m;i++) {{ Ev x=w[t][i]; if(at[x.n]==x.at) {{ v[x.n]=x.x; ask(x.n); }} }} work(); if(k>4000) {{ fprintf(stderr,"a loop does not settle\\n"); exit(3); }} }}
    if(k>longest)longest=k; if(clash)clashes++;
    p_e.data[0]={L('e')}; p_q.data[0]={L('q')}; p_ras__n.data[0]=!{L('ras')}; p_cas__n.data[0]=!{L('cas')}; p_web__n.data[0]=!{L('wa')}; p_wea__n.data[0]=!{L('wb')}; p_d__oe.data[0]={L('oe')};
    p_z.data[0]={"|".join(f"(uint32_t)!{L(f'z{i}')}<<{i}" for i in range(9))}; p_s.data[0]={"|".join(f"(uint32_t)!{L(f's{i}')}<<{i}" for i in range(3))}; p_irq__n.data[0]=!{L('irq')}; p_firq__n.data[0]=!{L('firq')};
    p_hs.data[0]={L('hs')}; p_vs.data[0]={L('vs')}; p_hsync__n.data[0]=!p_hs.data[0]; p_vsync__n.data[0]=!p_vs.data[0]; p_inside.data[0]=!({L('bh')}|{L('bv')});
    p_d__out.data[0]={"|".join(f"(uint32_t)v[{I(n)}]<<{b}" for b, n in enumerate(M['bus']))};
    uint32_t q={"|".join(f"(uint32_t)!{L(f'c{b}')}<<{b}" for b in range(6))}; p_r.data[0]=(q>>5&1)<<1|(q>>2&1); p_g.data[0]=(q>>4&1)<<1|(q>>1&1); p_b.data[0]=(q>>3&1)<<1|(q&1);
    p_video.data[0]=!{L('c')}<<2|!{L('a')}<<1|!{L('b')};
  }} }}; }}
namespace cxxrtl_design {{ using netlist::{name}; }}
'''
if __name__ == '__main__':
    M, text = top(); print(len(CL), 'cells,', len(M['ids']), 'wires'); print('tied high:', *[(n, [(CL[i]['kind'], CL[i]['col'], CL[i]['rows'][0], j) for i, j in loads(n)]) for n in sorted(M['t1'])], sep='\n  '); print('tied low:', *[(n, [(CL[i]['kind'], CL[i]['col'], CL[i]['rows'][0], j) for i, j in loads(n)]) for n in sorted(M['t0'])], sep='\n  ')
