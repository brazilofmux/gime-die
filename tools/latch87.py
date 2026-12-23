# The set/clear latches of the 1987 line logic: OAI21 (type 265) and OAI211 (type 206) with their pins, 1986 pin map.
# OAI21: out = NOT((a|b)&s), pins a +13, b +48, out +83, s +117. OAI211: s +13, reset +47, out +83, b +118, a +152. Upside down: from the other end.
import sys
S=sys.argv[1]; W=list(map(int,sys.argv[2:6])); sys.argv=['x',S]; exec(open('tools/cross87.py').read().split("if __name__")[0])
g=collections.defaultdict(set)
for e in set(E): g[f(e[4])].add(e[:3])
P={265:dict(a=13,b=48,out=83,s=117),206:dict(s=13,r=47,out=83,b=118,a=152)}
for k in sorted(C):
    if k[3] in P and k[5]>=.5 and W[0]<=k[0]<=W[1] and W[2]<=k[1]<=W[3]:
        print('%d:%d %s%s'%(k[0],k[1],{265:'OAI21',206:'OAI211'}[k[3]],' upside down' if k[4] else ''))
        for n,o in P[k[3]].items():
            y=(k[2]-o) if k[4] else k[1]+o; r=[]
            for e in sorted(set(bycol[k[0]])):
                if abs(e[1]-y)<=9 and len(g[f(e[4])])>1: r.append('%s n%d{%s}'%(e[2],f(e[4]),' '.join('%d:%d%s%s'%(q+('/t%d%+d'%(m[3],(m[2]-q[1]) if m[4] else q[1]-m[1]) if (m:=at(q[0],q[1])) else '',)) for q in sorted(g[f(e[4])]) if q[:2]!=e[:2])[:210]))
            print('   %-3s %d '%(n,y),' | '.join(r) or '-')
