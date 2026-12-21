# Pad -> pin map for the 1986 GIME die (pads numbered clockwise from the top-left corner of gime86metal.tif).
PINS={1:'VSS',2:'EXTAL',3:'XTAL',4:'RAS*',5:'CAS*',6:'E',7:'Q',8:'R/W*',9:'RESET*',10:'WE0*',11:'WE1*',
 **{12+i:f'CPUD{i}' for i in range(8)},20:'FIRQ*',21:'IRQ*',22:'IL0*',23:'IL1*',24:'IL2*',25:'A0',26:'A1',27:'A2',28:'A3',
 29:'S2',30:'S1',31:'S0',32:'Z0',33:'Z1',34:'Z2',35:'VDD',36:'Z3',37:'Z4',38:'Z5',39:'TEST',40:'Z6',41:'Z7',42:'Z8',
 **{43+i:f'A{4+i}' for i in range(12)},55:'VSYNC*',56:'HSYNC*',**{57+i:f'RAMD{7-i}' for i in range(8)},65:'CVIDEO',66:'B',67:'G',68:'R'}
def pin_of_pad(p):
    if p==59: return 35
    for k in range(1,69):
        q=(26-k)%69 if k<=26 else (95-k if k<=35 else 94-k)
        if q==p: return k
KIND={}
for k,n in PINS.items():
    KIND[k]=('power' if n in('VDD','VSS') else 'analog' if n in('R','G','B','CVIDEO') else 'osc' if 'XTAL' in n
             else 'bidir' if n.startswith(('CPUD','RAMD')) else 'input' if n.startswith('A') or n in('R/W*','RESET*','TEST') or n.startswith('IL')
             else 'output')
if __name__=='__main__':
    for p in range(69):
        k=pin_of_pad(p); print(p,k,PINS[k],KIND[k])
