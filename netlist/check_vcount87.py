# First and last line of the picture and the end of the frame of the 1987, from the nine line counter flip-flops and the three setting latches,
# script-made netlist against verilog/gime87_vcount.v and gime87_vstep.v. The lines-per-field decoder is one cell here (see blk87.py).
import sys; from blk87 import *
F=[(16,16570),(18,16116),(18,15489),(18,14860),(19,16115),(22,15239),(23,14751),(25,15798),(21,16324)]                 # b0-b3, a0-a4: inverse output; the true one is the next pin
given={}
for i,(c,r) in enumerate(F): d=CL[pinof(f'{c},{r},FF')[0]]['net']; given[d[0]]=f'~line[{i}]'; given[d[1]]=f'line[{i}]'; assert d[3]==d[0]
clk=[CL[pinof(f'{c},{r},FF')[0]]['net'][4] for c,r in F]; assert all(clk[i]==CL[pinof('%d,%d,FF'%F[i-1])[0]]['net'][0] for i in range(1,9)); print('nine stages, each clocked by the inverse of the one before')
given.update({'20,16744':'h50','20,15732':'lpf[0]','20,16221':'lpf[1]'})
ok=run('vcount87','input [8:0] line, input h50, input [1:0] lpf',"  wire f,e; wire [7:0] s; gime87_vcount m(.line(line),.h50(h50),.lpf(lpf),.first(f),.end_(e),.sel_n(s));",
 {'22,17053':'f','25,16046':'e'},given,['gime87_vcount.v'],mut=16)
# the end of the frame: D of 17 15918 (also the start of field sync), the stop of field sync, and the clear of the counter
E=CL[pinof('17,16503,FF')[0]]['net']; clr={CL[pinof(f'{c},{r},FF')[0]]['net'][2] for c,r in F}; g=CL[pinof('16,15131,AND')[0]]['net']
assert clr=={g[0]} and g[1]==E[0] and g[2]==E[2]; print('one clear for all nine stages = AND(not end of frame, reset); the end-of-frame flip-flop has the reset alone')
strobe=N_('16,14544'); assert N_('17,15837')==strobe and N_('16,14580')==clk[0] and N_('17,15872')==E[4]; print('counter and end-of-frame flip-flop: one strobe, an inverter each')
ok&=run('vstep87','input [8:0] line, input h50',"  wire [8:0] n; wire d,a,b; gime87_vstep m(.line(line),.end_q(1'b0),.h50(h50),.line_next(n),.end_next(d),.sync_start(a),.sync_stop(b));",
 {'17,16014,FF':'d','21,17234':'a','21,16954':'b'},{k:v for k,v in given.items() if k in('20,16744',) or 'line' in v},['gime87_vstep.v'],mut=6)
sys.exit(not ok)
