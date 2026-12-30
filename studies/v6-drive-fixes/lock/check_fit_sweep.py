"""Part 2 of check_fit.py: rebuild the new parts from the .fs defaults and sweep the legs 0..135."""
import sys, math
sys.dont_write_bytecode = True
import numpy as np
from check_fit import P, M, spot, local, inside

# ---- defaults copied from AstrosLockPin.fs ----
PX, PZ, HX, HZ, ARM, CHF, CHB, EDGE, FLOOR = 26, 12.5, 28, 10.5, -3, -3.3, -6, 24.5, 2.5
pin, pinL, guide, socket, depth, lead, room, web, bweb, bW = 2, 10, 2.1, 2.3, 4.5, .3, 2.4, 1.35, 1.15, 2.1
rod, entry, coil, wire, early = 1.3, 2.2, 1.85, .15, 1.5
x0 = PX-guide/2-web; top = PZ+guide/2+web; rear = ARM-pinL; deep = rear-room
turn = math.radians(135-early); dx, dz = PX-HX, PZ-HZ
sx = HX+dx*math.cos(turn)-dz*math.sin(turn); sz = HZ+dx*math.sin(turn)+dz*math.cos(turn)
reach = math.hypot(dx, dz)
print('derived: x0 %.2f top %.2f rear %.2f deep %.2f socket (%.3f, %.3f) reach %.3f wall outside hole %.3f held %.2f' % (
    x0, top, rear, deep, sx, sz, reach, 32-math.hypot(PX+guide/2, deep), CHF-(rear+depth)))

def ycyl(x, z, y0, y1, r, k=0): return M.cyl(spot(k, (x, y0, z)), spot(k, (x, y1, z)), r, 64)

def prism_xz(poly, y0, y1):
    """convex-or-star polygon in x,z extruded along y (fan from centroid)"""
    poly = np.array(poly); n = len(poly); c = poly.mean(0); out = []
    V = lambda p, y: [p[0], y, p[1]]
    for i in range(n):
        a, b = poly[i], poly[(i+1) % n]
        out += [[V(a, y0), V(b, y0), V(b, y1)], [V(a, y0), V(b, y1), V(a, y1)],
                [V(c, y0), V(b, y0), V(a, y0)], [V(c, y1), V(a, y1), V(b, y1)]]
    return np.array(out, float)

def block_mesh(k):
    """block trimmed to R31, as a polygon in x,y extruded in z"""
    pts = [(x0, CHB)]
    ys = np.linspace(CHB, -19.5, 40)
    for y in ys: pts.append((min(31, math.sqrt(31**2-y*y)), y))
    pts.append((x0, -19.5))
    t = prism_xz(pts, FLOOR-.1, top)          # built as (x, extr, y)
    t = t[..., [0, 2, 1]]
    return t @ M.rotz(120*k).T
def pad_mesh(k): return M.box((x0, CHB-.05, FLOOR-.1), (EDGE+.1, CHF, top)) @ M.rotz(120*k).T

# lump = circle(socket, r) minus circle(hinge, 2.2)
r = socket/2+bweb
a = np.linspace(0, 2*math.pi, 720, endpoint=False)
circ = np.c_[sx+r*np.cos(a), sz+r*np.sin(a)]
keep = np.hypot(circ[:, 0]-HX, circ[:, 1]-HZ) >= 2.2
start = next(i for i in range(720) if keep[i] and not keep[i-1])
outer = np.roll(circ, -start, 0)[:keep.sum()]
th0 = math.atan2(outer[-1, 1]-HZ, outer[-1, 0]-HX); th1 = math.atan2(outer[0, 1]-HZ, outer[0, 0]-HX)
d = (th1-th0+math.pi) % (2*math.pi)-math.pi
inner = [(HX+2.2*math.cos(th0+d*f), HZ+2.2*math.sin(th0+d*f)) for f in np.linspace(.02, .98, 60)]
poly = np.r_[outer, inner]
# crescent: triangulate as quads between the two arcs
o = outer[::6]; i_ = np.array(inner[::-1]);
def resample(c, n):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    return np.c_[[np.interp(np.linspace(0, s[-1], n), s, c[:, j]) for j in (0, 1)]].T
O, I = resample(outer, 120), resample(i_, 120)
def crescent(y0, y1):
    out = []
    V = lambda p, y: [p[0], y, p[1]]
    for j in range(119):
        for y in (y0, y1):
            out += [[V(O[j], y), V(O[j+1], y), V(I[j+1], y)], [V(O[j], y), V(I[j+1], y), V(I[j], y)]]
        for c in (O, I):
            out += [[V(c[j], y0), V(c[j+1], y0), V(c[j+1], y1)], [V(c[j], y0), V(c[j+1], y1), V(c[j], y1)]]
    for j in (0, 119):
        out += [[V(O[j], y0), V(I[j], y0), V(I[j], y1)], [V(O[j], y0), V(I[j], y1), V(O[j], y1)]]
    return np.array(out, float)
