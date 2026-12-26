# The picture address of the 1987, from the sixteen start address stages, the FF9F counter and the line counter to the nine RAM pins' selectors.
# Script-made netlist against verilog/gime_vsum.v, gime_refresh.v (gime_vlow) and gime_zmux.v. The full adder cells are taken as read in gime87_adder.v.
import sys; from blk87 import *
A=[(33,18479),(35,16769),(35,16915),(37,18690),(33,19356),(34,18550),(31,17117),(32,16420),(35,15897),(32,14857),(30,17260),(30,16421),(29,15931),(28,15864),(26,16845),(26,15277)]   # A3 to A18, pin Q
X=[(24,20961),(25,20857),(25,19705),(23,19215),(23,19327),(23,20930),(24,19565)]                                                    # FF9F counter, A1 to A7
Z=[(26,20372),(26,20577),(30,19466),(30,19008),(27,20647),(27,20484),(31,19672),(31,19217),(26,19745)]                              # the selectors of Z0 to Z8
given={f'{c},{r},N87_CNT':f'a[{i+3}]' for i,(c,r) in enumerate(A)}; given.update({f'{c},{r},N87_CNT':f'x[{i+1}]' for i,(c,r) in enumerate(X)})
given.update({'16,16501,FF':'line[0]','18,16185,FF':'line[1]','18,15558,FF':'line[2]','18,14929,FF':'line[3]','7,6288,DFF':'vis','29,19952,N87_ADD2':"1'b0"})   # carry into A3: the tie to ground
S=[CL[pinof(f'{c},{r},MUX4')[0]]['net'] for c,r in Z]
assert len({s[1] for s in S})==1==len({s[2] for s in S}); print('one pair of select wires for all nine')
given[S[0][1]]='s1'; given[S[0][2]]='s2'
cpu=[n for s in S for n in s[3:5]]; assert len(set(cpu))==18                                    # the processor's two bits of each selector: only named here, each by its place
for i,s in enumerate(S): given[s[3]]=f'cpu[{18 if i==8 else i+9}]'; given[s[4]]=f'cpu[{17 if i==8 else i+1}]'
ok=run('vadd87','input [18:3] a, input [7:1] x, input [3:0] line, input vis, s1, s2, input [18:1] cpu',
 """  wire [18:1] sum, vid; wire [8:1] low; wire [8:0] z;
  gime_vsum add({a[18:5], a[4] & vis, a[3] & vis}, x, sum); gime_vlow v(.vis(vis),.line(line),.start(a),.x(x),.a(low)); assign vid={sum[18:9],low};
  gime_zmux m(.s1(s1),.s2(s2),.cpu(cpu),.vid(vid),.z(z));""",{f'{c},{r},MUX4':f'z[{i}]' for i,(c,r) in enumerate(Z)},given,['gime_vsum.v','gime_refresh.v','gime_zmux.v'],mut=12)
sys.exit(not ok)
