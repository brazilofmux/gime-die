# The 1987's picture bits: screen byte to the graphics shift register, its colour terms, the font's two changed address bits, inverse letters, attributes, underline, blink,
# semigraphics, lower half of a block, and the four colour bits in every mode. Script-made netlist against the hand-read modules in ../verilog.
import sys
from blk87 import *
given={'22,13676':'gfx','24,14338':'attr_en','37,15091':'cres1','36,13564,LAT':'hres2','27,13775,LAT':'coco3','27,14193,LAT':'~ag','25,13426,LAT':'~gm[0]','26,14089,LAT':'~gm[1]','29,13458,LAT':'~css',
 '3,8266':'shift','6,9602,FF':'z','3,10612':'pixel','3,8732,LAT':'at[6]','3,9150,LAT':'at[7]','18,13392,TFF':'blink','21,17406':'lower','6,3452':"1'b0",'5,3459':"1'b0"}      # the last two: ties to ground
for i,p in enumerate(('2,8347','1,8001','2,7930','1,7336','0,3949','2,5798','2,6217','3,6008')): given[p+',LAT']=f'r[{i}]'          # screen byte, second register
for i,p in enumerate(('1,4638','3,7861','3,7441','0,4371','0,3535','1,3499')): given[p+',LAT']=f'at[{i}]'                             # attribute byte: paper, ink
for i,(p,n) in enumerate((('33,14573','33,14643'),('32,13907','32,13977'),('28,14958','28,15028'),('26,15101','26,15171'))): given[p+',SFF']=f'row[{i}]'; given[n+',SFF']=f'~row[{i}]'
given.update({'20,15380':'lpr[0]','22,14443':'lpr[1]','23,15727':'lpr[2]'})
Q=['3,4225','3,5179','4,4780','4,5337','6,5341','5,4399','5,6181','6,6631']                                                          # pixel register
for i,p in enumerate(Q): given[p]=f'q[{i}]'
given['6,6701,RFF']='~q[7]'
D=['3,5065','3,7122','5,7399','3,6283','2,4118','3,3282','3,4678','4,5619']                                                          # screen or attribute byte, eight switches
M=[CL[pinof(p+',MUX')[0]]['net'] for p in D]; assert len({m[1] for m in M})==1; given[M[0][1]]='sel'
for i,m in enumerate(M): given.setdefault(m[2],f'bw[{i}]'); given.setdefault(m[3],f'bx[{i}]')
N=['3,3633','4,4266','4,3593','4,3426','6,6113','5,3630','5,4884','6,4714']                                                          # next pixel register
inp='input gfx, attr_en, cres1, hres2, coco3, ag, css, shift, z, pixel, blink, lower, sel, input [1:0] gm, input [7:0] r, at, q, bw, bx, input [3:0] row, input [2:0] lpr'
body="""  wire [7:0] d=sel ? bx : bw, qn; gime87_gfxnext gn(.q(q),.d(d),.cres1(cres1),.cres0(attr_en),.shift(shift),.next(qn));
  wire g0,g1,g2,g3; gime87_gfxcolor gc(.q(q[3:0]),.graphics(gfx),.coco3(coco3),.cres1(cres1),.cres0(attr_en),.gfx0_n(g0),.gfx1_n(g1),.gfx2_n(g2),.gfx3_n(g3));
  wire f6,f5,inv; gime87_oldfont of(.coco3(coco3),.ag(ag),.gm(gm),.s(bw[6:5]),.r(r[6:5]),.font6(f6),.font5(f5),.invert(inv));
  wire ul,fg; gime87_underline un(.lpr(lpr),.row(row),.underline(ul)); gime87_textdot td(.pixel(pixel),.attr6(at[6]),.attr7(at[7]),.attr_en(attr_en),.underline(ul),.blink_on(blink),.fg(fg));
  wire half; gime_semihalf sh(.lpr(lpr),.row(row),.d_was(lower),.d(half));
  wire [3:0] c; gime87_color co(.pix(fg^inv),.coco3(coco3),.text(~gfx),.graphics(gfx),.attr_en(attr_en),.ag(ag),.gm0(gm[0]),.css(css),.hres2(hres2),.z(z),.lower(lower),.attr(at[5:0]),.r(r),.q1(q[1]),
    .gfx0_n(g0),.gfx1_n(g1),.gfx2_n(g2),.gfx3_n(g3),.color_d(c));"""
goals={p:f'qn[{i}]' for i,p in enumerate(N)}; goals.update({p+',MUX':f'd[{i}]' for i,p in enumerate(D)})
goals.update({'0,5314':'f6','0,5895':'f5','24,18236':'ul','3,10089':'fg','3,6322':'fg^inv','5,5313,FF':'c[0]','0,8031,FF':'c[1]','0,8660,FF':'c[2]','2,6809,FF':'c[3]'})
for (c,r),n in {(3,4643):0,(3,5599):1,(6,5759):4}.items(): assert N_(f'{c},{r}')==N_(N[n]),(c,r)                                   # each next bit at its own flip-flop
for k,v in list(given.items()):                                                                                                      # the second registers take their bits from the switch inputs, bit for bit
    if v[:2]=='r[' or v[:3]=='at[':
        i=int(v[-2]); assert CL[pinof(k)[0]]['net'][5]==M[i][2 if v[0]=='r' else 3],(k,v)
if __name__=='__main__':
    ok=run('colour87',inp,body,goals,given,['gime87_gfx.v','gime87_oldfont.v','gime87_textdot.v','gime87_color.v','gime_semihalf.v'],mut=40,lat={'21,17406':'half'})
    sys.exit(not ok)
