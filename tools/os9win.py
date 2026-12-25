"""OS-9 Level 2 window types 5 (640 dots, 2 colours), 6 (320, 4) and 7 (640, 4) and an overlay window, on the chip models, dot by dot.
  os9win.py disk  installer.dsk out.dsk            makes the disk (see os9pics.py; the installer is only read)
  os9win.py check framedir [framedir2]             frames of a run (s*.bin); two folders are also compared with each other
All shapes are bars, points and straight or 45 degree lines, so the right picture can be computed here. (That grfdrv draws 45 degree lines as stairs
was learned from the first run; the rest was fixed beforehand.) Only the line of text is left out of the comparison."""
import sys,os,glob,numpy as np
import os9pics as O
from os9pics import E,w,dw,pal,fg,bg,at,line,bar,box,pt,text
TYPES=((5,640,2),(6,320,4),(7,640,4)); COL=[0b000001,0b111111,0b110110,0b100100]      # blue, white, yellow, red
def shapes(W,N):
    s=[('bar',0,0,W-1,191,0),('box',0,0,W-1,191,1)]
    s+=[('line',x,8,x,40,1+x//2%(N-1)) for x in range(16,144,2)]                      # stripes one dot wide
    s+=[('bar',160+i*30,8,160+i*30+29,40,i) for i in range(N)]
    s+=[('pt',16+2*x+y%2,48+y,0,0,N-1) for y in range(12) for x in range(40)]         # chequers one dot wide
    s+=[('line',120,50,180,110,1),('line',181,110,241,50,N-1),('line',W-70,60,W-10,120,1)]
    s+=[('bar',x,120,x+(x-16)//16,150,1+(x//16)%(N-1)) for x in range(16,W-32,16)]    # widths 1, 2, 3 ...
    return s+[('line',W-1-x,4,W-1-x,30,1) for x in (3,5,8)]
def codes(sty,W,N):
    o=dw(sty,0,0,W//8,24,1,0,0)+E+b'\x21'+b''.join(pal(i,COL[i]) for i in range(N))+E+b'\x35\x00\x05\x20'
    for k,a,b,c,d,p in shapes(W,N): o+=fg(p)+(pt(a,b) if k=='pt' else {'bar':bar,'box':box,'line':line}[k](a,b,c,d))
    return o+E+b'\x3a\xc8\x01'+fg(1)+text(2,21,f'Type {sty}: {W} x 192, {N} colors')
def want(W,N):
    a=np.zeros((192,W),np.uint8)
    for k,x0,y0,x1,y1,p in shapes(W,N):
        if k=='bar': a[y0:y1+1,x0:x1+1]=p
        elif k=='box': a[[y0,y1],x0:x1+1]=p; a[y0:y1+1,[x0,x1]]=p
        elif k=='pt': a[y0,x0]=p
        else:
            n=max(abs(x1-x0),abs(y1-y0)); assert (x1-x0) in (0,n,-n) and (y1-y0) in (0,n,-n)
            for t in range(n+1):
                y=y0+t*(y1>y0)-t*(y1<y0); a[y,x0+t*(x1>x0)-t*(x1<x0)]=p
                if x0!=x1 and y0!=y1 and t<n: a[y,x0+(t+1)*(1 if x1>x0 else -1)]=p     # grfdrv's 45 degree lines are stairs: across, then down
    return np.repeat(np.array(COL,np.uint8)[a],640//W,1)
OPEN=E+bytes([0x22,1,20,4,40,10,0,3])+b'\x05\x20'+E+b'\x3a\xc8\x01'+text(4,4,'An overlay window')     # 1 = keep what is under it
def main():
    if sys.argv[1]=='disk':
        O.BASE=sys.argv[2]; f=['DEFS/os9.d','DEFS/rbf.d','DEFS/scf.d']; d={n:codes(*t) for n,t in zip(f,TYPES)}; d['DEFS/coco.d']=OPEN; d['DEFS/Defsfile']=E+b'\x23'
        O.disk(d,'''link shell
montype r
iniz w1 w2 w3
merge /dd/sys/stdfonts /dd/defs/os9.d >/w1
sleep 60
merge /dd/defs/rbf.d >/w2
sleep 60
merge /dd/defs/scf.d >/w3
sleep 60
merge /dd/defs/coco.d >/w3
sleep 60
merge /dd/defs/defsfile >/w3
''',sys.argv[3]); return
    L=[]
    for d in sys.argv[2:]:
        F=[(os.path.basename(p),np.fromfile(p,np.uint8).reshape(-1,912)&63) for p in sorted(glob.glob(d+'/s*.bin'))]; L.append(F); seen={}
        for (sty,W,N) in TYPES:
            q=want(W,N); m=np.ones(192,bool); m[166:178]=False; m[0:192]&=True; best=[]
            for n,a in F:
                r=(9999,0,0)
                for y in range(20,60):
                    if y+192>len(a) or len(set(a[y+8]))<2: continue
                    # find x by the stripes line, then compare everything
                    for x in range(80,260):
                        if a[y,x]==q[0,0] and np.array_equal(a[y+20,x:x+640],q[20]):
                            e=int((a[y:y+192,x:x+640]!=q)[m].sum())
                            if e<r[0]: r=(e,y,x)
                if r[0]<9999: best.append((n,)+r)
            ok=[b for b in best if b[1]==0]; print(d,'type',sty,W,N,'right in all dots:',len(ok),'frames',ok[:1],ok[-1:],'| with differences:',[b[:2] for b in best if b[1]][:6])
    if len(L)==2: print('last frames, dots that differ after shifting sideways:',min((int((np.roll(L[1][-1][1],s,1)!=L[0][-1][1]).sum()),s) for s in range(-12,13)))
if __name__=='__main__': main()
