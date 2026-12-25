"""Makes a NitrOS-9 disk that draws a picture in OS-9 Level 2 graphics windows when it boots.
  os9pics.py tree   installer.dsk out.dsk
  os9pics.py die86  installer.dsk out.dsk metal.tif      (the photo is reduced to 16 of the GIME's 64 colours)
  os9pics.py die87  installer.dsk out.dsk metal.jpg
installer.dsk: your own NitrOS-9/6809 Level 2 V3.3.0 80-track double-sided floppy; it is only read. The new disk is a copy in which
three files get other contents: startup, DEFS/os9.d (codes for window 1) and DEFS/Defsfile (codes for window 2).
Then: DISKROM=disk11.rom DISK=out.dsk CHIP=87 python boot86.py coco3.rom out.png 28 'DOS\n'     (in verilog/, takes about 10 minutes)
All drawing is done by OS-9's own grfdrv, from its documented codes. The codes must not
start with 1b 24 (close window): on a window that is not open yet it ends in error 196 and OS-9 drops the whole startup file."""
import sys,random,math,numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
class Disk:
    def __init__(s,p):
        s.d=open(p,'rb').read() if isinstance(p,str) else p; d=s.d
        s.tot=int.from_bytes(d[0:3],'big'); s.root=int.from_bytes(d[8:11],'big'); s.boot=int.from_bytes(d[0x15:0x18],'big'); s.bsz=int.from_bytes(d[0x18:0x1a],'big'); s.name=''.join(chr(c&127) for c in d[0x1f:0x3f])
    def file(s,l):
        f=s.d[l*256:l*256+256]; n=int.from_bytes(f[9:13],'big'); o=b''
        for i in range(48):
            a=int.from_bytes(f[16+5*i:19+5*i],'big'); c=int.from_bytes(f[19+5*i:21+5*i],'big')
            if not c: break
            o+=s.d[a*256:(a+c)*256]
        return o[:n],f[0]
    def dir(s,l):
        d,_=s.file(l); r=[]
        for i in range(0,len(d),32):
            if d[i]:
                n='' 
                for c in d[i:i+29]:
                    n+=chr(c&127)
                    if c&128: break
                r.append((n,int.from_bytes(d[i+29:i+32],'big')))
        return r
    def walk(s,l=None,p=''):
        for n,f in s.dir(l or s.root):
            if n in('.','..'): continue
            b,a=s.file(f)
            if a&128: yield p+n+'/',f,0; yield from s.walk(f,p+n+'/')
            else: yield p+n,f,len(b)
