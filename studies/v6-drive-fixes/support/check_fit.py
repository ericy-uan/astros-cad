"""Final fit check of AstrosDrumSupport.fs. Dimensions are transcribed from the .fs, not from design.md.
Run: python -B check_fit.py            all sections, final design
     python -B check_fit.py EF         only those sections
     python -B check_fit.py EF BUSH    the fallback: tube under the drum, floor bush and doorway
Drum lips and fairlead gates are rebuilt from cords/AstrosCordLink.fs, corner blocks from lock/design.md.
Method: new solids are exact signed-distance (CSG) shapes; V5 parts are the export STLs (exact point-triangle
distance, ray parity for the sign). Gap = least signed distance of one body's surface samples to the other body,
both ways. Negative = overlap depth. Sampling pitch about 0.25, so gaps are good to about 0.1. Not an Onshape check."""
import os, sys, math
os.environ['OMP_NUM_THREADS'] = os.environ['OPENBLAS_NUM_THREADS'] = '2'
sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'Astros - SG90 recovery' / 'servo-drive' / 'review'))
from mesh import load, split, swing

P = load()
key = lambda s: next(k for k in P if s in k)
PITCH = 0.3
BUSH = 'BUSH' in sys.argv
RUN = ''.join(a for a in sys.argv[1:] if a != 'BUSH').upper() or 'ABCDEFGHI'


def crop_split(t, h, lo, hi):
    """split like mesh.split but drop pieces outside the box as it goes, to save memory"""
    done = [np.zeros((0, 3, 3))]
    while len(t):
        t = t[((t.max(1) >= lo) & (t.min(1) <= hi)).all(1)]
        if not len(t): break
        e = np.linalg.norm(t - np.roll(t, -1, 1), axis=2)
        big = e.max(1) > h
        done.append(t[~big]); t = t[big]
        if not len(t): break
        i = e[big].argmax(1); r = np.arange(len(t))
        a, b, c = t[r, i], t[r, (i + 1) % 3], t[r, (i + 2) % 3]
        m = (a + b) / 2
        t = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)])
    return np.concatenate(done)


