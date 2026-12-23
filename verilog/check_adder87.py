# The 1987 adder cell (gime87_adder.v). Gates as read. Which ways of wiring the inner gate inputs give a full adder? Free: each inner input may take any gate output or pin.
import itertools
A,B,C=[sum(((i>>k)&1)<<i for i in range(8)) for k in (0,1,2)]; F=255; inv=lambda x:F^x; nand=lambda x,y:F^(x&y)
S=A^B^C; Co=(A&B)|(C&(A|B)); n1=nand(A,B); nor=inv(A|B)                          # read: both on the same two poly inputs
sol=0; tot=0; seen={}
base={'A':A,'B':B,'C':C,'n1':n1,'nor':nor}
for K in base:
    k=inv(base[K]); s1={**base,'k':k}
    for M in s1:
        for P in s1:
            q=nand(s1[M],s1[P]); p=inv(s1[P]); s2={**s1,'q':q,'p':p}
            for f in s2:
                nf=inv(s2[f]); s3={**s2,'nf':nf}
                for U,V in itertools.combinations(s3,2):
                    r=nand(s3[U],s3[V]); xn=inv(r&(s3[U]|s3[V])); so=inv(xn); 
                    if so!=S and xn!=S: continue
                    # carry gate: N = c*y + z ; P = c'*v' + w' ; must be complementary and give the carry
                    for c,y,z,v,w in itertools.product(s3,repeat=5):
                        tot+=1; N=(s3[c]&s3[y])|s3[z]; PU=(inv(s3[c])&inv(s3[v]))|inv(s3[w])
                        if N^PU==F and N==Co:
                            fn=(k,q,p,frozenset((s3[U],s3[V])),s3[c],s3[y],s3[z],s3[v],s3[w]); seen.setdefault(fn,[]).append((K,M,P,f,U,V,c,y,z,v,w)); sol+=1
want=[w for v in seen.values() for w in v if w[0]=='nor' and set(w[1:3])=={'k','n1'}]
assert sol and len(want)==sol
# the wiring written in gime87_adder.v
o=inv(nor); q=nand(o,n1); g=inv(n1); p=inv(q); r=nand(p,C); x=inv(r&(p|C)); cn=inv((C&o)|g); up=(inv(C)&inv(g))|inv(o)
assert inv(x)==S and inv(cn)==Co and cn==up
print('proved: the wiring in gime87_adder.v is a full adder;',sol,'completions exist, all with XNOR = NAND(OR, NAND)')