lump = crescent(ARM, ARM+bW)

def in_lump(q):
    return (q[:, 1] >= ARM) & (q[:, 1] <= ARM+bW) & (np.hypot(q[:, 0]-sx, q[:, 2]-sz) <= r) & (np.hypot(q[:, 0]-HX, q[:, 2]-HZ) >= 2.2)
def in_holes(q):
    rr = np.hypot(q[:, 0]-sx, q[:, 2]-sz); y = q[:, 1]
    s = (y >= ARM-.1) & (y <= ARM+depth) & (rr < socket/2)
    rd = (y >= ARM+depth-.1) & (y <= 3.1) & (rr < rod/2)
    mr = socket/2+lead+.1+(y-(ARM-.1))*(-1)          # 45 deg cone
    mo = (y >= ARM-.1) & (y <= ARM+lead) & (rr < mr)
    return s | rd | mo
def in_fill(q):
    A = (np.abs(q[:, 1]) <= 3) & (np.hypot(q[:, 0]-HX, q[:, 2]-(HZ-2.8284)) <= 1.12)
    B = (q[:, 1] >= -.25) & (q[:, 1] <= 3) & (np.hypot(q[:, 0]-PX, q[:, 2]-PZ) <= 1.12)
    return A | B
arm0 = local(0, P['Arm 01'])
def in_arm(q):   # q in folded leg frame
    s = in_lump(q) | in_fill(q)
    idx = np.where(~s)[0]
    if len(idx): s[idx] = inside(q[idx], arm0)
    return s & ~in_holes(q)
def unswing(p, th):   # world-local point of an opened leg back to folded coordinates
    c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
    ddx, ddz = p[:, 0]-HX, p[:, 2]-HZ
    q = p.copy(); q[:, 0] = HX+ddx*c-ddz*s; q[:, 2] = HZ+ddx*s+ddz*c
    return q

def grid(lo, hi, h):
    ax = [np.arange(lo[i]+h/2, hi[i], h) for i in range(3)]
    return np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)

print('--- arm rework ---')
g = grid((24.5, -3, 6), (31.5, 3, 15), .15)
ina = inside(g, arm0)
mag = inside(g, local(0, P['Magnet 01 B'])); plg = inside(g, local(0, P['Plug 01 A · nonmagnetic']))
fill = in_fill(g)
print('fill volume %.1f mm3; outside arm mesh %.2f mm3; of that outside old magnet/plug bodies %.2f mm3' % (
    fill.sum()*.15**3, (fill & ~ina).sum()*.15**3, (fill & ~ina & ~mag & ~plg).sum()*.15**3))
left = (mag | plg) & ~fill & ~ina
print('old pocket volume not covered by fill: %.2f mm3' % (left.sum()*.15**3))
lm = in_lump(g)
print('lump %.1f mm3, shared with arm %.1f mm3, new %.1f mm3' % (lm.sum()*.15**3, (lm & ina).sum()*.15**3, (lm & ~ina).sum()*.15**3))
# hinge bore radius
for yy in (-2.9, 0.0):
    rs = [rr for rr in np.arange(.5, 2.0, .01) if inside(np.c_[HX+rr*np.cos(a[::45]), np.full(16, yy), HZ+rr*np.sin(a[::45])], arm0).all()]
    print('hinge bore radius at y=%.1f about %.2f' % (yy, rs[0] if rs else -1))
print('web socket to hinge axis %.3f, mouth to hinge axis %.3f' % (reach-socket/2, reach-socket/2-lead))