# ---------- STL bodies ----------
class Stl:
    def __init__(s, tri):
        s.t = np.asarray(tri, float)
        s.lo, s.hi = s.t.reshape(-1, 3).min(0), s.t.reshape(-1, 3).max(0)
        c = s.t.mean(1)
        s.rad = np.linalg.norm(s.t - c[:, None], axis=2).max(1)
        s.c = c

    def inside(s, p):
        p = p + np.array([1.3e-4, 2.7e-4, 0])          # keep the vertical ray off edges
        out = np.zeros(len(p), bool)
        m = ((p > s.lo - 1e-3) & (p < s.hi + 1e-3)).all(1)
        q = p[m]
        a, b, c = s.t[:, 0], s.t[:, 1], s.t[:, 2]
        den = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
        ok = abs(den) > 1e-12
        a, b, c, den = a[ok], b[ok], c[ok], den[ok]
        res = np.zeros(len(q), int)
        cols = np.floor(q[:, :2] / 2.0).astype(np.int64)
        u_, inv = np.unique(cols, axis=0, return_inverse=True)
        order = np.argsort(inv.ravel(), kind='stable')
        cuts = np.searchsorted(inv.ravel()[order], np.arange(len(u_) + 1))
        xy = np.stack([a[:, :2], b[:, :2], c[:, :2]], 1)
        xlo, xhi = xy.min(1), xy.max(1)
        for n_ in range(len(u_)):
            ii = order[cuts[n_]:cuts[n_ + 1]]
            lo_, hi_ = q[ii, :2].min(0), q[ii, :2].max(0)
            t_ = ((xhi >= lo_) & (xlo <= hi_)).all(1)
            aa, bb, cc, dd = a[t_], b[t_], c[t_], den[t_]
            x, y, z = (q[ii, j][:, None] for j in range(3))
            u = ((bb[:, 1] - cc[:, 1]) * (x - cc[:, 0]) + (cc[:, 0] - bb[:, 0]) * (y - cc[:, 1])) / dd
            v = ((cc[:, 1] - aa[:, 1]) * (x - cc[:, 0]) + (aa[:, 0] - cc[:, 0]) * (y - cc[:, 1])) / dd
            h = u * aa[:, 2] + v * bb[:, 2] + (1 - u - v) * cc[:, 2]
            res[ii] = ((u >= 0) & (v >= 0) & (u + v <= 1) & (h > z)).sum(1)
        out[m] = res % 2 == 1
        return out
    def udist(s, p, cap):
        """exact distance to the surface, clipped at cap; points are grouped into small cells"""
        best = np.full(len(p), cap)
        if not len(p):
            return best
        cell = max(1.0, cap)
        k = np.floor(p / cell).astype(np.int64)
        u, inv = np.unique(k, axis=0, return_inverse=True)
        order = np.argsort(inv.ravel(), kind='stable')
        cuts = np.searchsorted(inv.ravel()[order], np.arange(len(u) + 1))
        tlo, thi = s.t.min(1), s.t.max(1)
        for c in range(len(u)):
            idx = order[cuts[c]:cuts[c + 1]]
            lo, hi = p[idx].min(0), p[idx].max(0)
            tri = s.t[((thi >= lo - cap) & (tlo <= hi + cap)).all(1)]
            if not len(tri):
                continue
            # drop triangles whose plane is further than cap from the whole cell
            n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
            ln = np.linalg.norm(n, axis=1)
            mid_ = (lo + hi) / 2
            far = abs(((mid_ - tri[:, 0]) * n).sum(1)) > (cap + np.linalg.norm(hi - lo) / 2) * ln
            tri = tri[~far | (ln < 1e-12)]
            if not len(tri):
                continue
            step = max(1, 60000 // len(tri))
            for j in range(0, len(idx), step):
                ii = idx[j:j + step]
                d = pt_tri(np.repeat(p[ii], len(tri), axis=0), np.tile(tri, (len(ii), 1, 1)))
                best[ii] = np.minimum(best[ii], d.reshape(len(ii), len(tri)).min(1))
        return best
    def sd(s, p, cap=1.5):
        d = s.udist(p, cap)
        return np.where(s.inside(p), -d, d)

    def samples(s, lo=None, hi=None):
        t = s.t
        if lo is not None:
            t = t[((t.max(1) >= lo) & (t.min(1) <= hi)).all(1)]
        if not len(t):
            return np.zeros((0, 3))
        f = crop_split(t, PITCH * 1.6, *((lo, hi) if lo is not None else (s.lo - 1, s.hi + 1)))
        q = np.concatenate([f.reshape(-1, 3), f.mean(1)])
        q = np.unique(q.round(3), axis=0)
        if lo is not None:
            q = q[((q >= lo) & (q <= hi)).all(1)]
        return q


def pt_tri(p, t):
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    ab, ac = b - a, c - a
    n = np.cross(ab, ac)
    nn = (n * n).sum(1)
    nn = np.where(nn < 1e-18, 1e-18, nn)
    ap = p - a
    g = (np.cross(ab, ap) * n).sum(1) / nn
    b_ = (np.cross(ap, ac) * n).sum(1) / nn
    inside = (g >= 0) & (b_ >= 0) & (g + b_ <= 1)
    plane = abs((ap * n).sum(1)) / np.sqrt(nn)

    def seg(u, v):
        d = v - u
        s = np.clip(((p - u) * d).sum(1) / np.maximum((d * d).sum(1), 1e-18), 0, 1)
        return np.linalg.norm(p - u - s[:, None] * d, axis=1)
    edge = np.minimum(np.minimum(seg(a, b), seg(b, c)), seg(c, a))
    return np.where(inside, plane, edge)


# ---------- analytic solids ----------
def grid(u0, u1):
    n = max(2, int(math.ceil((u1 - u0) / PITCH)) + 1)
    return np.linspace(u0, u1, n)


class Solid:
    def __or__(a, b): return Op(a, b, 'u')
    def __sub__(a, b): return Op(a, b, 's')

    def samples(s, *_):
        q = s.raw()
        return q[abs(s.sd(q)) < 2e-3]       # keep only points on the boundary of the final solid

    def inside(s, p): return s.sd(p) < 0


class Box(Solid):
    def __init__(s, a, b):
        s.lo, s.hi = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float)

    def sd(s, p, cap=None):
        d = np.maximum(s.lo - p, p - s.hi)
        return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(1), 0)

    def raw(s):
        out = []
        for ax in range(3):
            i, j = [k for k in range(3) if k != ax]
            U, V = np.meshgrid(grid(s.lo[i], s.hi[i]), grid(s.lo[j], s.hi[j]))
            for val in (s.lo[ax], s.hi[ax]):
                q = np.zeros((U.size, 3))
                q[:, i], q[:, j], q[:, ax] = U.ravel(), V.ravel(), val
                out.append(q)
        return np.concatenate(out)


