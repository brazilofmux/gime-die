# The fetch side of the 1987: start-up ring, load of the pixel register, which bytes are fetched when, step clock of the FF9F counter, dot clock (fetch87), and
# RAS, CAS, the write enables and the address switch (ram87). Script-made netlist against verilog/gime87_*.v, gime_dotclock.v, gime_ramctl.v.
import sys
from blk87 import *
def cell(p): return CL[pinof(p)[0]]['net']
T1,T2,T3,T4=(cell(p) for p in ('13,11657,RFF','13,9390,RFF','12,10716,RFF','11,10573,RFF')); L1,L2=cell('13,10219,LAT'),cell('13,9918,LAT')
assert L1[5]==T1[1] and L2[5]==L1[0] and T2[5]==L2[0] and T3[5]==T2[1] and T4[5]==T3[1]; print('ring: t1 -> two latches -> t2 -> t3 -> t4')
assert L1[3]==L2[4] and L1[4]==L2[3] and len({t[3]+t[4] for t in (T1,T2,T3,T4)})==1 and {T1[3],T1[4]}=={L1[3],L1[4]} and len({t[2] for t in (T1,T2,T3,T4,L1,L2)})==1; print('one pair of clocks, the latches on opposite halves; one clear, the divider\'s')
N=N_('12,11304'),cell('13,11657,RFF')[5]
M={'22,13676':'gfx','36,13564':'hres[2]','27,13554':'hres[1]','24,14338':'attr','6,8068':'cres1'}
D=[cell(p+',N87_DIV') for p in ('13,5061','12,7120','13,6703','13,6005','12,5655','12,4956','12,3700')]
given=dict(M)
for i,d in enumerate(D): given[d[1]]=f'v[{i}]'; given[d[0]]=f'~v[{i}]'
for n,t in (('t1',T1),('t2',T2),('t3',T3),('t4',T4)): given[t[1]]=n; given[t[0]]='~'+n
given[L1[0]]='l1'; given[L1[1]]='~l1'; given[L2[0]]='l2'; given[L2[1]]='~l2'
inp='input [6:0] v, input [2:1] hres, input gfx, attr, cres1, t1, l1, l2, t2, t3, t4, vis'
body="""  wire txt=~gfx, n1=v[3], h0=v[4], h1=v[5], h2=v[6], pulse_n=~(t2 & ~t1); wire ld,x_n,w_n,sel,st,m16,m32,m64,m128,s14,s7,s3,dot;
  gime87_load a(.pulse_n(pulse_n),.n1(n1),.h0(h0),.h1(h1),.hres(hres),.gfx(gfx),.txt(txt),.load(ld));
  gime87_fetch b(.n1(n1),.h0(h0),.h1(h1),.h2(h2),.hres(hres),.attr(attr),.gfx(gfx),.txt(txt),.strobe(n1 & t1 & t2 & t3 & t4),.p(t1 & ~l2 & ~n1),.x_n(x_n),.w_n(w_n),.sel(sel));
  gime87_vsel c(.hres(hres),.attr(attr),.gfx(gfx),.txt(txt),.m16(m16),.m32(m32),.m64(m64),.m128(m128)); gime87_xclk d(.vis(vis),.p(m16 | m32),.q(m16 | m64),.n1(n1),.h({h2,h1,h0}),.step(st));
  gime_dotrate e(.hres(hres),.cres({cres1,attr}),.gfx(gfx),.txt(txt),.sel14(s14),.sel7(s7),.sel3(s3)); gime_dotclock f(.f2(v[0]),.f1(v[1]),.t(v[2]),.n1(n1),.sel14(s14),.sel7(s7),.sel3(s3),.dot(dot));"""
ok=run('fetch87',inp,body,{'12,10776':'ld','9,7612':'sel','5,6939':'x_n','5,7778':'w_n','11,11651':'st','11,4820':'dot'},{**given,'7,6288':'vis'},
 ['gime87_load.v','gime87_fetch.v','gime87_vsel.v','gime87_xcount.v','gime87_timer.v','gime_dotclock.v'],mut=24)
g2={k:v for k,v in given.items() if k not in M}; g2.update({'8,11552':'ram','10,11518':'fast',D[0][2]:'rst_n','13,7156':'hold','10,4540':'rw','12,5762':'a0'})
inp='input [6:0] v, input t1, l1, l2, t2, t3, t4, ram, fast, rst_n, hold, rw, a0'      # hold = the loop 12 7228 / 13 7156 before this moment; c0 = its other half for that value
body="""  wire u,hn,ras,cas,w0,w1,s1, c0=~(hold & l1 & rst_n);
  gime87_ramctl a(.c16(v[3]),.t1(t1),.l1(l1),.t2(t2),.ram(ram),.h0(v[4]),.fast(fast),.rst_n(rst_n),.hold(hold),.u(u),.hold_next(hn),.ras_n(ras),.cas_n(cas));
  gime87_we b(.rw(rw),.c16(v[3]),.s(ras),.t(c0),.u(u),.sel(a0),.we0_n(w0),.we1_n(w1)); gime_colsel c(.c16(v[3]),.u(u),.l2(l2),.s1(s1));"""
ok&=run('ram87',inp,body,{'10,11343':'u','12,11415':'ras','12,7228':'(hn==hold) ? cas : c0','12,5864':'w0','12,5969':'w1','13,10744':'s1','10,3456':'~ras','10,4222':'~c0','11,4182':'~w0','10,4014':'~w1'},g2,
 ['gime87_ramctl.v','gime87_we.v','gime_ramctl.v'],mut=24,lat={'13,7156':'hn'})
sys.exit(not ok)
