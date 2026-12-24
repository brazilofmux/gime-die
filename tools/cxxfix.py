# Repairs two faults in the C++ that yosys writes (write_cxxrtl), for sim86_top.cc. usage: cxxfix.py file.cc
# 1. It misses the edges of clocks made inside the design. Every edge is taken here against a copy made at the start of the pass before,
#    and commit() also reports a change while an edge is still waiting. So settle with: while (eval(), commit()) {}
# 2. A flip-flop with set and clear loses its clocked value.
import re,sys
t=open(sys.argv[1]).read()
names={}
def rep(m):
    names[m[2]]=1
    return m[0].replace(m[2]+'.curr','prev_'+m[2]).replace(m[2]+'.next',m[2]+'.curr')
t=re.sub(r'(bool (?:pos|neg)edge_\w+\(\) const \{\s*return !?)([pi]_\w+)\.curr[^;]*;',rep,t)
top=[]
for n in names:
    w=re.search(r'\n\twire<(\d+)> %s\b[^;]*;'%n,t)
    t=t[:w.end()]+'\n\tvalue<%s> prev_%s;'%(w[1],n)+t[w.end():]
    top.append('\tprev_%s = %s.curr;\n'%(n,n))
def drop(m):
    top.append('\t%s = %s;\n'%(m[1],m[2])); return '\n\t\tif (!(%s == %s)) changed = true;'%(m[1],m[2])
t=re.sub(r'\n\t\t(prev_\w+) = (\w+);',drop,t)
left=re.findall(r'edge_\w+\(\) const \{\s*return !?(\w+)\.curr',t)
if left: sys.exit('edges not repaired: %s'%left[:5])
top=sorted(set(top))
i=[m.end() for m in re.finditer(r'\n\tbool (?:pos|neg)edge_\w+ = this->\w+\(\);',t)][-1]
t=t[:i]+'\n'+''.join(top)+t[i:]
t=re.sub(r"(\n\t([pi]_\w+)\.next = )\2\.curr(\.update\()",r"\1\2.next\3",t)  # set/clear flip-flops: do not throw the clocked value away
open(sys.argv[1],'w').write(t); print(len(top),'clocks')
