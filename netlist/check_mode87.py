# The 1987's mode wires (graphics, attributes or four colours, widths), the lines per row in every mode, the end of a text row and how the row counter restarts.
# Script-made netlist from the register latches on, against the hand-read modules in ../verilog.
import sys
from blk87 import *
def latch(c,r): return CL[next(i for i,d in enumerate(CL) if d['kind']=='LAT' and d['col']==c and abs(d['rows'][0]-r)<5)]['net']
given={}
for (c,r),n in {(27,13704):'coco',(21,14125):'bp',(21,13499):'lpr[0]',(19,15069):'lpr[1]',(25,13773):'lpr[2]',(20,13846):'c0',(37,15833):'c1',(36,15001):'h0',(29,13808):'h1',(36,13564):'h2',
 (27,14122):'ag',(26,13356):'gm[2]',(26,14159):'gm[1]',(25,13356):'gm[0]'}.items():
    n_=latch(c,r); given[n_[0]]=n; given[n_[1]]='~'+n
for i,p in enumerate((('33,14573','33,14643'),('32,13907','32,13977'),('28,14958','28,15028'),('26,15101','26,15171'))): given[p[0]+',SFF']=f'row[{i}]'; given[p[1]+',SFF']=f'~row[{i}]'
SA=[CL[pinof(p)[0]]['net'][1] for p in ('21,15347','21,15167','21,15277')]                 # SAM V0, V1, V2: the wires on their inverters; which pair of addresses sets them is proved in check_regsel87.py
given.update({SA[i]:f'v[{i}]' for i in range(3)}); given['28,13844']='~v[0]'                                                                    # the other half of the V0 pair
S=CL[pinof('34,16111,N87_RSS')[0]]['net']                                                    # row step: a switch and a flip-flop in one cell. Outputs, clear, clock, select, data 0, data 1
B=CL[pinof('36,16107,N87_RSF')[0]]['net']                                                    # border, one count later: outputs, clear, clock, data
given[S[0]]='step'; given[B[1]]='vb'
for i,p in enumerate(('34,13637','34,14050','30,13603','29,14682')):
    c,r=map(int,p.split(',')); n_=latch(c,r); given[n_[0]]=f's9c[{i}]'; given[n_[1]]=f'~s9c[{i}]'
given['14,13603']='rst_n'
inp='input coco, bp, ag, step, vb, input [2:0] gm, lpr, v, input c0, c1, h0, h1, h2, input [3:0] row, s9c, input rst_n'
body="""  wire coco3,text,attr,gfx,cres1,x5,re,ld,clr; wire [2:1] hr; wire [2:0] code;
  gime_mode m(.coco(coco),.bp(bp),.ff99({h2,h1,h0,c1,c0}),.ag(ag),.gm(gm),.v0(v[0]),.coco3(coco3),.text(text),.attr_en(attr),.graphics(gfx),.hres(hr),.cres1(cres1),.x5(x5));
  gime87_lines l(.coco(coco),.ag(ag),.v(v),.gm(gm),.lpr(lpr),.code(code),.old1_n(),.old2_n()); gime_rowdecode d(.lpr(code),.row(row),.row_end(re),.count11_n(),.underline());
  gime_rowload r(.coco(coco),.step(step),.vborder(vb),.reset_n(rst_n),.load(ld),.clear(clr)); wire [3:0] set_n=~({4{ld}} & s9c), clr_n=~(({4{ld}} & ~s9c) | {4{clr}});"""
goals={'22,13676':'gfx','24,14338':'attr','37,15091':'cres1','6,8068':'cres1','27,13554':'hr[1]','35,15031':'x5','35,19880':'x5','20,15380':'code[0]','22,14443':'code[1]','23,15727':'code[2]',S[5]:'re'}
Q=[CL[pinof(q+',SFF')[0]]['net'] for q in ('33,14573','32,13907','28,14958','26,15101')]     # row counter: inverse, Q, set, clear, clock
for i,q in enumerate(Q): goals[q[2]]=f'set_n[{i}]'; goals[q[3]]=f'clr_n[{i}]'
if __name__=='__main__':
    ok=run('mode87',inp,body,goals,given,['gime_mode.v','gime87_lines.v','gime_rowdecode.v','gime_rowcount.v'],mut=60)
    # the three latches down the frame, with their cross-coupled gates, and the row step's switch and clear
    kind=lambda n:(lambda i,j:(CL[i]['col'],CL[i]['kind'],j))(*DRV[n])
    assert all(Q[i][4]==Q[i-1][0] for i in (1,2,3)); print('row counter: each stage clocked by the inverse of the one before')
    F=[(16,16570),(18,16116),(18,15489),(18,14860),(19,16115),(22,15239),(23,14751),(25,15798),(21,16324)]; g3={}
    for i,(c,r) in enumerate(F): d=CL[pinof(f'{c},{r},FF')[0]]['net']; g3[d[0]]=f'~line[{i}]'; g3[d[1]]=f'line[{i}]'
    vis='7,6288'; test=N_('34,17436'); assert test==N_('35,13944')==N_('34,17227') and S[4]==B[1] and S[3]==N_('34,17261')
    g3.update({'20,16744':'h50','20,15732':'lpf[0]','20,16221':'lpf[1]',vis:'vis',test:"1'b1",'14,13603':'rst_n','25,15940':'bq','24,16918':'border','21,17267':'vq','22,17541':'vs','21,17058':'wq','21,16736':'vblank','35,13909':'hs','34,17296':"1'b0",'35,13804':"1'b0"})
    b3="""  wire f,e,sa,sb,b1,v1,w1,w2; wire rst=~rst_n; wire [8:0] n; wire [7:0] s; gime87_vcount c(.line(line),.h50(h50),.lpf(lpf),.first(f),.end_(e),.sel_n(s));
  gime87_vstep t(.line(line),.end_q(1'b0),.h50(h50),.line_next(n),.end_next(),.sync_start(sa),.sync_stop(sb)); gime87_vblank w(.line(line),.fifty(h50),.g(vis),.rst(rst),.q_in(wq),.vb_in(vblank),.q(w1),.vb(w2));"""
    ok&=run('vlatch87','input [8:0] line, input h50, input [1:0] lpf, input vis, rst_n, bq, border, vq, vs, wq, vblank, hs',b3,{S[3]:'vis',S[2]:'~(hs | rst)',S[6]:'vs',B[4]:'border'},g3,['gime87_vcount.v','gime87_vstep.v','gime87_blank.v'],mut=24,
     lat={'25,15940':'~(rst | border | (vis & e))','24,16918':'~(bq | (vis & f))','21,17267':'~(rst | vs | (vis & sa))','22,17541':'~(vq | (vis & sb))','21,17058':'w1','21,16736':'w2'})
    sys.exit(not ok)
