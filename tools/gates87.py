# The NAND gates of some 1987 columns with whole wires (after cross87): output and inputs, rows and net names. usage: gates87.py dir c0 c1 y0 y1 [name=col:row:side ...]
import sys,collections
S=sys.argv[1]; ARGS=sys.argv[2:]; sys.argv=['x',S]; exec(open('tools/cross87.py').read().split("if __name__")[0])
c0,c1,y0,y1=map(int,ARGS[:4]); N={}
for q in ARGS[4:]:
    n,p=q.split('='); c,y,s=p.split(':')
    for e in E:
        if e[0]==int(c) and e[2]==s and abs(e[1]-int(y))<=5: N.setdefault(f(e[4]),n)
grp=collections.defaultdict(set)
for e in set(E): grp[f(e[4])].add(e[:3])
NIN={88:8,110:6,157:5,161:5,151:5,156:6,207:4,204:4,217:4,253:3,251:3}
src={}
for k in C:
    if k[3] in OUT:
        y=(k[2]-OUT[k[3]]) if k[4] else k[1]+OUT[k[3]]
        for e in bycol[k[0]]:
            if abs(e[1]-y)<=8 and len(grp[f(e[4])])>1: src[f(e[4])]='out%d:%d'%k[:2]
for k in sorted(C):
    if not(c0<=k[0]<=c1 and y0<=k[1]<=y1 and k[3] in NIN and k[5]>=.55): continue
    r=collections.defaultdict(set)
    for e in bycol[k[0]]:
        if k[1]-2<=e[1]<=k[2]+2 and len(grp[f(e[4])])>1:
            o=(k[2]-e[1]) if k[4] else e[1]-k[1]; r[round((o-17)/34.7)].add(f(e[4]))
    oi=round((OUT.get(k[3],-99)-17)/34.7); n=lambda v:'/'.join(N.get(x,src.get(x,'n%d'%x)) for x in sorted(v)) or '?'
    print('%d:%d NAND%d t%d%s'%(k[0],k[1],NIN[k[3]],k[3],'u' if k[4] else ''),'out',n(r.get(oi,set())),'|',' , '.join(('%d='%((k[2]-17-round(34.7*i)) if k[4] else k[1]+17+round(34.7*i)))+n(r.get(i,set())) for i in range(9 if k[3]==88 else 7 if k[3]in(110,156) else 6 if k[3] in(157,161,151) else 5 if k[3] in (207,204,217) else 4) if i!=oi))
