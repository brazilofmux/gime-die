# Boots a CoCo 3 ROM on the joined 1986 chip (gime86_chip.v with sim86_coco.cc: board, 6809, PIAs, keyboard) and saves what is on the screen.
# The ROM is Tandy's and Microsoft's and is not part of this project: give the path of your own image (32768 bytes).
# usage: YOSYS=path python boot86.py coco3.rom out.png seconds ['keys to type, \n = ENTER' [out2.png seconds2 'keys2' ...]]
# With DISKROM=disk11.rom (8192 bytes, also your own) and DISK=image (raw, 18 sectors of 256 bytes) there is a floppy controller too, and 'DOS\n' boots OS-9;
# the image is only read. NitrOS-9 Level 2 has its shell after some 9 s, that is 4 to 5 minutes here. A ~ in the keys waits one second.
# CHIP=87 boots the 1987 chip (gime87_chip.v) on the same board.
# With TV=1 the picture is what a composite TV shows (tools/tv86.py), not the RGB pins.
# One second of the CoCo 3 takes some 20 seconds. Several screens run at the same time. BASIC is ready after 0.75 s; typing starts at 0.9 s, 14 keys a second.
import os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
import check_frame86 as F, check_chip86 as C
sys.path.insert(0, os.path.join(F.root, 'tools')); import tv86
rom, jobs = os.path.abspath(sys.argv[1]), sys.argv[2:]; jobs = [(jobs[i:i + 3] + [''])[:3] for i in range(0, len(jobs), 3)]
with tempfile.TemporaryDirectory() as tmp:
    if os.environ.get('CHIP') == '87': import check_chip87; top, files = 'gime87_chip', check_chip87.FILES
    else: top, files = 'gime86_chip', C.FILES
    d = F.build(tmp, 'coco', '', None, top, files, 'sim86_coco.cc'); ps = []
    for k, (out, sec, keys) in enumerate(jobs):
        o = os.path.join(tmp, str(k)); os.mkdir(o)
        ps.append((out, o, subprocess.Popen([d + '/sim', rom, C.FONT, o, sec, keys.replace('\\n', '\n'), '0.9'], stdout=subprocess.PIPE, text=True)))
    for out, o, p in ps:
        log = p.communicate()[0].splitlines()
        if p.returncode: sys.exit('stopped: ' + ' '.join(log[-1:]))
        name = sorted(os.path.join(o, f) for f in os.listdir(o) if f[0] == 's' and f.endswith('.bin'))[-1]; c = np.fromfile(name, np.uint8).reshape(-1, 912) & 63
        im = np.stack([((c >> 5 - i & 1) * 2 + (c >> 2 - i & 1)) * 85 for i in range(3)], -1).astype(np.uint8)
        if os.environ.get('TV'): im = (tv86.picture(np.fromfile(name[:-3] + 'tv', np.uint8)).reshape(-1, 912, 4, 3).mean(2) * 255).astype(np.uint8)
        Image.fromarray(im).resize((912, 2 * len(im)), 0).save(out); print(out, log[-1])
