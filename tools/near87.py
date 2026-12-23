# near87.py dir x:y ... : segments passing or ending within 30 px of a point, with their nets' ends
import sys
A=sys.argv; S=A[1]; sys.argv=['x',S]; exec(open('tools/names87.py').read().split("if __name__")[0])
for a in A[2:]:
    x,y=map(int,a.split(':')); print('##',a)
    for q,n in zip(seg,root):
        l,p,r,c0,c1,cm=[float(v) for v in q[:6]]; u,v=(x,y) if l else (y,x)
        if p-30<u<r+30 and abs((c0 if abs(u-p)<abs(u-r) else c1)-v)<22:
            print('  %s %d-%d @%d n%d: %s'%('H' if l else 'V',p,r,cm,n,' '.join('%d:%d%s %s;'%(f[0],f[1],f[2],nm(f[0],f[1])) for f in sorted(by.get(n,[]))[:8])))
