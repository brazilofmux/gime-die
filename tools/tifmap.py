# Memory-map an uncompressed TIFF (single strip or contiguous strips, RGB or RGBA) as an (H, W, 3) view.
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
def tifmap(f):
    im=Image.open(f); W,H=im.size; ch=len(im.mode) if im.mode in('RGB','RGBA') else None
    assert ch and all(t.codec_name=='raw' for t in im.tile)
    off=im.tile[0].offset; row=W*ch
    for t in im.tile:
        assert t.offset==off+t.extents[1]*row, 'strips not contiguous'
    return np.memmap(f,np.uint8,'r',offset=off,shape=(H,W,ch))[...,:3]
