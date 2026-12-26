# Register addresses of the 1987: write gates of FF90-FF9F, FF22, FF23, read gates of FF92, FF93, and the twelve set/clear pairs of the SAM register FFC0-FFDF.
# Script-made netlist against verilog/gime87_regsel.v and gime87_sam.v. Each pair is started from its bit (`was`): the clear half is compared as a gate, the set half with the new bit.
import sys
from blk87 import *
given={f'28,{y}':f'a[{b}]' for y,b in ((16384,15),(16420,13),(16454,14),(16490,12),(16524,11),(16559,10),(16594,9),(16630,8))}      # page gate: all eight ones, so which wire is which bit is not tested here
given.update({'16,19917':'a[0]','27,15101':'a[1]','15,19400':'a[2]','20,19110':'a[3]','36,20678':'a[4]','37,20506':'a[5]','32,18477':'a[6]','36,20959':'a[6]','32,19493':'a[7]',
 '28,16707':'rw','25,16809':'rw','9,11666':'e','14,13603':'rn'})
WR={0:'30,15101',1:'30,15553',2:'20,19575',3:'19,18873',4:'18,18664',5:'18,18726',8:'36,14297',9:'36,14081',10:'33,14710',12:'33,14817',13:'35,14331',14:'28,14290',15:'31,15169'}
goals={p:f'wr[{n}]' for n,p in WR.items()}; goals.update({'26,16912':'w22','25,16600':'w23','24,17928':'r92','24,18730':'r93'})
#       clear half (even number, reset)  set half (odd number)
PAIR=[('28,13844','28,13983',0),('27,15689','27,15553',2),('19,20061','19,20229',4),('18,20830','18,20648',6),('35,14574','35,14428',8),('33,15383','33,15585',10),('33,15173','33,14993',12),('31,14254','31,14399',14),
      ('30,14785','30,14926',16),('27,16080','27,15932',18),('36,14576','36,14395',24),('26,17336','26,17155',30)]
lat={}
for i,(c,s,n) in enumerate(PAIR): given[s]=f'was[{i}]'; goals[c]=f'~((num[{n%16}] | pg[{n//16}]) & was[{i}] & rn)'; lat[s]=f'now[{i}]'
body="""  wire [15:0] wr; wire w22,w23,r92,r93; gime87_regsel g(.a(a),.e(e),.rw(rw),.wr9x(wr),.wr22(w22),.wr23(w23),.rd92(r92),.rd93(r93));
  wire [11:0] now,nown; gime87_sam s(.a(a),.e(e),.rw(rw),.reset_n(rn),.was(was),.now(now),.now_n(nown));
  wire [15:0] num=~(16'd1<<a[3:0]); wire sel=(a[15:5]==11'b11111111110) & e & ~rw; wire [1:0] pg={~(sel & a[4]),~(sel & ~a[4])};"""
ok=run('regsel87','input [15:0] a, input e, rw, rn, input [11:0] was',body,goals,given,['gime87_regsel.v','gime87_sam.v','gime_regsel.v'],mut=30,lat=lat)
sys.exit(not ok)