class Cyl(Solid):
    """axis parallel to Z"""
    def __init__(s, r, z0, z1, x=0.0, y=0.0):
        s.r, s.z0, s.z1, s.x, s.y = r, z0, z1, x, y
        s.lo, s.hi = np.array([x - r, y - r, z0]), np.array([x + r, y + r, z1])

    def sd(s, p, cap=None):
        a = np.hypot(p[:, 0] - s.x, p[:, 1] - s.y) - s.r
        b = np.maximum(s.z0 - p[:, 2], p[:, 2] - s.z1)
        return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0)

    def raw(s):
        th = np.linspace(0, 2 * np.pi, int(2 * np.pi * s.r / PITCH) + 24, endpoint=False)
        T, Z = np.meshgrid(th, grid(s.z0, s.z1))
        out = [np.c_[s.x + s.r * np.cos(T.ravel()), s.y + s.r * np.sin(T.ravel()), Z.ravel()]]
        for z in (s.z0, s.z1):
            for r in grid(0, s.r):
                t = th[::max(1, int(s.r / max(r, PITCH)))]
                out.append(np.c_[s.x + r * np.cos(t), s.y + r * np.sin(t), np.full(len(t), z)])
        return np.concatenate(out)


class Op(Solid):
    def __init__(s, a, b, kind):
        s.a, s.b, s.kind = a, b, kind
        s.lo = np.minimum(a.lo, b.lo) if kind == 'u' else a.lo
        s.hi = np.maximum(a.hi, b.hi) if kind == 'u' else a.hi

    def sd(s, p, cap=1.5):
        a, b = s.a.sd(p), s.b.sd(p)
        return np.minimum(a, b) if s.kind == 'u' else np.maximum(a, -b)

    def raw(s): return np.concatenate([s.a.raw(), s.b.raw()])


class Rot(Solid):
    """a solid turned about the can axis"""
    def __init__(s, m, deg):
        a = math.radians(deg); s.m = m
        s.R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]])
        c = np.array([[x, y, z] for x in (m.lo[0], m.hi[0]) for y in (m.lo[1], m.hi[1]) for z in (m.lo[2], m.hi[2])]) @ s.R.T
        s.lo, s.hi = c.min(0), c.max(0)
    def sd(s, p, cap=None): return s.m.sd(p @ s.R)
    def raw(s): return s.m.raw() @ s.R.T


# ---------- dimensions as written in the .fs ----------
FLOOR, DRUM_FACE, FRAME_LOW, FRAME_TOP, FRAME_X, FRAME_Y, POCKET_Y = 2.5, 7.4, 10.4, 20.4, 13, 8.5, 6.5
DOOR = (-4.5, 7)
hornDrop, earDrop, holeSpan, outputOffset, hornHub, hornT = 3.8, 8.8, 28, 5.5, 7, 1.5
CASE_X, CASE_Y, EAR_X = 11.5, 6.1, 16.25
headBore, screwHole, web, hornLength, hornWidth, floorBore = 4.4, 2.2, 1.5, 15.6, 4.6, 6
caseRoom, earRoom, ledgeDepth, pilot, doorHeight, footX, footY = 23.6, 33.8, 6, 1.6, 2 if BUSH else 0, 3, 5.5