E=b'\x1b'
w=lambda v:int(v).to_bytes(2,'big')
def dw(sty,x,y,sx,sy,f,b,bd=None): return E+bytes([0x20,sty,x,y,sx,sy,f,b])+(bytes([bd]) if bd is not None else b'')
pal=lambda p,c:E+bytes([0x31,p,c])
fg=lambda p:E+bytes([0x32,p]); bg=lambda p:E+bytes([0x33,p])
at=lambda x,y:E+b'\x40'+w(x)+w(y)
line=lambda x0,y0,x1,y1:at(x0,y0)+E+b'\x44'+w(x1)+w(y1)
bar=lambda x0,y0,x1,y1:at(x0,y0)+E+b'\x4a'+w(x1)+w(y1)
box=lambda x0,y0,x1,y1:at(x0,y0)+E+b'\x48'+w(x1)+w(y1)
pt=lambda x,y:E+b'\x42'+w(x)+w(y)
def disc(x,y,r): return b''.join(line(x-int((r*r-d*d)**.5+.3),y+d,x+int((r*r-d*d)**.5+.3),y+d) for d in range(-r,r+1))
circle=lambda x,y,r:at(x,y)+E+b'\x50'+w(r)
text=lambda c,r,s:bytes([2,c+32,r+32])+s.encode()
# palette, 6-bit RGB value RGBrgb
SKY,NAVY,WHITE,GREEN,DKGRN,RED,GOLD,BROWN,ICE,GREY,PINK,CYAN,BLACK,ORANGE,LTGRN,MOON=range(16)
P=[0b000001,0b000000,63,0b010000,0b000010,0b100100,0b110110,0b100010,0b011111,0b000111,0b101101,0b011011,0,0b110100,0b010110,0b110111]
P[NAVY]=0b001000|0b000001
def tree():
    r=random.Random(1987); o=dw(8,0,0,40,16,WHITE,SKY,SKY)+E+b'\x21'
    o+=b''.join(pal(i,c) for i,c in enumerate(P))+E+b'\x35\x00'+b'\x05\x20'+E+b'\x3a\xc8\x01'+bg(SKY)+b'\x0c'
    o+=fg(NAVY)+bar(0,70,319,127)
    for i in range(70): o+=fg(r.choice([WHITE,ICE,GREY,MOON]))+pt(r.randrange(320),r.randrange(92))
    o+=fg(MOON)+disc(300,16,13)+fg(SKY)+disc(294,12,11)
    # snow hills
    for x in range(0,320): 
        y=int(104+5*math.sin(x/38)+3*math.sin(x/15+1)); o+=fg(ICE)+line(x,y,x,y+2)+fg(WHITE)+line(x,y+3,x,127)
    # small far trees
    for x,y,h in((22,108,26),(45,112,34),(205,110,24),(300,108,30)):
        for d in range(h): 
            k=(d%(h//3+1))*0.35+d*0.22; o+=fg(DKGRN)+line(int(x-k),y-h+d,int(x+k),y-h+d)
    # the tree
    X=118; o+=fg(BROWN)+bar(X-5,104,X+5,117)
    top=14
    for a,b,k0,k1 in((14,44,1,22),(34,72,9,34),(58,104,17,48)):
        for y in range(a,b+1):
            k=k0+(k1-k0)*(y-a)/(b-a); o+=fg(GREEN)+line(int(X-k),y,int(X+k),y)
            o+=fg(DKGRN)+line(int(X+k*.45),y,int(X+k),y)+fg(LTGRN)+line(int(X-k),y,int(X-k*.8),y)
        o+=fg(WHITE)+b''.join(line(int(X-k1+i),b+1,int(X-k1+i+5),b+1) for i in range(0,2*k1-4,9))
    for (x0,y0,x1,y1) in((-9,30,13,38),(-20,52,24,62),(-34,82,40,95)):
        q=[(X+x0+(x1-x0)*t/12,y0+(y1-y0)*t/12+5*math.sin(math.pi*t/12)) for t in range(13)]
        o+=fg(GOLD)+b''.join(line(int(a[0]),int(a[1]),int(b[0]),int(b[1])) for a,b in zip(q,q[1:]))
    cols=[RED,CYAN,ORANGE,PINK,GOLD]
    for i,(x,y) in enumerate(((-4,24),(7,30),(-12,40),(3,44),(15,42),(-20,64),(-6,56),(9,68),(24,68),(-36,98),(-20,90),(-3,80),(6,98),(22,86),(38,100),(-10,103))):
        o+=fg(cols[i%5])+disc(X+x,y,3)+fg(WHITE)+pt(X+x-1,y-1)
    # star
    o+=fg(GOLD)+b''.join(line(X,9,int(X+9*math.sin(a*math.pi/5)*(1 if a%2==0 else .45)),int(9-9*math.cos(a*math.pi/5)*(1 if a%2==0 else .45))) for a in range(10))+disc(X,9,3)
    # gifts
    for x0,y0,x1,y1,c,d in((66,106,84,121,RED,GOLD),(140,109,158,122,CYAN,WHITE)):
        o+=fg(c)+bar(x0,y0,x1,y1)+fg(d)+bar((x0+x1)//2-1,y0,(x0+x1)//2+1,y1)+line(x0,(y0+y1)//2,x1,(y0+y1)//2)+circle((x0+x1)//2-3,y0-3,3)+circle((x0+x1)//2+3,y0-3,3)
    # the chip
    x0,y0,x1,y1=196,72,276,119
    o+=fg(GREY)+b''.join(bar(x,y0-4,x+2,y1+4) for x in range(x0+4,x1-3,5))+b''.join(bar(x0-4,y,x1+4,y+2) for y in range(y0+4,y1-3,5))
    o+=fg(BLACK)+bar(x0,y0,x1,y1)+fg(GREY)+box(x0+2,y0+2,x1-2,y1-2)+fg(RED)+bar(x0+8,y0,x0+12,y1)
    o+=fg(RED)+circle(x0+5,y0-5,5)+circle(x0+15,y0-5,5)+circle(x0+5,y0-5,4)+circle(x0+15,y0-5,4)+disc(x0+10,y0-3,2)
    o+=E+b'\x3c\x01'+fg(WHITE)+text(27,10,'TCC1014')+fg(GOLD)+text(27,12,'  GIME')+text(27,13,CHIP)
    o+=fg(WHITE)+text(19,3,'Merry Christmas')
    o+=fg(ICE)+text(19,5,'drawn by its own')+text(19,7,'transistors')
    for i in range(130):
        x,y=r.randrange(320),r.randrange(104)
        if not (x>146 and 18<y<66 and x<286) and not (190<x<284 and y>62): o+=fg(WHITE)+pt(x,y)
    return o
CHIP=' VC2645'
def win2(sty=255,y=16,h=8): return dw(sty,0,y,40,h,MOON,DKGRN)+E+b'\x3a\xc8\x01'+E+b'\x3c\x00'+b'\x0c'+E+b'\x21'
def put(d,path,data,new=None):
    D=Disk(bytes(d)); f=dict((n,l) for n,l,z in D.walk())[path]; h=d[f*256:f*256+256]; left=data; segs=[]
    for i in range(48):
        a=int.from_bytes(h[16+5*i:19+5*i],'big'); c=int.from_bytes(h[19+5*i:21+5*i],'big')
        if not c: break
        segs.append((a,c))
    assert sum(c for a,c in segs)*256>=len(data),(path,len(data))
    d[f*256+9:f*256+13]=len(data).to_bytes(4,'big')
    for a,c in segs: q=left[:c*256]; left=left[c*256:]; d[a*256:a*256+len(q)]=q
def disk(files,startup,out):
    d=bytearray(open(BASE,'rb').read())
    for k,v in files.items(): put(d,k,v)
    put(d,'startup',startup.replace('\n','\r').encode()); open(out,'wb').write(d)
def die(c,name,src,out):
    W,H=(176,176) if c=='87' else (208,176)
    im=Image.open(src).convert('RGB'); im=im.resize((W,H),Image.LANCZOS); a=np.array(im,float)
    lo,hi=np.percentile(a,(1,99.3)); a=np.clip((a-lo)/(hi-lo),0,1)*255; m=a.mean(2,keepdims=True); a=np.clip(m+(a-m)*1.9,0,255)
    C=np.array([[((c>>5-i&1)*2+(c>>2-i&1))*85 for i in range(3)] for c in range(64)],float)
    px=a.reshape(-1,3); d=((px[:,None]-C[None])**2).sum(2)
    sel=[0,63]                                   # greedy choice of 16 of the 64
    while len(sel)<16:
        cur=d[:,sel].min(1); best=min((c for c in range(64) if c not in sel),key=lambda c:np.minimum(cur,d[:,c]).sum()); sel.append(best)
    q=np.zeros((H,W),int); e=a.copy(); S=C[sel]
    for y in range(H):
        for x in range(W):
            k=((e[y,x]-S)**2).sum(1).argmin(); q[y,x]=k; r=(e[y,x]-S[k])*.9
            for dx,dy,f in((1,0,7),(-1,1,3),(0,1,5),(1,1,1)):
                if 0<=x+dx<W and y+dy<H: e[y+dy,x+dx]+=r*f/16
    H,W=q.shape; cols=W//8+2; right=40-cols
    gold=min(range(16),key=lambda i:abs((sel[i]>>5&1)*2+(sel[i]>>2&1)-3)+abs((sel[i]>>4&1)*2+(sel[i]>>1&1)-3)+2*((sel[i]>>3&1)*2+(sel[i]&1)))
    o=dw(8,0,0,cols,24,1,0,0)+E+b'\x21'+b''.join(pal(i,p) for i,p in enumerate(sel))+E+b'\x35\x00\x05\x20'+E+b'\x3a\xc8\x01\x0c'
    n=0; y=0
    while y<H:
        h=min(56 if W>180 else 60,H-y); b=q[y:y+h]; d=bytes((b[:,0::2]*16+b[:,1::2]).astype('u1').ravel()); n+=1; assert len(d)<8160
        o+=E+bytes([0x2b,0x50,n,8])+w(W)+w(h)+w(len(d))+d+E+bytes([0x2d,0x50,n])+w(8)+w(8+y); y+=h
    s=dw(255,cols,0,right,24,1,0)+E+b'\x35\x00\x05\x20'+E+b'\x3a\xc8\x01\x0c'
    ls=['The '+name,'GIME chip','','draws its','own die',''] if right<14 else ['The '+name+' GIME','','draws a','portrait','of itself','','320 x 192','16 colors','from 64','','NitrOS-9','Level 2']
    if right<14: ls+=['320x192','16 colors','of 64','','NitrOS-9','Level 2']
    for i,t in enumerate(ls): s+=fg(gold if i<2 else 1)+text(0 if right<14 else 1,2+i,t[:right])
    for i,t in enumerate(['Die photos:','S. Riddle','E. Gavriluk','R. Taylor']): s+=fg(gold if i==0 else 1)+text(0 if right<14 else 1,18+i,t)
    s+=E+b'\x21'
    print(c,cols,right,len(o),len(s),gold)
    disk({'DEFS/os9.d':o,'DEFS/Defsfile':s},'''link shell
montype r
iniz w1 w2
merge /dd/sys/stdfonts /dd/defs/os9.d >/w1
merge /dd/defs/defsfile >/w2
''',out)

if __name__=='__main__':
    k,BASE,out=sys.argv[1:4]
    if k=='tree': disk({'DEFS/os9.d':tree(),'DEFS/Defsfile':win2()},'''link shell
montype r
iniz w1 w2
merge /dd/sys/stdfonts /dd/defs/os9.d >/w1
merge /dd/defs/defsfile >/w2
shell i=/w2&
''',out)
    else: die(k[3:],'19'+k[3:],sys.argv[4],out)
