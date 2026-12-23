# The 1987 latch cells type 85 and type 90 (mirror images) from their transistors, read on the mean picture of 47 and 78 copies.
# Numbers = gate row in type 85 (y from the top of the cell). In type 90 the row is 298 - y. Left strip = N, right strip = P.
# Poly seen: D 31 on both sides; C = N 83 + P 51 (one poly wire, pad at x -148); CB = N 51 + P 81 (two pads, joined in metal: INFERRED);
# The two output inverters have DIFFERENT gates: 275 is the same poly as X's gate 185 (seen: it runs on down the left side), so row 292 = NOT X = Q;
# 245 has its own pad at x -14, y 188, on the output of the X inverter (joined in metal: INFERRED), so row 222 = NOT Q.
# In 107 latches both rows are wired and in none are they tied together outside, as they must be if they are opposite.
# FB = N 103 + P 103; CLR = N 133 + the bent P gate 120-150 (pad at x +130, y 142); X = small inverter 185 (joined to 66/133/148 in metal: INFERRED).
from itertools import product
N=[(31,'D','Y','p'),(51,'CB','p','0'),(83,'C','0','q'),(103,'FB','q','Y'),(133,'CLR','Y','X'),(185,'X','0','FB'),(245,'FB','0','NQ'),(275,'X','QO','0')]
P=[(31,'D','1','r'),(51,'C','r','X'),(81,'CB','X','s'),(103,'FB','s','1'),(135,'CLR','1','X'),(185,'X','1','FB'),(245,'FB','1','NQ'),(275,'X','QO','1')]
def step(v,st):
    "settle from the old state; returns the new state and True if any node was shorted"
    st=dict(st); short=False
    for _ in range(10):
        g={**v,**st}; new=dict(st); short=False
        for n in ('X','FB','NQ','QO'):
            d=[]
            for T,on,src in ((N,1,'0'),(P,0,'1')):
                seen={src}; go=True
                while go:
                    go=False
                    for _r,k,a,b in T:
                        if g[k]==on and (a in seen)!=(b in seen): seen|={a,b}; go=True
                d.append(n in seen)
            if d[0] and d[1]: short=True
            elif d[0] or d[1]: new[n]=int(d[1])
        if new==st: break
        st=new
    return st,short
if __name__=='__main__':
    bad=0; kind={}
    for c,clr,d,q in product((0,1),repeat=4):
        s,sh=step(dict(D=d,C=c,CB=1-c,CLR=clr),dict(X=1-q,FB=q,NQ=1-q,QO=q)); bad+=sh or s['X']==s['FB'] or s['NQ']==s['FB'] or s['QO']!=s['FB']
        kind.setdefault((clr,c),set()).add((d,q,s['FB']))
    print('shorted or inconsistent states:',bad)
    for (clr,c),r in sorted(kind.items()):
        o=[('0',all(f==0 for d,q,f in r)),('D',all(f==d for d,q,f in r)),('old Q',all(f==q for d,q,f in r))]
        print(f'CLR {clr} C {c}: Q =',' / '.join(n for n,ok in o if ok) or '?')
