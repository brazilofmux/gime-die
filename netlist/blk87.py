# Block checks on the whole-chip netlist of the 1987 (chip87.csv, made by script from the photos).
# From the wanted pins back to the named wires, written as Verilog, and compared with the hand-read module by yosys.
# Pins are named 'column,row' or 'column,row,KIND'. Wire names in chip87.csv may change when the file is made again; the pins do not.
import csv,os,re,shutil,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); VER=os.path.join(HERE,'..','verilog')
SC=os.environ.get('NETTMP') or tempfile.mkdtemp(prefix='net87_'); YS=os.environ.get('YOSYS','yosys')
CL=[]; DRV={}; NOW=set()
for r in list(csv.reader(open(os.environ.get('CHIP87') or os.path.join(HERE,'chip87.csv'))))[1:]:
    d=dict(col=int(r[0]),kind=r[1],rows=[],net=[])
    for j,p in enumerate(r[3:]):
        y,n=p.split(':')
        if n[0]=='>': n=n[1:]; DRV.setdefault(n.lstrip('-'),(len(CL),j))
        if n[0]=='-': n=n[1:]; NOW.add((len(CL),j))
        d['rows'].append(int(y)); d['net'].append(n)
    CL.append(d)
def loads(n): return [(i,j) for i,d in enumerate(CL) for j,x in enumerate(d['net']) if x==n and DRV.get(n)!=(i,j)]
def pinof(s):                                  # 'col,row' or 'col,row,KIND' -> (cell, pin)
    p=s.split(','); c,y=int(p[0]),int(p[1]); r=min((abs(ry-y),i,j) for i,d in enumerate(CL) if d['col']==c and (len(p)<3 or d['kind']==p[2]) for j,ry in enumerate(d['rows']) if (i,j) not in NOW)
    assert r[0]<=16,(s,'no pin there, nearest',CL[r[1]]); return r[1],r[2]
def N_(s): return CL[pinof(s)[0]]['net'][pinof(s)[1]] if ',' in s else s
def expr(k,a,o):                               # value of output o of a cell with nets a
    if k in('NAND','AND','NOR','OR'): return {'NAND':'~&','AND':'&','NOR':'~|','OR':'|'}[k]+'{'+', '.join(a[1:])+'}'
    if k=='INV': return '~'+a[1]
    if k=='BUF': return a[1]
    if k in('CKB','N87_CLK'): return ('~' if o==0 else '')+a[2]
    if k=='XOR': return f'{a[1]} ^ {a[2]}'
    if k=='MUX': return f'{a[1]} ? {a[-1]} : {a[-2]}'
    if k=='MUX4': return '{2} ? ({1} ? {3} : {4}) : ({1} ? {5} : {6})'.format(*a)
    if k=='AOI21': return f'~({a[1]} | ({a[2]} & {a[3]}))'
    if k=='AOI22': return f'~(({a[1]} & {a[2]}) | ({a[3]} & {a[4]}))'
    if k=='AOI211': return f'~(({a[1]} & {a[2]}) | {a[3]} | {a[4]})'
    if k=='OAI21': return f'~({a[1]} & ({a[2]} | {a[3]}))'
    if k=='OAI211': return f'~(({a[1]} | {a[2]}) & {a[3]} & {a[4]})'
    if k in('N87_CNT','N87_DIV') and o==3: return f'{a[4]} & {a[1]}'
    if k=='N87_ADD1': a_,b_,c_=a[2:5]; return f'{a_} ^ {b_} ^ {c_}' if o==0 else f'({a_} & {b_}) | ({c_} & ({a_} | {b_}))'          # sum, carry, a, b, carry in: gime87_adder.v
    if k=='N87_ADD2':                          # two bits: sums, carry, a0, b0, carry in, a1, b1
        a_,b_,c_,d_,e_=a[3:8]; m=f'(({a_} & {b_}) | ({c_} & ({a_} | {b_})))'; return f'{a_} ^ {b_} ^ {c_}' if o==0 else f'{d_} ^ {e_} ^ {m}' if o==1 else f'({d_} & {e_}) | ({m} & ({d_} | {e_}))'
    if k=='N87_DEC': n='013457'[o]; return f'~({{{a[6]}, {a[8]}, {a[7]}}} == 3\'d{n})'        # lines-per-field decoder 20 15676: 50 Hz, FF99 D5, D6; which setting is which output is taken from the hand-read model
    if k=='N87_GRP': return '~('+('~' if o<2 else '')+a[5]+' & '+('~' if o%2==0 else '')+a[4]+')'              # A2, A3 -> group of four numbers: gime87_group
    if k=='N87_NUM': return f'~(~{a[4]} & '+('~' if o<2 else '')+a[5]+' & '+('~' if o%2==0 else '')+a[6]+')'      # A0, A1, enable -> number: gime87_numdec
    if k=='N87_SEL': return f'~{a[7]} & ({a[2]} ? ({a[1]} ? {a[3]} : {a[4]}) : ({a[1]} ? {a[5]} : {a[6]}))'      # four-way selector with a wire that forces 0: 1 8001, see gime87_color.v
    if k=='N87_M8': return f'{{{a[11]}, {a[10]}, {a[9]}, {a[8]}, {a[7]}, {a[6]}, {a[5]}, {a[4]}}} >> {{{a[3]}, {a[2]}, {a[1]}}}'      # eight-way selector: selects s0 s1 s2, data 0-7 (tools/mux87.py)
    raise KeyError(k)
