# Row length selects of the 1987 (16, 32, 64 or 128 bytes), from the script-made netlist against verilog/gime87_vsel.v.
# Starts at the sources of the mode wires, so the long wires from columns 22-36 up to columns 11-13 and back down are part of the check:
# FF99 D4 = latch 36 13554; HRES1 = output of NAND3 27 13546; graphics = buffer 22 13650; attributes on = buffer 24 14242.
import sys; from blk87 import *
given={'36,13561':'hres[2]','27,13554':'hres[1]','22,13676':'gfx','24,14338':'attr'}
assert N_('13,8544')==N_('11,8483')==N_('11,7121'); t=DRV[N_('13,8544')]; assert CL[t[0]]['kind']=='INV' and CL[t[0]]['net'][1]==N_('22,13676')   # text = NOT graphics on this chip
ok=run('vsel87','input [2:1] hres, input attr, gfx','  wire a,b,c,d; gime87_vsel v(.hres(hres),.attr(attr),.gfx(gfx),.txt(~gfx),.m16(a),.m32(b),.m64(c),.m128(d));',
 {'37,17577':'a','37,17716':'b','36,16353':'c','36,16563':'d'},given,['gime87_vsel.v'],mut=12)
sys.exit(not ok)
