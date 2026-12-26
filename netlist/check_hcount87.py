# The line of the 1987: crystal divider and first three bits of the line position (one carry chain), the four ripple stages above, end of line, sync,
# picture window, blanking and colour burst window. Script-made netlist against verilog/gime87_*.v and gime_hline.v. The seven stages are one kind of cell
# (N87_DIV: inverse output, output, clear, carry out, carry in, two clocks); that such a stage turns over when its carry in is high is inferred, as in the FF9F counter.
import sys; from blk87 import *
def cell(p): return CL[pinof(p)[0]]['net']
D=[cell(p+',N87_DIV') for p in ('13,5061','12,7120','13,6703','13,6005','12,5655','12,4956','12,3700')]                   # crystal/2, /4, /8, /16, h0, h1, h2
F=[cell(p+',FF') for p in ('10,7299','8,5934','7,5098','10,6139')]; HQ=cell('9,5273,FF')                                 # h3 to h6; the end-of-line flip-flop
ck={tuple(d[5:7]) for d in D}; K=cell('13,3352,CKB'); assert ck=={(K[1],K[0])}; print('seven stages on one pair of clock wires, from the crystal')
rst=N_('9,11271'); rs=N_('5,5524,FF'); assert {d[2] for d in D[:5]}=={rst} and D[5][2]==D[6][2]==N_('11,5336') and set(cell('11,5336,AND')[1:])=={rst,HQ[0]}
assert {f[2] for f in F}=={N_('10,5513')} and set(cell('10,5513,AND')[1:])=={rs,HQ[0]} and HQ[2]==rs; print('clear: reset for the divider and h0; reset or end of line for h1 to h6')
assert all(f[3]==f[0] for f in F) and all(F[i][4]==F[i-1][0] for i in (1,2,3)) and F[0][4]==N_('11,3175') and cell('11,3175,BUF')[1]==N_('11,3105') ==D[6][0]; print('h3 to h6: each turns itself over when the bit below falls')
given={N_('13,4534'):"1'b1"}
for i,d in enumerate(D): given[d[1]]=f'v[{i}]'; given[d[0]]=f'~v[{i}]'
for i,f in enumerate(F): given[f[1]]=f'h[{i+3}]'; given[f[0]]=f'~h[{i+3}]'
inp='input [6:0] v, input [6:3] h, input x5, rst_n, pic, idle, sy, sy_o, on, off, shut, win, ps3'
S_=[(cell('8,3596,FF'),cell('8,4749,FF')),(cell('7,3876,FF'),cell('8,3596,FF'))]                                         # the start of the picture goes through three flip-flops
sb=N_('9,12543'); assert all(a[3]==b[1] for a,b in S_) and cell('8,4749,FF')[4]==cell('8,3596,FF')[4]==HQ[4]==N_('10,5128') and cell('10,5128,INV')[1]==sb==cell('7,3876,FF')[4]; print('one strobe for the end of the line, the picture start and the latches')
E=cell('7,6324,DFF'); hs=cell('10,5063,DFF'),cell('10,6042,DFF'); hb=cell('7,4541,DFF'),cell('7,4015,DFF')
assert E[2]==N_('7,5758') and hs[0][2]==N_('8,5418') and hs[1][2]==hs[0][1] and hb[0][2]==N_('8,4397') and hb[1][2]==hb[0][1] and {hs[0][3],hs[1][3],hb[0][3],hb[1][3]}=={N_('11,4820')}; print('sync and border: two flip-flops each on the dot clock; the visible part: one, on crystal / 16')
given.update({N_('35,15031'):'x5',rs:'rst_n',N_('8,4260'):'pic',N_('8,4397'):'idle',N_('8,5418'):'sy',N_('9,5765'):'sy_o',N_('7,5758'):'on',N_('8,6738'):'off',N_('8,7017'):'shut',N_('8,7192'):'win',cell('7,3876,FF')[0]:'~ps3'})
body="""  wire [6:0] p={h,v[6:4]}; wire sb_n=~(v[3] & ~v[2]); wire eol_n,eight_n,bo,bc,st,a1,a2,b1,b2,c1,c2,d1,d2;
  assign eol_n=~&{p[6],p[5],p[4],p[0]}, eight_n=~&{~p[6],~p[5],~p[4],p[3]};
  wire p_end=x5 ? &{p[6],p[5],~p[4],~p[3],p[2],~p[1],p[0]} : &{p[6],~p[5],p[4],p[3],p[2],~p[1],p[0]};
  gime87_xstart xs(.h(p),.wide(x5),.idle(idle),.start(st)); gime87_burst_gates bg(.h(p),.b_idle(off),.open_n(bo),.close_n(bc));
  gime_hsync m1(.ck_n(sb_n),.eol_n(eol_n),.eight_n(eight_n),.reset_n(rst_n),.sync_in(sy),.other_in(sy_o),.sync(a1),.other(a2));
  gime_hlatch m2(.ck(sb_n),.start_dly(ps3),.stop(p_end),.clear_n(rst_n),.q_in(pic),.qn_in(idle),.q(b1),.qn(b2));
  gime87_hblank m3(.h(p),.sb_n(sb_n),.reset_n(rst_n),.on_in(on),.off_in(off),.on(c1),.off(c2));
  gime_burst m4(.ck_n(sb_n),.open_n(bo),.close_n(bc),.reset_n(rst_n),.shut_in(shut),.win_in(win),.shut(d1),.win(d2));"""
goals={sb:'sb_n',HQ[3]:'~eol_n','8,5238':'st',E[3]:'~v[3]'}
for i in range(1,7): goals[D[i][4]]='&v[%d:0]'%(i-1)
ok=run('hcount87',inp,body,goals,given,['gime_hcount.v','gime_hline.v','gime87_xcount.v','gime87_blank.v','gime87_burst.v','gime87_timer.v'],mut=16,
 lat={'8,5418':'a1','9,5765':'a2','8,4260':'b1','8,4397':'b2','7,5758':'c1','8,6738':'c2','8,7017':'d1','8,7192':'d2'})
sys.exit(not ok)