bossZ = DRUM_FACE + hornDrop
ledgeZ = bossZ + earDrop
mid = -outputOffset
seatZ = DRUM_FACE - web
headR, screwR = headBore / 2, screwHole / 2
hubTop, splineTip = bossZ - 0.3, bossZ - 3.2
caseHalf = caseRoom / 2
ledgeLow = ledgeZ - ledgeDepth
low = bossZ + 4.5
doorTop = FRAME_LOW + doorHeight

stl_drum = Stl(P[key('Common shaft')])
stl_cradle = Stl(P[key('Floor cradle')])
stl_shell = Stl(P[key('unibody')])
drumLow = 2.6 if BUSH else stl_drum.lo[2]


class Wrap(Solid):
    """an STL body used inside a CSG tree"""
    def __init__(s, m): s.m, s.lo, s.hi = m, m.lo, m.hi
    def sd(s, p, cap=1.5): return s.m.sd(p, cap)
    def raw(s): return s.m.samples()


hub = Cyl(hornHub / 2, DRUM_FACE, hubTop) | Box((-hornLength / 2, -hornWidth / 2, DRUM_FACE), (hornLength / 2, hornWidth / 2, DRUM_FACE + hornT))
horn = hub - (Cyl(2.45, splineTip - 0.1, hubTop + 1) | Cyl(screwR, DRUM_FACE - 0.5, splineTip + 0.5))
case = Box((mid - CASE_X, -CASE_Y, low), (mid + CASE_X, CASE_Y, low + 22.7))
ears = Box((mid - EAR_X, -CASE_Y, ledgeZ), (mid + EAR_X, CASE_Y, ledgeZ + 2.5))
servo = case | ears | Cyl(5.4, bossZ, low + 0.5) | Cyl(2.4, splineTip, bossZ + 0.5)
lips = (Cyl(8, 4.2, 5.1) | Cyl(8, 6.5, 7.4)) - Cyl(7, 4.0, 7.6)
drum = Wrap(stl_drum) | lips | Cyl(headR, seatZ, DRUM_FACE)
if BUSH: drum = drum | Cyl(3.15, 2.6, 4.7)
drum = drum - (Cyl(headR, drumLow - 1, seatZ) | Cyl(screwR, seatZ - 0.5, DRUM_FACE + 0.5))
ledgeA = Box((-22.5, -POCKET_Y - .5, ledgeLow), (mid - caseHalf, POCKET_Y + .5, ledgeZ))
ledgeB = Box((mid + caseHalf, -POCKET_Y - .5, ledgeLow), (11.5, POCKET_Y + .5, ledgeZ))
foot = Box((FRAME_X - footX, -FRAME_Y, FLOOR), (FRAME_X, -(FRAME_Y - footY), FRAME_LOW + .5))
door = Box((DOOR[0], POCKET_Y - .5, FRAME_LOW - 1), (DOOR[1], FRAME_Y + 1, doorTop))
holes = Cyl(pilot / 2, ledgeLow - 1, ledgeZ + 1, mid - holeSpan / 2) | Cyl(pilot / 2, ledgeLow - 1, ledgeZ + 1, mid + holeSpan / 2)
room = Box((mid - earRoom / 2, -POCKET_Y, ledgeZ), (mid + earRoom / 2, POCKET_Y, max(ledgeZ, FRAME_TOP) + 1))
cradle = Wrap(stl_cradle) | ledgeA | ledgeB | foot
if BUSH: cradle = cradle - door
cradle = cradle - (holes | room)
if BUSH: floorBore = 10.2
shell = Wrap(stl_shell) - Cyl(floorBore / 2, -1, FLOOR + 1)
bush = Cyl(5, 0, 4) - Cyl(3.25, -1, 5)
gate = Cyl(0.6, 2.5, 7.35, 18.068, -1.5) | Box((17.468, -1.5, 2.5), (18.668, 1.45, 5.1)) | Box((17.468, -1.5, 6.5), (18.668, 1.45, 7.35))
block = Box((23.6, -19, 2.5), (30.2, -6, 14.9))   # lock corner block, drawn bigger than it is

