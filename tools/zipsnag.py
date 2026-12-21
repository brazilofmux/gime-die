# Extract a Dropbox folder zip into <repo>/<torrent path>, keeping only entries whose path and size match the torrents.
# usage: zipsnag.py ZIP   (the zip name is matched to the torrent folder with the same last path component)
import sys, os, zipfile, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from torrent_list import dec
dst=os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files={}
for t in ('1986 GIME','1987 GIME'):
    d,_=dec(open(f'{dst}/torrents/{t}.torrent','rb').read())
    for e in d[b'info'][b'files']:
        files[t+'/'+'/'.join(x.decode() for x in e[b'path'])]=e[b'length']
zp=sys.argv[1]; name=os.path.basename(zp)[:-4]
dirs={os.path.dirname(p) for p in files}
cand=[d for d in dirs if os.path.basename(d)==name]
if len(cand)!=1: sys.exit(f'{name}: torrent folder not unique: {cand}')
base=cand[0]; z=zipfile.ZipFile(zp); moved=skipped=0; unknown=[]
for i in z.infolist():
    if i.is_dir() or i.filename in ('/',''): continue
    rel=i.filename.lstrip('/')
    if '..' in rel.split('/'): unknown.append(rel); continue
    p=f'{base}/{rel}'
    if files.get(p)!=i.file_size: unknown.append(rel); continue
    out=os.path.join(dst,p)
    if os.path.exists(out) and os.path.getsize(out)==i.file_size: skipped+=1; continue
    os.makedirs(os.path.dirname(out),exist_ok=True)
    with z.open(i) as s, open(out+'.tmp','wb') as o: shutil.copyfileobj(s,o,1<<22)
    os.replace(out+'.tmp',out); moved+=1
missing=[p for p in files if p.startswith(base+'/') and not os.path.exists(os.path.join(dst,p))]
print(f'{name} -> {base}: extracted {moved}, already present {skipped}, not in torrent {unknown}, torrent files still missing {len(missing)}', flush=True)
