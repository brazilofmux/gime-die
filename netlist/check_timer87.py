# Timer of the 1987, from the script-made netlist, against verilog/gime87_timer.v
import sys; from blk87 import *
CNT=[(14,14198),(15,13395),(15,15874),(15,16746),(14,17132),(14,18004),(14,16188),(17,15733),(17,14130),(15,15001),(14,15318),(15,17620)]   # bit 0 to 11, pin Q
LAT=[(16,13848),(17,13430),(14,14023),(16,14442),(15,17792),(15,18946),(16,18206),(18,14301),(18,14475),(16,15246),(16,15664),(16,14931)]   # FF94/FF95, inverse outputs
q={f'{c},{r},N87_CNT':f'q[{i}]' for i,(c,r) in enumerate(CNT)}; nets=[CL[pinof(c)[0]]['net'] for c in q]; K=CL[pinof('16,17445,N87_CLK')[0]]['net']
assert len({n[2] for n in nets})==1 and all(n[7:9]==K[:2] for n in nets) and N_('17,18210,FF')==K[2]; print('one clear line, one clock driver, event flip-flop on the same clock')
given={**q,**{f'{c},{r},LAT':f'~n[{i}]' for i,(c,r) in enumerate(LAT)},'14,14862':"1'b1",'16,17794':'wr94','25,18103':'clk8','25,17997':'hsync','22,18906':'tins'}
ok=run('timer87','input [11:0] n, q, input wr94, tins, hsync, clk8',"  wire [11:0] qn; wire ev, tck; gime87_timer_next m(wr94, n, q, qn, ev); gime87_timer_clk c(clk8, hsync, tins, wr94, tck);",
 {'17,18247':'ev','16,17445':'tck'},given,['gime87_timer.v'],cnt={c:f'qn[{i}]' for i,c in enumerate(q)})
sys.exit(not ok)