print('--- pin face support: share of the 2 mm pin end over solid arm (y=-2.95 and -2.6) ---')
ring = np.array([(rr*math.cos(t), rr*math.sin(t)) for rr in (0, .35, .65, .9, .98) for t in np.linspace(0, 2*math.pi, 24, endpoint=False)])
for yy in (-2.95, -2.6):
    rows = []
    for th in np.arange(0, 135.01, 2.5):
        p = np.c_[PX+ring[:, 0], np.full(len(ring), yy), PZ+ring[:, 1]]
        f = in_arm(unswing(p, th)).mean(); rows.append((th, f))
    print('y', yy, ' '.join('%g:%.2f' % (t, f) for t, f in rows if f < .999) or 'fully supported')

print('--- static: new shell parts and loose parts against every STL body kept (grid 0.25) ---')
removed = ('Lock plunger', 'Pin seat', 'Pin capture', 'Magnet', 'Plug', 'Surface')
kept = {n: t for n, t in P.items() if not n.startswith(removed)}
for k in range(3):
    bg = grid((x0, -19.5, FLOOR), (31, CHB, top), .25)
    bg = bg[np.hypot(bg[:, 0], bg[:, 1]) <= 31]
    pg = grid((x0, CHB, FLOOR), (EDGE+.1, CHF, top), .2)
    pn = grid((PX-1, -13, PZ-1), (PX+1, -3, PZ+1), .2); pn = pn[np.hypot(pn[:, 0]-PX, pn[:, 2]-PZ) <= 1]
    for title, q in (('block', bg), ('pad', pg), ('pin+spring', np.r_[pn, pn-[0, 2.4, 0]])):
        w = spot(k, q)
        for n, t in kept.items():
            if n == 'Astros unibody' and title != 'pin+spring': continue
            if n.startswith('Arm') and title == 'pin+spring': continue
            c = inside(w, t).sum()
            if c: print('  leg %d %s overlaps %s: %d points' % (k+1, title, n, c))
print('static done')

def D(a_, b_):
    return M.distance(a_, b_, 30.)[0]
print('--- clearances from exact mesh distance (mm), legs swept 0..135 step 2.5, all three legs ---')
shell = M.Mesh(P['Astros unibody'])
res = {}
def note(key, v, th, k):
    if key not in res or v < res[key][0]: res[key] = (v, th, k+1)
arms = [M.Mesh(P['Arm 0%d' % (k+1)]) for k in range(3)]
lumps = [M.Mesh(lump @ M.rotz(120*k).T) for k in range(3)]
soles = [M.Mesh(P['TPU 85A - Sole 0%d' % (k+1)]) for k in range(3)]
blocks = [M.Mesh(block_mesh(k)) for k in range(3)]
pads = [M.Mesh(pad_mesh(k)) for k in range(3)]
springs = [M.Mesh(ycyl(PX, PZ, deep, rear, coil/2, k)) for k in range(3)]
pins_in = [M.Mesh(ycyl(PX, PZ, rear, ARM, pin/2, k)) for k in range(3)]
others = {n: M.Mesh(P[n]) for n in kept if n.startswith(('Common', 'Floor', 'Motor', 'Horn', 'Fairlead'))}
hp = [M.Mesh(P['Pin 0%d' % (k+1)]) for k in range(3)]
tend = [M.Mesh(P['Tendon folded 0%d' % (k+1)]) for k in range(3)]
for th in np.arange(0, 135.01, 2.5):
    for k in range(3):
        T = M.swingT(k, th)
        A, L, S = arms[k].at(T), lumps[k].at(T), soles[k].at(T)
        for m in range(3):
            same = 'own' if m == k else 'other leg'
            for tl, part in (('arm', A), ('lump', L), ('sole', S)):
                note('%s x %s block' % (tl, same), D(part, blocks[m]), th, k)
                note('%s x %s pad' % (tl, same), D(part, pads[m]), th, k)
                note('%s x %s spring' % (tl, same), D(part, springs[m]), th, k)
                if m != k: note('%s x other pin' % tl, D(part, pins_in[m]), th, k)
        note('arm x shell, to 132.5', D(A, shell), th, k) if th <= 132.5 else note('arm x shell, 135', D(A, shell), th, k)
        note('lump x shell', D(L, shell), th, k)
        for n, o_ in others.items():
            note('lump x %s' % n, D(L, o_), th, k)
        note('lump x own hinge pin', D(L, hp[k]), th, k)
        if th == 0: note('lump x folded tendon (0 deg)', D(L, tend[k]), th, k)
for key, v in sorted(res.items(), key=lambda kv: kv[1][0]):
    if v[0] < 6: print('  %-48s %.3f at %g deg leg %d' % (key, v[0], v[1], v[2]))

