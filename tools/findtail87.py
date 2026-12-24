# where do driver ends (as in the RAM latches) sit: slide the mean over columns, both ways up. usage: findtail87.py dir x:y0:y1 ...
import numpy as np,sys
M=np.load(sys.argv[1]+'/m1.npy',mmap_mode='r'); A=np.load(sys.argv[1]+'/a3.npy',mmap_mode='r')
def n(g): g=np.array(g,float); g-=g.mean(); return g/(g.std()+1e-9)
H=190; R=[(15076,10664),(15076,11222),(15076,6474),(15076,7034),(15902,10978),(16791,3192),(16791,3750),(16791,4274)]
def cut(P,x,y,f=0): g=P[y:y+H:2,x-160:x+160:2]; return n(g[::-1] if f else g)
ref=[n(np.mean([cut(P,x,y+205) for x,y in R],0)) for P in (M,A)]
for q in sys.argv[2:]:
    x,a,b=map(int,q.split(':')); L=[]
    for y in range(a,b,2):
        for f in (0,1):
            c=max(sum((cut(P,x+dx,y+dy,f)*r).mean() for P,r in zip((M,A),ref) for dy in (0,))/2 for dx in (-6,-2,2,6))
            bus=y+163 if not f else y+H-163; L.append((round(c,2),bus,'up' if not f else 'flipped'))
    L.sort(reverse=True); o=[]
    for l in L:
        if l[0]>.45 and all(abs(l[1]-k[1])>30 for k in o): o.append(l)
    print(x,'(score, bus row, way)',o[:12])
