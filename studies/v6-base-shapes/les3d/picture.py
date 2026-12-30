"""Mean-flow picture (axial speed / fall speed, blue = reversed) from the centre-plane slice. python picture.py RUN [RUN...] -> flow_mean.png"""
import sys, os, zlib, struct
import numpy as np
from reattach import slice0, ROOT
from geometry import inside
def panel(n):
    d, L, a = slice0(n); u = a[2:-2, 2:-2, 2] / d['U']; s = d['D']/64; X = ((np.arange(L['nx'])+.5+L['x0'])[None,2:-2]/s); Z = (np.arange(L['nz'])+.5+L['z0'])[2:-2,None]/s; dead = inside(d['job'], X, 0.5/s, Z)
    v = np.clip(u, -0.5, 1.3); r = np.interp(v, [-.5, 0, .5, 1, 1.3], [20, 235, 250, 200, 120]); g = np.interp(v, [-.5, 0, .5, 1, 1.3], [60, 240, 180, 60, 10]); b = np.interp(v, [-.5, 0, .5, 1, 1.3], [160, 245, 80, 30, 30])
    im = np.stack([r, g, b], -1); im[dead] = 90
    im = im.transpose(1, 0, 2)                     # flow left to right
    if d['D'] != 64: k = 64 / d['D']; ix = (np.arange(int(im.shape[0] * k)) / k).astype(int); iy = (np.arange(int(im.shape[1] * k)) / k).astype(int); im = im[ix][:, iy]
    return im.repeat(2, 0).repeat(2, 1).astype(np.uint8)
P = [panel(n) for n in sys.argv[1:]]; w = max(p.shape[1] for p in P)
im = np.concatenate([np.pad(p, ((0, 6), (0, w - p.shape[1]), (0, 0)), constant_values=255) for p in P])
raw = b''.join(b'\0' + r.tobytes() for r in im); ch = lambda t, x: struct.pack('>I', len(x)) + t + x + struct.pack('>I', zlib.crc32(t + x))
open(os.path.join(ROOT, 'flow_mean.png'), 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', im.shape[1], im.shape[0], 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw)) + ch(b'IEND', b''))