print('--- static distances ---')
for k in range(3):
    for n, o_ in list(others.items())+[('hinge pin %d' % (j+1), hp[j]) for j in range(3)]:
        v = min(D(blocks[k], o_), D(pads[k], o_))
        if v < 3: print('  block/pad %d x %s: %.3f' % (k+1, n, v))
    for m in range(3):
        if m != k and D(blocks[k], blocks[m]) < 3: print('  block %d x block %d' % (k+1, m+1), D(blocks[k], blocks[m]))

print('--- containment check: pushed-back pin / block corner inside arm at any angle ---')
pn = grid((PX-1, -13, PZ-1), (PX+1, -3.01, PZ+1), .25); pn = pn[np.hypot(pn[:, 0]-PX, pn[:, 2]-PZ) <= 1]
pn = pn[pn[:, 1] > -3.2]
bad = [th for th in np.arange(0, 135.01, 2.5) if in_arm(unswing(pn, th)).any()]
print('pin tip inside arm at', bad or 'none')

print('--- dropped pin y -8.5..1.5 against the reworked arm, angle window ---')
def pin_pts(rad, y0=-2.99, y1=1.49):
    t = np.linspace(0, 2*math.pi, 90, endpoint=False); ys = np.linspace(y0, y1, 30)
    return np.array([(PX+rad*math.cos(u), y, PZ+rad*math.sin(u)) for y in ys for u in t])
for label, rad in (('nominal r1.00', 1.0), ('socket printed 0.15 small (effective pin r1.15)', 1.149)):
    ok = [th for th in np.arange(125, 141.01, .25) if not in_arm(unswing(pin_pts(rad), th)).any()]
    print(' ', label, 'fits for angles', (ok[0], ok[-1]) if ok else 'none')

print('--- blind hole wall, entry hole and rod path ---')
sh = local(0, P['Astros unibody'])
for k in range(3):
    s = local(k, P['Astros unibody'])
    def solid_shell(q):
        o_ = inside(q, s)
        o_ |= (q[:, 0] >= x0) & (q[:, 0] <= 31) & (q[:, 1] >= -19.5) & (q[:, 1] <= CHB) & (q[:, 2] >= FLOOR-.1) & (q[:, 2] <= top) & (np.hypot(q[:, 0], q[:, 1]) <= 31)
        o_ |= (q[:, 0] >= x0) & (q[:, 0] <= EDGE+.1) & (q[:, 1] >= CHB-.05) & (q[:, 1] <= CHF) & (q[:, 2] >= FLOOR-.1) & (q[:, 2] <= top)
        return o_
    t = np.linspace(0, 2*math.pi, 72, endpoint=False)
    for extra in (.3, .6, .85):
        rr = guide/2+extra
        q = np.array([(PX+rr*math.cos(u), y, PZ+rr*math.sin(u)) for y in np.arange(deep, CHF-.05, .25) for u in t])
        miss = q[~solid_shell(q)]
        print('  leg %d: %.2f mm wall round blind hole, missing points %d %s' % (k+1, extra, len(miss), '' if not len(miss) else (miss.min(0).round(2), miss.max(0).round(2))))
    q = np.array([(PX+rr*math.cos(u), y, PZ+rr*math.sin(u)) for rr in (0, .9, 1.8) for y in np.arange(3.35, 5.96, .25) for u in t])
    print('  leg %d far cheek solid round entry hole (r to 1.8): %.3f' % (k+1, inside(q, s).mean()))
    line = np.array([(PX+rr*math.cos(u), y, PZ+rr*math.sin(u)) for rr in (0, .5) for y in np.arange(3.0, 21, .2) for u in t[::6]])
    for n, tri in P.items():
        if n.startswith(removed) or n == 'Astros unibody' or n.startswith('Arm'): continue
        c = inside(spot(k, line), tri).sum()
        if c: print('  leg %d rod path hits %s' % (k+1, n))
    for m in range(3):
        w = local(m, spot(k, line))
        inb = (w[:, 0] >= x0) & (w[:, 0] <= 31) & (w[:, 1] >= -19.5) & (w[:, 1] <= CHB) & (w[:, 2] <= top) & (np.hypot(w[:, 0], w[:, 1]) <= 31)
        if inb.any(): print('  leg %d entry/rod path crosses block of leg %d' % (k+1, m+1))
print('done')
