"""Buildability sums for the base shapes: leg sweep, mass, centre of mass, tilt, strength. mm, N, g.
Needs numpy only. Reads shapes.json (never writes it) and the V5 routing STL export.
Run: python buildability.py [path to 'Astros V5 routing.zip']"""
import io, json, math, sys, zipfile
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
arc = Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent/'Astros - SG90 recovery'/'exports'/'Astros V5 routing.zip'
PETG, PLA = 1.27, 1.24
R, RI, FLOOR = 32.0, 30.2, 2.5
HX, HZ = 28.0, 10.5            # hinge
M0, CG0 = 283.24, 55.0         # mass.log vehicle estimate; CoM height is ASSUMED in the earlier studies

# ---------- meshes ----------
def stl(b):
    n = int.from_bytes(b[80:84], 'little')
    d = np.frombuffer(b, dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), offset=84, count=n)
    return d['v'].reshape(-1, 3, 3).astype(float)
with zipfile.ZipFile(arc) as z:
    parts = {Path(k).stem.split('gear - ')[-1]: stl(z.read(k)) for k in z.namelist() if k.endswith('.stl')}

def sample(tri, h=0.2):
    """points on every triangle no more than about h apart"""
    out = []
    for t in tri:
        L = max(np.linalg.norm(t[i]-t[i-1]) for i in range(3))
        n = max(1, math.ceil(L/h))
        i, j = np.meshgrid(np.arange(n+1), np.arange(n+1), indexing='ij')
        ok = i+j <= n
        a, b = i[ok]/n, j[ok]/n
        out.append(t[0]+a[:, None]*(t[1]-t[0])+b[:, None]*(t[2]-t[0]))
    return np.unique(np.vstack(out).round(3), axis=0)

leg = sample(np.vstack([parts[k] for k in parts if k.startswith(('Arm 01', 'TPU 85A - Sole 01'))]))
print('leg 01 sample points', len(leg), 'bounds', leg.min(0).round(3), leg.max(0).round(3))

def swing(p, deg):
    t = math.radians(deg); dx, dz = p[:, 0]-HX, p[:, 2]-HZ
    return np.c_[HX+dx*math.cos(t)+dz*math.sin(t), p[:, 1], HZ-dx*math.sin(t)+dz*math.cos(t)]
def gap(p, zlo, zhi=0., rad=R):
    """distance from points to a FILLED disc r<=rad, zlo..zhi, so it covers every shape inside that disc"""
    r = np.hypot(p[:, 0], p[:, 1])
    return np.hypot(np.maximum(r-rad, 0), np.maximum(np.maximum(zlo-p[:, 2], p[:, 2]-zhi), 0)).min()

print('\nLEG SWEEP against a filled disc r<=32, Z-4..0 (covers every skirt, dish, cone, groove, rib)')
g = [(gap(swing(leg, a), -4), a) for a in np.arange(0, 135.01, .5)]
print('  smallest gap %.2f mm at %.1f deg' % min(g))
q = swing(leg, 135)
foot = q[q[:, 2] < q[:, 2].min()+.02]
plane = q[:, 2].min(); fr = foot[:, 0].mean()
print('  at 135: gap to rim corner (32,-4) %.2f mm; to floor edge (32,0) %.2f mm' % (gap(q, -4, -4), gap(q, 0, 0)))
print('  sole plane Z %.3f, foot centre radius %.2f' % (plane, fr))
for a in np.arange(135, 175, .25):
    if gap(swing(leg, a), -4, -.5) < .1:
        print('  leg would have to over-rotate to %.2f deg to touch a 4 mm rim' % a); break

print('\nHEIGHTS of things that stand on or near the floor (lowest Z)')
for k, v in sorted(parts.items(), key=lambda s: s[1][..., 2].min()):
    lo = v[..., 2].min()
    if lo < 10 and 'Surface' not in k and not k.endswith(('02', '03', '02 B', '03 B')): print('  %-42s %.2f to %.2f' % (k, lo, v[..., 2].max()))
u = parts['Astros unibody']
n = np.cross(u[:, 1]-u[:, 0], u[:, 2]-u[:, 0])
flat = (abs(u[..., 2]) < 1e-3).all(1)
print('  unibody underside area at Z0 %.1f of %.1f mm2 (equal means no holes)' % (np.linalg.norm(n[flat], axis=1).sum()/2, math.pi*R*R))

# ---------- shapes ----------
r = np.linspace(0, R, 320001); rm = (r[1:]+r[:-1])/2; dr = r[1]-r[0]
def surf(s):
    if 'profile' in s:
        p = np.array(s['profile'], float); z = np.zeros_like(rm)
        for (a, za), (b, zb) in zip(p[:-1], p[1:]):
            if b > a:
                m = (rm >= a) & (rm < b); z[m] = za+(zb-za)*(rm[m]-a)/(b-a)
        return z
    if 'arc_edge_radius' in s:
        f = s['arc_edge_radius']; return np.where(rm > R-f, f-np.sqrt(np.maximum(f*f-(rm-R+f)**2, 0)), 0)
    if 'spherical_dish_depth' in s:
        d = s['spherical_dish_depth']; S = (R*R+d*d)/(2*d); return s.get('rim_z', -d)+d-S+np.sqrt(S*S-rm*rm)
