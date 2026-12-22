# Switch-level simulation of the 1986 toggle-type flip-flop cell (column 0, y 13573-14231), from its transistors.
# Transistors (type, gate, node, node) read from acid1; contacts joined by first-layer metal read from 50x frames 7/6 and 7/63.
# Four nets are left free (D, R, F, H = which gate or latch node drives each) and every combination is tried, so the
# result does not rest on the hard-to-see metal around the clear pin. usage: tffsim86.py
from itertools import product
FETS=[('n','F','VSS','m1'),('n','CLR','m1','B'),('p','F','VDD','B'),('p','CLR','VDD','B'),          # NAND2 B (series link of the two n parts inferred)
      ('n','S','VSS','m2'),('n','CLR','m2','A'),('p','S','VDD','A'),('p','CLR','VDD','A'),          # NAND2 A
      ('n','D','VSS','s1'),('n','q','s1','S'),('p','D','VDD','s2'),('p','p','s2','S'),              # S = not D while q
      ('n','F','VSS','s3'),('n','p','s3','S'),('p','F','VDD','s4'),('p','q','s4','S'),              # S = not F while p
      ('n','H','VSS','t1'),('n','p','t1','T'),('p','H','VDD','t2'),('p','q','t2','T'),              # T = not H while p
      ('n','R','VSS','t3'),('n','q','t3','T'),('p','R','VDD','t4'),('p','p','t4','T'),              # T = not R while q
      ('n','S','VSS','o1'),('p','S','VDD','o1'),('n','D','VSS','o2'),('p','D','VDD','o2'),          # output inverters
      ('n','CK','VSS','q'),('p','CK','VDD','q'),('n','q','VSS','p'),('p','q','VDD','p')]            # clock inverters
def settle(v,tie,fets=FETS):
    """relax to a steady state; returns (state, fault)"""
    g=lambda n:v[tie.get(n,n)]
    for _ in range(60):
        on=[(a,b) for t,G,a,b in fets if g(G)==(1 if t=='n' else 0)]; adj={}
        for a,b in on: adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
        def reach(s):
            seen={s}; st=[s]
            while st:
                for y in adj.get(st.pop(),[]):
                    if y not in seen and y not in('VDD','VSS'): seen.add(y); st.append(y)
            return seen
        hi,lo=reach('VDD'),reach('VSS'); n=dict(v); ch=False; fight=False
        for x in v:
            if x in('VDD','VSS','CK','CLR'): continue
            u,d=x in hi,x in lo
            if u and d: fight=True
            elif u or d: n[x]=int(u)
        if n==v: return v,('fight' if fight else None)
        v=n
    return v,'oscillates'
def run(tie,ck,clr,init):
    v={n:init for t,G,a,b in FETS for n in(a,b)}; v.update(VDD=1,VSS=0,CK=ck[0],CLR=clr[0]); out=[]
    for c,r in zip(ck,clr):
        v['CK'],v['CLR']=c,r; v,e=settle(v,tie)
        if e: return e,out
        out.append((v['o2'],v['o1']))
    return None,out
if __name__=='__main__':
    ck=[0,1]*10; clr=[0,0]+[1]*18; ok={}
    for d,r,f,h in product('ASTB',repeat=4):
        tie=dict(D=d,R=r,F=f,H=h); res=[run(tie,ck,clr,i) for i in(0,1)]
        if any(e for e,_ in res): kind='fault'
        elif res[0][1][2:]!=res[1][1][2:]: kind='depends on power-up'
        else:
            o=[a for a,_ in res[0][1][4:]]; edges=[i for i in range(1,len(o)) if o[i]!=o[i-1]]
            kind='steady' if not edges else 'toggles once per clock' if {b-a for a,b in zip(edges,edges[1:])}=={2} else 'other'
        ok.setdefault(kind,[]).append((d,r,f,h))
    for k,l in ok.items(): print(f'{len(l):4} {k}',[''.join(x) for x in l] if k!='fault' and len(l)<40 else '')
    tie=dict(D='A',R='A',F='T',H='B')
    print('As read (D=R=A, F=T, H=B): D,R seen in metal; F,H the only pair giving two working latches')
    e,o=run(tie,ck,clr,0); print(' clock pin',*ck); print(' reset pin',*clr); print(' output   ',*[a for a,_ in o],e or ''); print(' inverse  ',*[b for _,b in o])
    for lvl in(0,1):      # start with a proper reset, run, then pulse the clear with the clock held still, then run on
        ck2=[0,0]+[0,1]*3+([1] if lvl else [0])*4+([0,1] if lvl else [1,0])*3; cl2=[0]+[1]*8+[0,0,1]+[1]*6
        for name,c in(('',ck2),(' (one more clock first)',[0,0,0,1]+ck2[2:])):
            r=cl2 if not name else [0]+[1]*2+cl2[1:]; e,o=run(tie,c,r,0)
            print(f' clear while clock pin stays {lvl}{name}:',e or ''); print('   clock ',*c); print('   clear ',*r); print('   output',*[a for a,_ in o]); print('   invers',*[b for _,b in o])
