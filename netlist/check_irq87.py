# Interrupts of the 1987: input pins, events and enables to the twelve flags, the flags to the pins IRQ and FIRQ, the read selects, the clear after a read, and the blink divider.
# Script-made netlist against the hand-read ../verilog/gime_irq.v (event gates and sums, both chips) and gime87_irqclr.v (its flip-flop taken out, so that its gates can be proved).
import sys
from blk87 import *
FL=[('22,17854','21,18248','21,18528'),('22,19009','20,18350','20,18070'),('22,20310','20,18804','20,18524'),('19,17373','19,17864','19,17584'),('18,17088','15,18177','15,18457'),('17,18074','17,17377','17,17097'),   # FF92 (IRQ), D0 to D5: clock of the flag, enable latch Q, enable latch D
    ('17,19353','17,20062','17,20342'),('16,19333','15,20416','15,20136'),('14,18873','14,20239','14,19959'),('19,19282','19,18353','19,18633'),('18,19881','18,18145','18,18425'),('18,19576','17,20900','17,20620')]   # FF93 (FIRQ)
TR=['22,18486','22,19641','22,19683','19,16750','18,17717','17,17454','17,19989','16,18712','14,19499','19,19915','18,20509','18,18950']                               # bus pin of the read gate of each flag
FF=[CL[pinof(c+',FF')[0]] for c,_,_ in FL]; TG=[CL[pinof(b+',TRI')[0]] for b in TR]; S2,S3=[CL[pinof(p)[0]] for p in('16,20203,FF','14,20342,FF')]
given={'16,18353':'il[0]','15,19820':'il[1]','15,20625':'il[2]','24,16918':'vb','7,4051':'hb','17,18664,FF':'tim','21,18040,LAT':'ien','20,17235,LAT':'fen','14,13603':'rn','24,17780':'~e',
 '24,17579':'n2','25,17161':'n3','24,17614':'s1','24,17894':'s2',S2['net'][0]:'~sd2',S3['net'][0]:'~sd3'}
for i,(_,q,_) in enumerate(FL): given[q+',LAT']=f'en[{i}]'
for i,f in enumerate(FF): given[f['net'][1]]=f'f[{i}]'
goals={f'{c},FF':f'c{2+i//6}[{i%6}]' for i,(c,_,_) in enumerate(FL)}
goals.update({'16,16810':'~q2','14,15107':'~q3','24,17928':'r2','24,18730':'r3','16,19742':'~(~(r2 | ~sd2) | ~rn)','15,19156':'~(~(r3 | ~sd3) | ~rn)'})
body="""  wire [5:0] c2,c3; wire q2,q3; gime_irq_gates g(.ev({tim,hb,vb,~il}),.en_irq(en[5:0]),.en_firq(en[11:6]),.ien(ien),.fen(fen),.irq_f(f[5:0]),.firq_f(f[11:6]),.clk_irq(c2),.clk_firq(c3),.irq_n(q2),.firq_n(q3));
  wire r2,r3,x2,x3; gime87_irqclr a(.ck(1'b0),.rst_n(rn),.e(e),.num_n(n2),.s1_n(s1),.s2_n(s2),.sel(r2),.clr_n(x2)); gime87_irqclr b(.ck(1'b0),.rst_n(rn),.e(e),.num_n(n3),.s1_n(s1),.s2_n(s2),.sel(r3),.clr_n(x3));"""
if __name__=='__main__':
    assert len({f['net'][1] for f in FF})==12
    assert all(f['net'][2]==N_('16,19742' if i<6 else '15,19156') for i,f in enumerate(FF)); print('one clear for the six flags of FF92, one for the six of FF93')
    T=[N_(p) for p in('18,17123','19,17338','22,17889','14,18908')]; assert all(f['net'][3] in T for f in FF) and not any(t in DRV for t in T); print('data pins of the flags: four wires to supply taps')      # level 1 by use, and by the timer's first carry on the last of them
    assert all(t['net'][2]==N_('24,17928' if i<6 else '24,18730') for i,t in enumerate(TG)); assert all(t['net'][0]==N_(FL[i][2]+',LAT') for i,t in enumerate(TG)),[(i,t['net'][0],N_(FL[i][2]+',LAT')) for i,t in enumerate(TG)]
    print('each flag is read on the data wire that writes its enable')
    assert S2['net'][4]==S3['net'][4]==N_('10,9816') and S2['net'][2]==S3['net'][2]==N_('14,13603') and S2['net'][3]==N_('24,17928') and S3['net'][3]==N_('24,18730'); print('clear circuits: read select into a flip-flop on crystal / 8, cleared by the chip reset')
    B0,B1=[CL[pinof(p)[0]]['net'] for p in('19,14083,TFF','18,13461,TFF')]; assert B0[3]==N_('17,18664,FF') and B1[3]==B0[0] and B0[2]==B1[2]==N_('14,13603'); print('blink: timer event, two toggles in a row, chip reset')     # gime_blink.v; the toggles' own feedback is a strip inside the cell
    ok=run('irq87','input [2:0] il, input vb, hb, tim, ien, fen, rn, e, n2, n3, s1, s2, sd2, sd3, input [11:0] en, f',body,goals,given,['gime_irq.v','gime87_irqclr.v'],mut=60)
    sys.exit(not ok)
