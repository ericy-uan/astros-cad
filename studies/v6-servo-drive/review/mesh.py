"""Small triangle-mesh distance kit. numpy + scipy only. Units mm.
STLs are read straight from exports/Astros V5 routing.zip (nothing is unpacked).
Local station frame k: x radial, y along the hinge, z up from the outside floor.
"""
import os
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[_v] = '4'
import zipfile, math
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2]
ZIP = ROOT/'exports'/'Astros V5 routing.zip'

def stl(b):
    n = int.from_bytes(b[80:84], 'little')
    d = np.frombuffer(b, dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), offset=84, count=n)
    return d['v'].reshape(-1, 3, 3).astype(float)

def load(path=ZIP):
    with zipfile.ZipFile(path) as z:
        return {Path(k).stem.split('gear - ')[-1]: stl(z.read(k)) for k in z.namelist()
                if k.endswith('.stl') and 'Surface' not in k}

def split(t, h=2.0):
    """bisect longest edges until every edge <= h, so bounding spheres are small"""
    done = []
    while len(t):
        e = np.linalg.norm(t-np.roll(t, -1, 1), axis=2)
        big = e.max(1) > h
        done.append(t[~big]); t = t[big]
        if not len(t): break
        i = e[big].argmax(1); r = np.arange(len(t))
        a, b, c = t[r, i], t[r, (i+1) % 3], t[r, (i+2) % 3]
        m = (a+b)/2
        t = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)])
    return np.concatenate(done)

def rotz(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])

def swing(t, k, deg):
    """open leg k (0,1,2) by deg about its hinge at local x28 z10.5"""
    q = (t@rotz(120*k)).copy()            # world -> local
    a = math.radians(deg); dx, dz = q[..., 0]-28, q[..., 2]-10.5
    q[..., 0] = 28+dx*math.cos(a)+dz*math.sin(a)
    q[..., 2] = 10.5-dx*math.sin(a)+dz*math.cos(a)
    return q@rotz(120*k).T

def cyl(p, q, r, n=48):
    p, q = np.array(p, float), np.array(q, float); u = (q-p)/np.linalg.norm(q-p)
    v = np.cross(u, [0, 0, 1.] if abs(u[2]) < .9 else [1., 0, 0]); v /= np.linalg.norm(v); w = np.cross(u, v)
    a = np.arange(n)*2*np.pi/n; ring = r*(np.cos(a)[:, None]*v+np.sin(a)[:, None]*w)
    A, B = p+ring, q+ring; j = (np.arange(n)+1) % n
    return np.concatenate([np.stack([A, A[j], B], 1), np.stack([A[j], B[j], B], 1),
                           np.stack([np.tile(p, (n, 1)), A[j], A], 1), np.stack([np.tile(q, (n, 1)), B, B[j]], 1)])

def box(lo, hi):
    lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float)
    v = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    return v[np.array(f)]

def revolve(profile, n=180):
    """closed [r,z] loop revolved about Z"""
    a = np.linspace(0, 2*np.pi, n+1); P = np.array(profile, float); out = []
    for (r0, z0), (r1, z1) in zip(P, np.roll(P, -1, 0)):
        f = lambda r, z, t: np.stack([r*np.cos(t), r*np.sin(t), np.full_like(t, z)], 1)
        A, B, C, D = f(r0, z0, a[:-1]), f(r0, z0, a[1:]), f(r1, z1, a[1:]), f(r1, z1, a[:-1])
        out += [np.stack([A, B, C], 1), np.stack([A, C, D], 1)]
    t = np.concatenate(out)
    return t[np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1) > 1e-9]

