"""Fit checks for the proposed fixes, plus hinge axle, drum and lock pin geometry. V5 routing STL. mm."""
from mesh import *
P = load(); e = .013; f = lambda q: [(round(float(a), 2), round(float(b), 2)) for a, b in q]
U, A, AX = P['Astros unibody'], P['Arm 01'], P['Pin 01']; S = Mesh(U)
C = P['SG90 - Common shaft · three outputs']; H = P['SG90 - Horn insert · fit sample']
print('1. HINGE AXLE radius along y:', [(y, f(runs([28, y, 10.5], [0, .3, 1], 3, AX))) for y in (-5.5, -4.5, -2, 0, 2, 2.8, 4.5)])
print('   sleeve radius at y0', f(runs([28, 0, 10.5], [0, .001, 1], 3, P['Torsion spring - A'])), ' arm bore at y0, y2.8:', [f(runs([28, y, 10.5], [-.3, .001, 1], 5, A)) for y in (0.05, 2.8)], ' cheek bore y-4.5, 4.5:', [f(runs([28, y, 10.5], [-.3, 0, 1], 5, U)) for y in (-4.5, 4.5)])
print('\n2. DRUM  z runs at r3,45deg', f(runs([2.1, 2.1, 0], [0, 0, 1], 12, C)), ' r6', f(runs([4.2, 4.3, 0], [0, 0, 1], 12, C)), ' horn insert on axis', f(runs([e, e, 0], [0, 0, 1], 12, H)), 'at r1.6', f(runs([1.6, e, 0], [0, 0, 1], 12, H)), 'at r3', f(runs([3, e, 0], [0, 0, 1], 12, H)))
print('   centre bore radius', [(z, f(runs([0, 0, z], [1, .37, 0], 9, C))) for z in (4.5, 5.8, 7.2, 7.6)])
print('   motor envelope lowest Z', P['SG90 - Motor envelope · 33 × 13 × 28'][..., 2].min(), 'horn top', H[..., 2].max(), 'floor under drum: 2.5; drum bottom', C[..., 2].min())
D = Mesh(C); pin = Mesh(cyl([0, 0, 0], [0, 0, 7.2], 1.25)); print('   Ø2.5 pin Z0-7.2 to present drum bore: %.3f (bore r1.25 so it touches; open to Ø2.6-2.8)' % distance(pin, D)[0])
print('\n3. ANCHOR SPRING pockets in the drum. Line runs from R4 (55 deg ahead) to the rim at R7.5, z5.8')
def line(k):
    a, b = math.radians(65+120*k), math.radians(120+120*k); return np.array([4*math.cos(b), 4*math.sin(b), 5.8]), np.array([7.5*math.cos(a), 7.5*math.sin(a), 5.8])
h, p = line(0); u = (p-h)/np.linalg.norm(p-h); print('   anchor-to-rim length %.2f, line passes %.2f from the shaft axis' % (np.linalg.norm(p-h), abs(np.cross(h, u)[2])))
print('   Ø2.6 bore walls: above/below %.2f / %.2f (drum plate Z4.2-7.4)' % (7.4-7.1, 4.5-4.2))
for r, name in ((1.3, 'Ø2.6'),):
    for s0 in (-1.5, -1., -.5, 0., .5, 1.):
        s1 = s0+4.0; ends = [np.hypot(*((h+s1*u)[:2]+sg*r*np.array([-u[1], u[0]]))) for sg in (1, -1)]
        m = [Mesh(cyl(line(k)[0]+s0*(line(k)[1]-line(k)[0])/np.linalg.norm(p-h), line(k)[0]+s1*(line(k)[1]-line(k)[0])/np.linalg.norm(p-h), r)) for k in range(3)]
        print('   pocket from %+.1f to %+.1f along the line: outer corner radius %.2f (plate R7.3), to next pocket %.2f, to Ø2.8 centre bore %.2f' % (s0, s1, max(ends), distance(m[0], m[1])[0], distance(m[0], Mesh(cyl([0, 0, 0], [0, 0, 10], 1.4)))[0]))
