# Start address A3-A18 of the 1987: sixteen counter cells with the row step logic in front of A3-A8, from the script-made
# netlist, against verilog/gime87_vrow.v. The carry chain, the two clocks, the load select and their drivers are compared as wires.
import sys; from blk87 import *
A=[(33,18479),(35,16769),(35,16915),(37,18690),(33,19356),(34,18550),(31,17117),(32,16420),(35,15897),(32,14857),(30,17260),(30,16421),(29,15931),(28,15864),(26,16845),(26,15277)]   # A3 to A18, pin Q
C=[CL[pinof(f'{c},{r},N87_CNT')[0]]['net'] for c,r in A]
for i in range(6,16): assert C[i][4]==C[i-1][3],('carry into A',i+3)
kind=lambda n:(lambda i,j:(CL[i]['col'],CL[i]['kind'],j))(*DRV[n])
assert len({n[5] for n in C})==1 and kind(C[0][5])==(36,'N87_RSF',1)                                    # load select = the border flip-flop
assert {n[8] for n in C[:6]}=={N_('34,18763,CKB')} and {n[8] for n in C[6:]}=={N_('31,15726,CKB')}       # two buffers for the clock
assert N_('34,18693,CKB')==N_('31,15552,CKB')==N_('34,16110,N87_RSS')                                   # both from the step flip-flop
assert len({n[7] for n in C[:6]})==1==len({n[7] for n in C[6:]}); print('carry chain A8 to A18, one load select, one step clock through two buffers; reset wires:',len({n[2] for n in C}))
given={n[1]:f'a[{i+3}]' for i,n in enumerate(C)}; given.update({n[0]:f'~a[{i+3}]' for i,n in enumerate(C)})
given.update({'36,16353':'m64','36,16563':'m128','37,17577':'m16','37,17716':'m32','35,19880':'x5','36,16250':'~hven'})
ok=run('start87','input [18:3] a, input m16,m32,m64,m128,x5,hven',"  wire [8:3] t,c; gime87_vrow v(.a(a[8:3]),.m16(m16),.m32(m32),.m64(m64),.m128(m128),.x5(x5),.hven(hven),.t(t)); gime87_vrow_hven h(.t(t),.hven(hven),.c(c));",
 {C[i][4]:f'c[{i+3}]' for i in range(6)},given,['gime87_vrow.v'],mut=12)
sys.exit(not ok)