PRINTED = {'drum', 'cradle', 'shell', 'bush', 'arm', 'sole', 'fairlead', 'pin cup', 'pin seat'}
cache = {}


def samp(name, body):
    if name not in cache:
        if name == 'shell':
            q = np.concatenate([stl_shell.samples(np.array([-29, -14, -1]), np.array([22, 14, 45])),
                                Cyl(floorBore / 2, 0, FLOOR).raw()])
            cache[name] = q[abs(body.sd(q)) < 2e-3]
        else:
            cache[name] = body.samples()
    return cache[name]


def gap(a, A, b, B, move=None, cap=1.5):
    """signed gap between two bodies; move = function applied to the points of A (inverse applied to B's)"""
    pa, pb = samp(a, A), samp(b, B)
    fwd, back = move if move else (lambda x: x, lambda x: x)
    best = (cap, None)
    qa = fwd(pa)
    for q, other in ((qa, B), (pb, None)):
        if other is None:
            q = back(q); other = A
        m = ((q > other.lo - cap) & (q < other.hi + cap)).all(1)
        if not m.any():
            continue
        d = other.sd(q[m], cap)
        i = int(d.argmin())
        if d[i] < best[0]:
            pt = q[m][i] if other is B else fwd(q[m][i:i + 1])[0]
            best = (float(d[i]), pt)
    return best


def line(a, A, b, B, note=''):
    d, pt = gap(a, A, b, B)
    g = sum(x.split(' ')[0] in PRINTED or x in PRINTED for x in (a, b))
    grown = d - 0.15 * g
    at = '' if pt is None else ' at (%.1f, %.1f, %.1f)' % tuple(pt)
    print('  %-26s gap %6.3f   with 0.15 growth %6.3f%s %s' % (a + ' x ' + b, d, grown, at, note), flush=True)


if 'A' in RUN:
    print('A. Derived: bossZ %.2f ledgeZ %.2f seatZ %.2f hubTop %.2f splineTip %.2f drumLow %.2f doorTop %.2f servo top %.2f'
          % (bossZ, ledgeZ, seatZ, hubTop, splineTip, drumLow, doorTop, low + 22.7))

if 'B' in RUN:
    print('B. Points the .fs uses to find bodies (bodies of the V5 export holding each point)')
S = {k: Stl(v) for k, v in P.items()}
fair = [('fairlead %d' % (i + 1), Wrap(S[key('Fairlead 0%d' % (i + 1))])) for i in range(3)]
fair += [('gate %d' % (i + 1), Rot(gate, 120 * i)) for i in range(3)] + [('lock block %d' % (i + 1), Rot(block, 120 * i)) for i in range(3)]
new = [('drum', drum), ('horn', horn), ('servo', servo), ('cradle', cradle), ('shell', shell)]
others = [k for k in P if not any(s in k for s in ('Common shaft', 'Floor cradle', 'Motor env', 'Horn insert', 'unibody', 'Fairlead'))]


def shift(v):
    v = np.array(v, float)
    return lambda p: p + v, lambda p: p - v


if True:


    def holders(p):
        return [k for k, m in S.items() if m.inside(np.array([p], float))[0]]


    pts = [('shell', (8, 0, 1.25)), ('drum', (0, 5, 4.8)), ('cradle', (-24, 0, 5)), ('servo', (-5, 0, 25)), ('horn', (3, 0, 8.7)), ('below floor', (0, 0, -1.5))]
    for k in range(3):
        a = k * 2 * math.pi / 3
        for n, r, z in (('arm', 28, 25), ('pad', 29.5, 44.5), ('cord', 23, 5.8)):
            pts.append(('%s %d' % (n, k + 1), (r * math.cos(a), r * math.sin(a), z)))
    for n, p in pts:
        print('  %-12s (%.2f, %.2f, %.2f) ->' % ((n,) + tuple(p)), holders(p))
    print('  new-shape points: drum (0,5,4.8) inside new drum', drum.inside(np.array([[0, 5, 4.8001]]))[0],
          '; cradle (-24,0,5) inside new cradle', cradle.inside(np.array([[-24, 0, 5.0]]))[0],
          '; servo (-5,0,25)', servo.inside(np.array([[-5, 0, 25.0]]))[0], '; shell (8,0,1.25)', shell.inside(np.array([[8, 0, 1.2501]]))[0])

