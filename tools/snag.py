# Move finished downloads whose name and size match a file in the torrents into <repo>/<torrent path>.
import sys, os, shutil
sys.path.insert(0, os.path.dirname(__file__))
from torrent_list import dec  # noqa
src=os.path.expanduser('~/Downloads'); dst=os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
want={}
for t in ('1986 GIME','1987 GIME'):
    d,_=dec(open(f'{dst}/torrents/{t}.torrent','rb').read()); info=d[b'info']
    for e in info[b'files']:
        p='/'.join(x.decode() for x in e[b'path'])
        want.setdefault(os.path.basename(p),[]).append((f'{t}/{p}',e[b'length']))
for f in sorted(os.listdir(src)):
    full=os.path.join(src,f)
    if not os.path.isfile(full) or f not in want: continue
    size=os.path.getsize(full)
    hits=[p for p,l in want[f] if l==size]
    if len(hits)!=1: continue
    if any(x.startswith(f.rsplit('.',1)[0]+'.') and x.endswith('.part') for x in os.listdir(src)): continue
    out=os.path.join(dst,hits[0])
    if os.path.exists(out): continue
    os.makedirs(os.path.dirname(out),exist_ok=True); shutil.move(full,out)
    print('moved',hits[0],size,flush=True)
