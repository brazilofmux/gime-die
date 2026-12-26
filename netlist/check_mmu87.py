# The 1987's processor side: mapper (register number, mapped address, on / off), strobes of the mapper and the palette, the palette's address, when the chip answers a read,
# internal or external ROM, device select pins. Script-made netlist against verilog/gime87_mmu.v, gime87_palctl.v, gime87_paladr.v, gime87_cpurd.v, gime87_romsel.v, gime87_devsel.v.
import sys
from blk87 import *
A={'16,19917':0,'27,15101':1,'15,19400':2,'20,19110':3,'36,20678':4,'37,20506':5,'32,18477':6,'34,19984':6,'32,19493':7,'28,16630':8,'28,16594':9,'28,16559':10,'28,16524':11,'28,16490':14,'28,16420':13,'28,16454':12,'28,16384':15}      # A12, A14: which is which is read from their pads (37 17333, 37 13527); the page gate has all of A8-A15 and cannot tell
given={p:f'a[{b}]' for p,b in A.items()}
given.update({'28,16707':'rw','25,16809':'rw','9,11666':'e','8,10860':'q'})
OUT=['24,13774','23,13389','23,13947','22,13386','24,13384','22,13913']      # memory rows D0-D5 at the six off switches, in the order A13-A18
given.update({p:f'd[{i}]' for i,p in enumerate(OUT)})
given.update({'23,13599':'a[14]','22,13491':"1'b1",'24,13489':"1'b1",'22,14018':"1'b1",'37,20194':'a[7]'})      # A14 at its switch; three tie cells (strips with one contact on the supply side)
given.update({'9,11524':'e','8,9739':'q'})                                    # the flip-flops E and Q come from
for p,n in {'25,14298':'mmuen','31,17578,LAT':'mc3','31,17753,LAT':'mc1','31,18208,LAT':'mc0','32,18132,LAT':'d2','23,16850,LAT':'tr','37,16844,LAT':'x2','37,16043,LAT':'x1'}.items():
    n_=CL[pinof(p)[0]]['net']; given[n_[0]]=n; given[n_[1]]='~'+n
given['26,17336']='~ty'; given['26,17155']='ty'                               # the all-RAM pair, check_regsel87.py
inp='input [15:0] a, input [5:0] d, input rw, e, q, mmuen, mc3, mc1, mc0, d2, tr, x1, x2, ty, input [3:0] c'
for i,p in enumerate(('4,9217','0,9460','0,9670','0,9252')): given[p]=f'c[{i}]'
body="""  wire pal,map; gime87_arraysel s(.a(a),.pal(pal),.map(map)); wire [3:0] r; gime87_mmu_addr m0(.map(map),.tr(tr),.cpu(a[15:13]),.a(a[3:0]),.r(r));
  wire [18:13] m; gime87_mmu m1(.mmuen(mmuen),.mc3(mc3),.fexx(a[15:8]==8'hfe),.d(d),.cpu(a[15:13]),.a(m));
  wire ca,prd,pwr,mrd,mwr, e1=rw & x1, e2=rw & x2; gime87_palctl p(.e(e),.q(q),.rw(rw),.t(pal),.e2(e2),.cpu_addr(ca),.rd(prd),.wr(pwr)); gime87_mapctl mc(.e(e),.q(q),.rw(rw),.map(map),.rd(mrd),.wr(mwr));
  wire ram,drive; gime87_cpurd cr(.a(a),.m(m[18:15]),.rw(rw),.ty(ty),.mc3(mc3),.e1(e1),.e2(e2),.ram(ram),.drive(drive));
  wire ri,rx; gime87_romsel ro(.a(a),.m(m[18:14]),.rw(rw),.ty(ty),.mc3(mc3),.mc1(mc1),.mc0(mc0),.rom_int(ri),.rom_ext(rx));
  wire [2:0] s0; gime87_devsel ds(.a(a),.d2(d2),.rom_en(e),.rom_int(ri),.rom_ext(rx),.s(s0)); wire own=(a[15:7]==9'h1ff & (~a[6] | ~a[5])) | ram;"""
goals={'24,14542':'r[0]','23,13564':'r[1]','24,14047':'r[2]','23,16594':'r[3]','24,13809':'m[13]','23,13354':'m[14]','23,13912':'m[15]','22,13351':'m[16]','24,13349':'m[17]','22,13878':'m[18]',
 '36,20168':'pal','31,18766':'map','10,11066':'ca','19,13957,BUF':'pwr','19,13494':'prd','19,13364':'mwr','17,13774':'mrd','27,18382':'~ram','35,20508':'own','34,15727':'~(own | e1 | e2)','29,18623':'ri','29,17857':'rx',
 '33,20648':'~s0[0]','32,20054':'~s0[1]','33,19946':'~s0[2]'}
for i,p in enumerate(('4,9252','0,9425','0,9635','0,9217')): goals[p]=f'(ca ? a[{i}] : c[{i}])'
ok=run('mmu87',inp,body,goals,given,['gime87_mmu.v','gime87_palctl.v','gime87_cpurd.v','gime87_romsel.v','gime87_devsel.v'],mut=40)
sys.exit(not ok)