if 'C' in RUN:
    print('C. New and changed bodies, fit sample legs stowed')
    new = [('drum', drum), ('horn', horn), ('servo', servo), ('cradle', cradle), ('shell', shell)] + ([('bush', bush)] if BUSH else [])
    for i, (a, A) in enumerate(new):
        for b, B in new[i + 1:]:
            line(a, A, b, B)
    for a, A in new[:4]:
        for b, B in fair:
            line(a, A, b, B)
    others = [k for k in P if not any(s in k for s in ('Common shaft', 'Floor cradle', 'Motor env', 'Horn insert', 'unibody', 'Fairlead'))]
    for a, A in [n_ for n_ in new if n_[0] != 'shell']:     # the shell only loses a disc on the axis
        res = []
        for k in others:
            if 'Tendon' in k and a == 'drum':
                continue
            m = S[k]
            if np.any(m.lo > A.hi + 2) or np.any(m.hi < A.lo - 2):
                continue
            d, _ = gap(a, A, k, Wrap(m))
            if d < 2:
                res.append((round(d, 3), k))
        print('  %-7s other bodies within 2 mm:' % a, sorted(res), flush=True)

def rz(deg):
        a = math.radians(deg); c, s = math.cos(a), math.sin(a)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
        return lambda p: p @ R.T, lambda p: p @ R


if 'D' in RUN:
    print('D. Legs 0..135 deg in 3 deg steps (arm, sole, plug, magnet) against drum, horn, servo, cradle')
    moving = []
    for k in range(3):
        moving.append([n for n in P if n.startswith(('Arm 0%d' % (k + 1), 'TPU 85A - Sole 0%d' % (k + 1), 'Plug 0%d' % (k + 1), 'Magnet 0%d' % (k + 1)))])
        print('  leg %d bodies:' % (k + 1), moving[k])
    for a, A in new[:4]:
        best = (99, '')
        for k in range(3):
            for n in moving[k]:
                for ang in range(0, 136, 3):
                    t = swing(P[n], k, ang)
                    lo, hi = t.reshape(-1, 3).min(0), t.reshape(-1, 3).max(0)
                    box = float(np.linalg.norm(np.maximum(np.maximum(lo - A.hi, A.lo - hi), 0)))
                    if box >= min(best[0], 6):
                        best = min(best, (box, n + ' at %d (box bound)' % ang))
                        continue
                    m = Stl(t)
                    q = samp(a, A)
                    q = q[((q > lo - 6) & (q < hi + 6)).all(1)]
                    d = m.sd(q, 6.0).min() if len(q) else box
                    r = m.samples(A.lo - 6, A.hi + 6)
                    if len(r):
                        d = min(d, A.sd(r, 6.0).min())
                    best = min(best, (float(d), n + ' at %d' % ang))
        print('  %-7s least gap %.2f (%s)' % ((a,) + best), flush=True)


if 'E' in RUN:
    print('E. Drum and horn turned right round. Exact for a turned body: distance is taken in the (radius, height) plane')
    spin = np.concatenate([samp('drum', drum), samp('horn', horn)])
    tree = cKDTree(np.c_[np.hypot(spin[:, 0], spin[:, 1]), spin[:, 2]])
    fixed = [('cradle', samp('cradle', cradle)), ('shell', samp('shell', shell))] + [(n_, samp(n_, B)) for n_, B in fair] + ([('bush', samp('bush', bush))] if BUSH else [])
    for n_, q in fixed:
        d = tree.query(np.c_[np.hypot(q[:, 0], q[:, 1]), q[:, 2]])[0].min()
        if d < 9: print('  drum+horn x %-12s least %.2f' % (n_, d), flush=True)