def below(z):
    """volume and first moment of stock added between Z0 and the surface where it is below Z0"""
    z = np.minimum(z, 0)
    return (2*math.pi*rm*-z).sum()*dr, (2*math.pi*rm*-z*z/2).sum()*dr
strips = 3*2*RI*1.6-3*1.6**2/math.sin(math.pi/3)+1.6**2*math.sqrt(3)/2    # union area of 3 crossing diametral strips
print('\nMASS (solid print) and CoM shift, vehicle %.1f g with CoM ASSUMED at Z%.0f' % (M0, CG0))
S = {s['id']: s for s in json.loads((here/'shapes.json').read_text('utf8'))['shapes']}
for i, s in S.items():
    b = S[s['base']] if 'base' in s else s
    z = surf(b); v, m = below(z); note = ''
    if 'ribs' in s: v += strips*4; m += strips*4*-2
    if 'notches' in s:
        k = s['notches']; f = k['count']*2*math.asin(k['width']/2/((R+RI)/2))/(2*math.pi); v *= 1-f; m *= 1-f; note = 'rim removed %.1f%%, tab length %.1f mm' % (100*f, 2*math.pi*31.1*(1-f)/k['count'])
    up = z > 0
    if 'arc_edge_radius' in s:
        # stock lost from the present floor and wall, interior void excluded; then local thickness
        cut = np.where(rm > RI, z, np.minimum(z, FLOOR)); v = -(2*math.pi*rm*cut).sum()*dr; m = (2*math.pi*rm*cut*-cut/2).sum()*dr
        f = s['arc_edge_radius']
        note = 'thickness at inside corner %.2f mm; surface at r31.5 is Z%.2f (stop spans Z2.5-4.71)' % (f-math.hypot(RI-R+f, FLOOR-f), f-math.sqrt(f*f-(31.5-R+f)**2))
    elif up.any(): note = 'floor underside up to Z%.1f, inside face Z%.1f; mass is the part below Z0 only' % (z.max(), z.max()+FLOOR)
    c = m/v if v else 0; w = v*PETG/1000
    print('  %-3s %7.0f mm3  PETG %6.2f g  PLA %6.2f g  centroid Z%5.2f  CoM %+5.2f mm  total %.1f g  height %.1f  %s'
          % (i, v, w, v*PLA/1000, c, w*(c-CG0)/(M0+w), M0+w, 111-min(0, z.min()), note))

print('\nCUP VOLUME that can hold mud or water (ml = g of water)')
for i, d in [('C3', 4), ('C4', 8)]: print('  %s %.1f' % (i, math.pi*RI**2*d/1000))
for i in ('C1', 'C2'): print('  %s %.1f' % (i, (math.pi*R*R*4-below(surf(S[i]))[0])/1000))

print('\nGROUND CLEARANCE and one leg folded')
for d in (0, 3.7, 4):
    h = -d-plane; t = math.degrees(math.atan(h/(R+fr/2)))
    print('  rim at Z-%.1f: %.2f mm flat clearance; one leg folded, rim lands at %.1f deg tilt' % (d, h, t))
share = (fr/2)/(R+fr/2)
print('  static share on the rim with one leg folded %.0f%%' % (100*share))

print('\nSTRENGTH, 1.8 x 4 mm skirt, 0.30 kg, 20 g')
F = .3*9.80665*20
for name, P in (('full load at one point', F), ('share with two feet', F*share)):
    A = 10*1.8; b = 10+2*4                       # 10 mm contact, 45 deg load spread
    print('  %-24s %.0f N: crush %.1f MPa; sideways bending at the root %.0f MPa' % (name, P, P/A, P*4/(b*1.8**2/6)))
for v in (10, 12.5):
    print('  %.1f m/s touchdown: %.0f J; mean deceleration over 15 mm %.0f g, over 50 mm %.0f g' %
          (v, .15*v*v, v*v/2/.015/9.80665, v*v/2/.05/9.80665))

print('\nRECOMMENDED PARTS, 3.6 mm tall + 0.1 mm glue (height 114.7)')
H = 3.6; Rs = (R*R+H*H)/(2*H); a = 12.
drop = lambda x: Rs-math.sqrt(Rs*Rs-x*x)
m = rm > a; z = np.where(m, -(Rs-np.sqrt(Rs*Rs-rm*rm)), 0); v, mo = below(z); w = v*PETG/1000
print('  dish ring: sphere R %.3f, edge at r12 %.3f thick, %.0f mm3, PETG %.2f g, PLA %.2f g, CoM %+.2f, bond %.0f mm2' % (Rs, drop(a), v, w, v*PLA/1000, w*(mo/v-CG0)/(M0+w), math.pi*(R*R-a*a)))
A = math.pi*(R*R-RI*RI)
for n, area in (('plain ring', A), ('ring with six ribs', A+strips)):
    w = area*H*PETG/1000; print('  %s: %.0f mm3, PETG %.2f g, PLA %.2f g, CoM %+.2f, bond %.0f mm2' % (n, area*H, w, area*H*PLA/1000, w*(-H/2-CG0)/(M0+w), area))
