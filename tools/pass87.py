# Does a row that has a wire end on both sides of a cell carry ONE wire over it?  usage: pass87.py dir -> dir/pass87.npz (c, y, left net, right net, score)
# Score = weakest 24 px stretch of the row's cross profile (bright bar, dark edges), taken between the two ends.
import numpy as np,sys; from concurrent.futures import ThreadPoolExecutor
S=sys.argv[1]; src=open(__file__.replace('pass87','at87')).read(); exec(src[:src.index("a=sys.argv[2:]")])
M=np.load(S+'/avg87.npy',mmap_mode='r')
def score(y0,x0,y1,x1):
    n=x1-x0; v=np.zeros(n)
    a,b=min(y0,y1)-24,max(y0,y1)+25; g=np.array(M[a:b,x0:x1],dtype='f4'); xs=np.arange(n); yc=np.interp(xs,[0,n-1],[y0,y1])-a
    best=None
    for d in (-3,0,3):
        P=np.array([g[np.clip((yc+d+k).round().astype(int),0,b-a-1),xs] for k in range(-21,22)])       # 43 x n
        k=np.arange(-21,22); bar=np.abs(k)<=9; edge=(np.abs(k)>=14)&(np.abs(k)<=18)
        w=np.ones(24)/24; f=lambda q: np.convolve(q,w,'valid')
        r=(f(P[bar].mean(0))-f(P[edge].mean(0)))/(f(P.std(0))+4)
        # a cut shows as a dark bar: also the darkest 10 px of the centre line against its neighbours
        c=np.convolve(P[np.abs(k)<=5].mean(0),np.ones(10)/10,'valid'); s=(float(r.min()),float(c.min()))
        if best is None or s>best: best=s
    return best
J=[]
for c in X:
    L=[e for e in E if e[0]==c and e[2]=='L']; R=[e for e in E if e[0]==c and e[2]=='R']
    for l in L:
        for r in R:
            if abs(l[1]-r[1])<8: J.append((c,l,r))
with ThreadPoolExecutor(6) as ex: sc=list(ex.map(lambda j:score(j[1][1],j[1][3],j[2][1],j[2][3]),J))
np.savez(S+'/pass87.npz',p=np.array([(c,(l[1]+r[1])/2,l[4],r[4],s[0],s[1],l[3],r[3]) for (c,l,r),s in zip(J,sc)]))
if __name__=='__main__':
    a=np.array([s[0] for s in sc]); print(len(a)); print(np.histogram(a,bins=np.arange(-2.2,2.6,.2)))
    b=np.array([s[1] for s in sc]); print(np.histogram(b,bins=np.arange(0,240,12)))
