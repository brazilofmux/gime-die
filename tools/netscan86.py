import sys; A=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=['tools']; from cellnets86 import *
for a in A:
    n,k,x0,x1,y=a.split(':'); print('##',a); seen=set()
    for v in range(int(x0),int(x1),4):
        q=go(v,float(y),k) if k=='V' else go(float(y),v,k)
        if q and q not in seen: seen.add(q); print('  @',v,list(q)[:12],'...' if len(q)>12 else '')