# ---- exact triangle/triangle distance, done by tri.cs (built once with the Windows C# compiler) ----
import subprocess, struct, tempfile
_CSC = Path(r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe')
_SRC = Path(__file__).with_name('tri.cs'); _EXE = Path(tempfile.gettempdir())/'astros_review_tri.exe'
_srv = None; _n = 0
def _send(b):
    global _srv
    if _srv is None:
        if not _EXE.exists() or _EXE.stat().st_mtime < _SRC.stat().st_mtime:
            subprocess.run([str(_CSC), '/nologo', '/o+', '/platform:x64', '/out:'+str(_EXE), str(_SRC)], check=True)
        _srv = subprocess.Popen([str(_EXE)], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    _srv.stdin.write(b)
I34 = np.eye(4)[:3]
class Mesh:
    """triangles plus an optional rigid move T (3x4). Moving costs nothing until a distance is asked for."""
    def __init__(s, tri, h=None):
        global _n
        s.t = np.ascontiguousarray(tri, float); s.T = I34; s.id = _n; _n += 1
        _send(struct.pack('<ii', 1, len(s.t))+s.t.tobytes())
    def at(s, T):
        o = Mesh.__new__(Mesh); o.t, o.id, o.T = s.t, s.id, T; return o
    def shift(s, v): return s.at(np.c_[np.eye(3), v])
    def tri(s): return s.t@s.T[:, :3].T+s.T[:, 3]
def _inv(T): R = T[:, :3].T; return np.c_[R, -R@T[:, 3]]
def _mul(A, B): return np.c_[A[:, :3]@B[:, :3], A[:, :3]@B[:, 3]+A[:, 3]]
def swingT(k, deg):
    R0 = rotz(120*k); a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    Q = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); h = np.array([28, 0, 10.5])
    return np.c_[R0@Q@R0.T, R0@(h-Q@h)]
def distance(a, b, cap=60.):
    """exact surface distance (0 if surfaces cross) and the point on a. (cap, None) if further apart than cap."""
    _send(struct.pack('<iii', 2, a.id, b.id)+_mul(_inv(b.T), a.T).astype('<f8').tobytes()+struct.pack('<d', cap)); _srv.stdin.flush()
    d, *p = struct.unpack('<4d', _srv.stdout.read(32))
    return (d, None) if d >= cap else (d, b.T[:, :3]@np.array(p)+b.T[:, 3])
def inside(p, tri):
    """ray parity point-in-solid test, off-axis ray"""
    d = np.array([.5377, .2913, .7911]); d /= np.linalg.norm(d); out = []
    a, e1, e2 = tri[:, 0], tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]
    h = np.cross(d, e2); det = (e1*h).sum(1); ok = abs(det) > 1e-12; inv = np.where(ok, 1/np.where(ok, det, 1), 0)
    for x in np.atleast_2d(p):
        s = x-a; u = (s*h).sum(1)*inv; q = np.cross(s, e1); v = (q@d)*inv; t = (e2*q).sum(1)*inv
        out.append(((ok) & (u >= 0) & (v >= 0) & (u+v <= 1) & (t > 1e-9)).sum() % 2 == 1)
    return np.array(out)

def runs(p, u, L, tri, n=4000):
    """solid intervals met by the line p + s*u, 0<=s<=L, using exact ray hits"""
    p, u = np.array(p, float), np.array(u, float); u /= np.linalg.norm(u)
    a, e1, e2 = tri[:, 0], tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]
    h = np.cross(u, e2); det = (e1*h).sum(1); ok = abs(det) > 1e-12; inv = np.where(ok, 1/np.where(ok, det, 1), 0)
    s = p-a; U = (s*h).sum(1)*inv; q = np.cross(s, e1); V = (q@u)*inv; t = (e2*q).sum(1)*inv
    t = np.unique(t[ok & (U >= -1e-9) & (V >= -1e-9) & (U+V <= 1+1e-9)].round(4)); t = t[(t > 0) & (t < L)]
    e = np.r_[0, t, L]; m = inside(p+((e[1:]+e[:-1])/2)[:, None]*u, tri); out = []
    for x, y, g in zip(e, e[1:], m):
        if g and out and abs(out[-1][1]-x) < 1e-6: out[-1][1] = y
        elif g: out.append([x, y])
    return [(round(x, 3), round(y, 3)) for x, y in out]