def INP(i):                                    # the input wires of a gate
    k=CL[i]['kind']; a=CL[i]['net']
    return [a[1],a[4]] if k in('N87_CNT','N87_DIV') else a[2:3] if k in('CKB','N87_CLK') else a[2:] if k=='N87_ADD1' else a[3:] if k=='N87_ADD2' else a[6:] if k=='N87_DEC' else a[4:] if k in('N87_GRP','N87_NUM') else a[1:]
def cone(goals,given):                         # -> cells in use, wires without a source
    G={N_(k):v for k,v in given.items()}; todo=[N_(g) if isinstance(g,str) else g for g in goals]; use=[]; miss={}; done=set()
    while todo:
        n=todo.pop()
        if n in done or n in G: continue
        done.add(n); d=DRV.get(n)
        if d is None: miss[n]='no driver'; continue
        i,j=d; k=CL[i]['kind']
        if k in('FF','TFF','DFF','RFF','LAT','SFF','DLA','N87_PH','N87_FONT','N87_PAL','N87_MAP') or k in('N87_CNT','N87_DIV') and j!=3: miss[n]=f"{k} {CL[i]['col']} {CL[i]['rows'][0]} pin {j}"; continue
        use.append((n,i,j)); todo+=INP(i)
    return G,use,miss
def run(name,ports,body,goals,given,files,extra='',mut=6,cnt=(),lat=()):
    """ports: free inputs of the test (Verilog text); body: hand-read side; goals: {pin or tuple: expected expression}; cnt: {CNT pin1 : expected next state}; lat: {output of a gate in a loop, whose wire is also in given : expected value of the gate}"""
    gs=list(goals)+[x for c in cnt for x in (lambda d:(d['net'][4],d['net'][5],d['net'][6]))(CL[pinof(c)[0]])]
    LT=[(DRV[N_(g)],v) for g,v in (lat.items() if lat else ())]; gs+=[n for (i,j),v in LT for n in CL[i]['net'][1:]]
    G,use,miss=cone(gs,given)
    if miss: print(name,'OPEN:',miss); return False
    at={n:i for n,i,j in use}; seen={}                                     # a loop of gates would let the solver "prove" anything: refuse it
    def loop(n,path):
        if n not in at or seen.get(n)==2: return None
        if seen.get(n)==1: return path[path.index(n):]+[n]
        seen[n]=1; r=next((x for x in (loop(m,path+[n]) for m in INP(at[n])) if x),None); seen[n]=2; return r
    for n in list(at):
        r=loop(n,[])
        if r: print(name,'LOOP, nothing proved:',r); return False
    def text(bad=None):
        o=[f'module t({ports}, output ok);',body]; ws=sorted({n for n,_,_ in use}|set(G)); o.append('  wire '+', '.join('w_'+w for w in ws)+';')
        o+=[f'  assign w_{n} = {v};' for n,v in G.items()]
        for q_,(n,i,j) in enumerate(use): o.append(f"  assign w_{n} = {'~' if q_==bad else ''}({expr(CL[i]['kind'],['w_'+x for x in CL[i]['net']],j)});  // {CL[i]['kind']} {CL[i]['col']} {CL[i]['rows'][0]}")
        t=[f'(w_{N_(g)} == ({v}))' for g,v in goals.items()]
        for q_,((i,j),v) in enumerate(LT): t.append(f"(({'~' if bad==len(use)+q_ else ''}({expr(CL[i]['kind'],['w_'+x for x in CL[i]['net']],j)})) == ({v}))")
        for c,v in (cnt.items() if cnt else ()):
            a=['w_'+x for x in CL[pinof(c)[0]]['net']]; t.append(f'(({a[5]} ? {a[6]} : ({a[4]} ^ {a[1]})) == ({v}))')
        o.append('  assign ok = '+' & '.join(t)+';\nendmodule'); return '\n'.join(o)
    for f in files: t_=f'{SC}/{f}.{os.getpid()}_{name}'; shutil.copy(os.path.join(VER,f),t_); os.replace(t_,f'{SC}/{f}')   # whole or not at all: checks run side by side
    def go(bad):
        p=f'{SC}/t_{name}_{os.getpid()}_{bad}.v'; open(p,'w').write(text(bad)); r=subprocess.run([YS,'-q','-p',f"read_verilog {os.path.basename(p)} {' '.join(os.path.basename(f) for f in files)}; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 -show-inputs t"],cwd=SC,capture_output=True,text=True)
        if bad is not None or r.returncode==0: os.remove(p)
        return r
    step=max(1,len(use)//max(mut,1)); B=[None]+list(range(0,len(use),step))[:mut]+[len(use)+q for q in range(len(LT))]
    with ThreadPoolExecutor(8) as ex: R=list(ex.map(go,B))
    good=R[0].returncode==0; f=sum(r.returncode!=0 and 'proof did fail' in (r.stdout+r.stderr).lower() for r in R[1:])
    print(name,'PROVED' if good else 'DIFFERS',len(use)+len(LT),'cells; broken copies failing',f,'of',len(B)-1)
    if not good: print((R[0].stdout[-1800:]+R[0].stderr[-900:]))
    return good and f==len(B)-1
