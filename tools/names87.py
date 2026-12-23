# names87.py dir : names the 1987 wire ends by cell (flip-flops, adder bits); go87.py and near87.py load it; run alone it lists the nets at the 16 right-hand counter flip-flops
import sys
S=sys.argv[1]; src=open('tools/at87.py').read(); sys.argv=['x',S]; exec(src[:src.index("a=sys.argv[2:]")])
F87=eval(open('tools/pins87.py').read().split('F87=')[1].split('\n')[0]); G=sorted(f for f in F87 if f[0]>=26)
AD=[(29,19401,0,'A3'),(29,20648,1,'A4'),(28,19681,0,'A5'),(28,20918,1,'A6'),(28,18912,0,'A7')]
def nm(c,y):
    for k,a,u in F87:
        if c==k and a-8<=y<=a+800: return 'FF%d@%d+%d'%(k,a,a+795-y if u else y-a)
    for k,a,u,n in AD:
        if c==k and (a-620<=y<=a+8 if u else a-8<=y<=a+625): return n+'+%d'%(a-y if u else y-a)
    return 'c%d:'%c+cell(c,y)
if __name__=='__main__':
    SK={35,70,489,524}
    for c,a,u in G:
        print('##',c,a,'mirrored' if u else ''); R={}
        for e in E:
            o=(a+795-e[1]) if u else e[1]-a
            if e[0]==c and -20<=o<=812: R.setdefault(round(o/34.9),[]).append((o,e))
        for k in sorted(R):
            if k in (1,2,14,15): continue
            for o,e in R[k]:
                x=sorted({nm(f[0],f[1]) for f in by[e[4]]}-{nm(e[0],e[1])})
                if x: print('  +%d%s n%d -> %s'%(o,e[2],e[4],' '.join(x)[:260]))
