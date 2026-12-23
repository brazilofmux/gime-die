# rip87.py dir col:row:dir ... : wires on the pins of a 1987 toggle flip-flop. row = its inverse-output row, dir = 1 (Q below it) or -1
import sys
S=sys.argv[1]; A=sys.argv[2:]; sys.argv=['x',S]; exec(open('tools/names87.py').read().split("if __name__")[0])
base={'inv':0,'Q':68,'clr':280,'D':489,'clk':525}
for a in A:
    c,i,u=a.split(':'); c=int(c); i=int(i)   # inverse row, direction +1/-1
    print('##',c,i,u)
    for k,o in base.items():
        y=i+int(u)*o
        for e in sorted((e for e in E if e[0]==c and abs(e[1]-y)<=13),key=lambda e:e[2]):
            x=sorted({'%d:%d%s'%f[:3] for f in by[e[4]]}-{'%d:%d%s'%e[:3]},key=lambda s:abs(int(s.split(':')[0])-c))
            print('   %-4s %d%s n%d %s'%(k,e[1],e[2],e[4],' '.join(x[:9])))
