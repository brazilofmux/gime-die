import sys
def dec(b,i=0):
    c=b[i:i+1]
    if c==b'i':
        e=b.index(b'e',i); return int(b[i+1:e]),e+1
    if c==b'l':
        i+=1;r=[]
        while b[i:i+1]!=b'e': v,i=dec(b,i); r.append(v)
        return r,i+1
    if c==b'd':
        i+=1;r={}
        while b[i:i+1]!=b'e':
            k,i=dec(b,i); v,i=dec(b,i); r[k]=v
        return r,i+1
    col=b.index(b':',i); n=int(b[i:col]); return b[col+1:col+1+n],col+1+n
def main():
  for f in sys.argv[1:]:
      t,_=dec(open(f,'rb').read()); info=t[b'info']
      print('==',f,'name=',info[b'name'].decode(),'piece',info[b'piece length'])
      for k in t:
          if k!=b'info': print('  ',k.decode(), (t[k] if not isinstance(t[k],bytes) else t[k][:200]))
      tot=0
      for e in info.get(b'files',[]):
          tot+=e[b'length']; print(f"{e[b'length']:>12} ", '/'.join(p.decode('utf-8','replace') for p in e[b'path']))
      print('total',tot, 'files',len(info.get(b'files',[])))

if __name__=='__main__': main()
