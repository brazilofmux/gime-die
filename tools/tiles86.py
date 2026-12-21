# Map 1986 50x metal frames (gime86metal50xN.7z, 285 CR3 frames each) to gime86metal.tif coordinates.
# Archive a (1..15) holds global rows R=(a-1)*5 .. +4; within an archive frame i -> row i//57, column i%57.
# The scan runs leftward (column step -604 thumbnail px) and upward (row step -408); thumbnail = full-res/8 (780x520).
# Fitted on archive 1: 1.26 thumbnail px per metal px (10.1 full-res px per metal px); frame (R=4,c=56) top-left at metal (524,22502).
import sys
K=1.26; X0,Y0=524,22502; SX,SY=604,408
def frame_rect(R,c):
    x=X0+SX*(56-c)/K; y=Y0+SY*(4-R)/K
    return x,y,x+780/K,y+520/K
def frames_for(x0,y0,x1,y1):
    out=[]
    for R in range(75):
        for c in range(57):
            a,b,cc,d=frame_rect(R,c)
            if a<x1 and cc>x0 and b<y1 and d>y0: out.append((R//5+1,(R%5)*57+c,R,c))
    return out
if __name__=='__main__':
    x0,y0,x1,y1=map(float,sys.argv[1:5]); f=frames_for(x0,y0,x1,y1)
    print(len(f),'frames; archives',sorted({a for a,*_ in f}))
    for a in sorted({a for a,*_ in f}):
        print(a,[i for b,i,*_ in f if b==a])