if 'F' in RUN:
    print('F. Assembly. Drum+horn (stowed angle) carried in under the glued cradle, servo out')
    blockers = [('cradle', cradle), ('shell', shell)] + fair + [(k, Wrap(S[k])) for k in others if 'Tendon' not in k]


    def path_check(offs, label):
        worst = (99, '', None)
        for o in offs:
            mv = shift(o)
            for a, A in (('drum', drum), ('horn', horn)):
                for b, B in blockers:
                    if np.any(B.lo > A.hi + np.array(o) + 2) or np.any(B.hi < A.lo + np.array(o) - 2):
                        continue
                    d = gap(a, A, b, B, mv, cap=2.0)[0]
                    if d < worst[0]:
                        worst = (d, a + ' x ' + b, tuple(float(round(v, 2)) for v in o))
        print('  %-28s least gap %.2f %s at offset %s' % ((label,) + worst), flush=True)


    # carried with its lowest point 0.3 to 0.5 above the floor
    dz = (2.5 + (0.3 if BUSH else 0.5)) - drumLow
    path_check([(4, 17, z) for z in np.arange(60, dz, -2.0)] + [(4, 17, dz)], 'lowering at (4,17)')
    path_check([(4 * (1 - s), 17 * (1 - s), dz) for s in np.linspace(0, 1, 26)], 'straight slide to the axis')
    path_check([(0, 0, z) for z in np.linspace(dz, 0, 5)], 'lift onto the axis')
if 'G' in RUN:
    print('G. Servo lowered from above into the cradle with the drum and horn in place')
    for b, B in (('cradle', cradle), ('horn', horn), ('drum', drum)):
        worst = (99, 0)
        for z in list(np.arange(30, 3, -2.0)) + list(np.arange(3, -0.01, -0.25)):
            d = gap('servo', servo, b, B, shift((0, 0, z)), cap=2.0)[0]
            worst = min(worst, (d, round(float(z), 2)))
        print('  servo x %-7s least gap %.3f at lift %.2f' % ((b,) + worst), flush=True)

if 'H' in RUN:
    print('H. Screw, driver and lead saddle (saddle and wire stubs from AstrosV5Route.fs, positive end)')
    screw = Cyl(2.0, seatZ - 1.6, seatZ) | Cyl(1.0, seatZ, seatZ + 6)
    driver = Cyl(2.0, -20, seatZ - 1.6)
    saddle = Cyl(2.7, 38.4, 41.4, 2, 0) | Box((-0.7, -3.6, 41.2), (19.8, 3.6, 43.2))
    for a, A, b, B in (('screw head+shank', screw, 'shell', shell), ('driver d4', driver, 'shell', shell),
                       ('saddle', saddle, 'servo', servo), ('saddle', saddle, 'cradle', cradle)):
        line(a, A, b, B)
    for x in (mid - holeSpan / 2, mid + holeSpan / 2):
        head = Cyl(2.0, ledgeZ + 2.5, 60, x, 0)
        print('  ear screw at x %.1f: column to Z60 vs saddle gap %.2f, vs servo %.2f, vs cradle %.2f'
              % (x, gap('col%d' % x, head, 'saddle', saddle)[0], gap('col%d' % x, head, 'servo', servo)[0], gap('col%d' % x, head, 'cradle', cradle)[0]))

if 'I' in RUN:
    print('I. Drum material near the axis (for the screw seat)')
    th = np.linspace(0, 2 * np.pi, 180)
    for r in (1.35, 2.1, 2.5, 3.2):
        print('  STL drum solid fraction on r%.2f:' % r, ['z%.1f %.2f' % (z, stl_drum.inside(np.c_[r * np.cos(th), r * np.sin(th), np.full(180, z)]).mean()) for z in (4.4, 5.8, 7.2)])
    for r in (3.0, 3.6, 4.5):
        print('  drum above face on r%.1f z8.5: %.2f' % (r, stl_drum.inside(np.c_[r * np.cos(th), r * np.sin(th), np.full(180, 8.5)]).mean()))