print('\n4. LOCK PIN CUP proposal: cup back to y-10.9, pocket back y-10.2')
wall = Mesh(split(U, 5.))
for y in (-10.3, -10.5, -10.6, -10.9):
    cup = Mesh(cyl([26, y, 12.5], [26, -6.6, 12.5], 2.25)); d, at = distance(cup, S); print('   Ø4.5 cup to y%.1f: gap to shell %.3f at %s ; corner radius %.2f, bore 30.20' % (y, d, None if at is None else at.round(2), math.hypot(28.25, y)))
for r in (1.9, 2.0): print('   rear part turned down to Ø%.1f: corner radius at y-10.9 %.2f' % (2*r, math.hypot(26+r, 10.9)))
k1 = [Mesh(cyl([26, -10.9, 12.5], [26, -10.2, 12.5], 2.25)@rotz(120*k).T) for k in range(3)]
rest = {n: Mesh(v) for n, v in P.items() if n.startswith(('SG90', 'Fairlead', 'Arm', 'TPU', 'Tendon'))}
print('   longer cup to other parts:', sorted([(round(distance(m, v, 20)[0], 2), n) for m in k1 for n, v in rest.items()])[:3])
print('   and to swinging legs 0-135:', round(min(distance(L.at(swingT(j, a)), m, 30)[0] for m in k1 for j, L in enumerate([rest['Arm 01'], rest['Arm 02'], rest['Arm 03']]) for a in range(136)), 2))
hd = P['Lock plunger 01']; print('   pin y range', hd[..., 1].min().round(3), hd[..., 1].max().round(3), 'head radius', round(np.hypot(hd[..., 0]-26, hd[..., 2]-12.5).max(), 3), ' spring OD 2.65 in pocket Ø3.44; reset hole Ø1.76, so small coil must be over Ø1.8')
print('   pocket y runs beside the pin (x27.2)', f([(a-12, b-12) for a, b in runs([27.25, -12, 12.5+e], [0, 1, 0], 10, P['Pin capture 01'])]))
print('\n5. PIN TIP TRACK: first arm surface met from y-3.6 at pin centre and +-0.7 round it, every deg. Depth below the y-3 face')
def depth(x, z, deg):                                  # world point -> unswung arm
    a = math.radians(-deg); dx, dz = x-28, z-10.5; X, Z = 28+dx*math.cos(a)+dz*math.sin(a), 10.5-dx*math.sin(a)+dz*math.cos(a)
    q = runs([X, -3.6, Z], [0, 1, 0], 7, A); return round(q[0][0]-.6, 2) if q else 9.
prev = None
for a in range(0, 136):
    v = [depth(26+dx, 12.5+dz, a) for dx, dz in ((e, e), (.7, 0), (-.7, 0), (0, .7), (0, -.7))]
    if v != prev: print('   %3d deg' % a, v); prev = v
print('\n6. STOW DETENT at Z42')
for z in (40, 41, 42, 43, 45): print('   z%d arm x at y0/2.9 %s %s  pad %s' % (z, f([(a+20, b+20) for a, b in runs([20, e, z+e], [1, 0, 0], 20, A)]), f([(a+20, b+20) for a, b in runs([20, 2.9, z+e], [1, 0, 0], 20, A)]), f([(a+20, b+20) for a, b in runs([20, 2.9, z+e], [1, 0, 0], 20, P['TPU 85A - Sole 01'])])))
print('   slot edge at z42, x30.9: y solid from', f([(a-6, b-6) for a, b in runs([30.9, -6, 42+e], [0, 1, 0], 12, U)]), ' slot top (z) at x31', f(runs([31, e, 30], [0, 0, 1], 25, U)), '+30')
L = [Mesh(np.concatenate([P[f'Arm 0{k+1}'], P[f'TPU 85A - Sole 0{k+1}']])) for k in range(3)]
for nm, bump in (('two side nibs on the slot edges, y3.4 to 2.8, x30.3-31.3, z41.5-42.5', [box([30.3, s*3.4, 41.5], [31.3, s*2.8, 42.5]) for s in (1, -1)]),
                 ('side nibs reaching only y2.9', [box([30.3, s*3.4, 41.5], [31.3, s*2.9, 42.5]) for s in (1, -1)]),
                 ('Ø2 x 1 magnet in a post behind the arm, x23.5-25.3, y+-1.5, z40.5-43.5', [box([23.5, -1.5, 40.5], [25.3, 1.5, 43.5])])):
    m = Mesh(np.concatenate(bump)); g = [(a, round(distance(L[0].at(swingT(0, a)), m, 40)[0], 2)) for a in (0, .5, 1, 2, 3, 4, 5, 6, 8, 10, 15, 30, 60, 100, 135)]; print('   ', nm, g)
