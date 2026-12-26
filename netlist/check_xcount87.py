# FF9F counter of the 1987, from the script-made netlist, against verilog/gime87_xcount.v
import sys; from blk87 import *
CNT=[(24,20961),(25,20857),(25,19705),(23,19215),(23,19327),(23,20930),(24,19565)]; LAT=[(21,21010),(25,17897),(25,18596),(21,19685),(24,19714),(21,20468),(23,18384)]   # bit 0 to 6
q={f'{c},{r},N87_CNT':f'q[{i}]' for i,(c,r) in enumerate(CNT)}; nets=[CL[pinof(c)[0]]['net'] for c in q]; K=CL[pinof('25,18663,CKB')[0]]['net']
assert len({n[2] for n in nets})==1 and all(n[7:9]==K[:2] for n in nets); print('one clear line, one clock driver')
given={**q,**{f'{c},{r},LAT':f'n[{i}]' for i,(c,r) in enumerate(LAT)},'24,20302':"1'b1",nets[0][5]:'load'}
ok=run('xcount87','input [6:0] n, q, input load',"  wire [6:0] qn; gime87_xcount_next m(load, n, q, qn);",{},given,['gime87_xcount.v','gime87_timer.v'],cnt={c:f'qn[{i}]' for i,c in enumerate(q)})
sys.exit(not ok)