post = Mesh(np.concatenate([box([23.5, -1.5, 40.5], [25.3, 1.5, 43.5])@rotz(120*k).T for k in range(3)]))
print('   magnet posts to servo envelope %.2f, to cradle %.2f' % (distance(post, Mesh(P['SG90 - Motor envelope · 33 × 13 × 28']))[0], distance(post, Mesh(P['SG90 - Floor cradle · PA6-GF']))[0]))

# ---------- 7. changes suggested by this review, tested against the same STL ----------
print('\n7. REVIEW SUGGESTIONS. min gaps')
CUT = [n for n in P if not n.startswith(('SG90 - Common', 'SG90 - Horn'))]
O = {n: Mesh(P[n]) for n in CUT}
def low(m, skip=(), n=3): return sorted((round(distance(m, v, 30)[0], 2), k) for k, v in O.items() if not k.startswith(tuple(skip) or ('zz',)))[:n]
def legs(m, k0=None): return round(min(distance(L[k].at(swingT(k, a)), m, 40)[0] for k in range(3) for a in np.arange(0, 135.5, .5)), 2)
dl = Mesh(cyl([0, 0, 3.0], [0, 0, 5.2], 8.0, 96)); print('   drum lower lip Ø16, Z3.0-5.2: floor 0.5 below;', low(dl, ('Tendon', 'Astros unibody')), 'cords (r7.5 at z5.8) sit 0.4 above; legs', legs(dl))
for nm, b in (('X11-13, Y-8.5 to -5', box([11, -8.5, 2.5], [13, -5, 10.4])), ('X11-13, Y5 to 8.5', box([11, 5, 2.5], [13, 8.5, 10.4])), ('X11-13, Y-8.5 to 8.5', box([11, -8.5, 2.5], [13, 8.5, 10.4]))):
    m = Mesh(b); print('   second cradle foot', nm, low(m, ('SG90 - Floor', 'SG90 - Motor', 'Astros unibody')), 'legs', legs(m), 'drum', round(distance(m, D)[0], 2))
br = np.concatenate([box([24.2, 3.4, 38], [31, 5, 42]), box([24.2, -5, 38], [31, -3.4, 42]), box([24.2, -5, 38], [25.2, 5, 42])])
bm = Mesh(np.concatenate([br@rotz(120*k).T for k in range(3)])); print('   magnet bridges (V5 brake bridge shape, Z38-42) at all three legs: legs 0-135', legs(bm), '| others', low(bm, ('Arm', 'TPU', 'Astros unibody')))
nib = Mesh(np.concatenate([box([30.55, s*3.45, 39], [31.4, s*2.8, 40.5]) for s in (1, -1)])); print('   side nibs outside the arm at X30.55-31.4, Z39-40.5, 0.2 past the arm edge:', [(a, round(distance(L[0].at(swingT(0, a)), nib, 40)[0], 2)) for a in (0, .5, 1, 2, 4, 8, 20, 90, 135)])
hole = [28, 15.5, 10.5]; print('   axle hole Ø2.1 through the wall on the +y side: parts within reach', low(Mesh(cyl([28, 6.2, 10.5], [28, 18, 10.5], 1.0)), ('Astros unibody', 'Pin 0')))
ring = Mesh(np.concatenate([cyl([28, -8.1, 12.5], [28.5, -8.1, 12.5], .1)]))
for r in (4.7, 4.4): print('   cord at hub radius %.1f: outermost R %.2f' % (r, 28+r+.2))
print('   leg angle change per 0.10 mm of stop height error: gap at 134 deg is', round(distance(Mesh(A).at(swingT(0, 134)), S)[0], 4), 'mm, so 0.10 mm = about 1.0 deg')
print('   magnet pocket B to hub surface: %.2f ; pin socket B to hub surface %.2f' % (4.5-2.828-1.1, 4.5-2.828-.8))
