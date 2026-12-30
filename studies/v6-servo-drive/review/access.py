"""Base rings, assembly paths, tool access, launch-tube and small hand sums. V5 routing STL, V6 rules (no brake ring/pin). mm, N, g."""
from mesh import *
P = load(); e = .013; f = lambda q: [(round(float(a), 2), round(float(b), 2)) for a, b in q]
U = P['Astros unibody']; S = Mesh(U); cat = lambda s: np.concatenate([v for k, v in P.items() if k.startswith(s)])
leg = Mesh(np.concatenate([P['Arm 01'], P['TPU 85A - Sole 01']]))
cradle, motor = Mesh(cat('SG90 - Floor cradle')), Mesh(cat('SG90 - Motor')); drum = Mesh(np.concatenate([cat('SG90 - Common'), cat('SG90 - Horn')]))
beads = np.concatenate([cyl([16.05, -8.1, 12.5], [18, -8.1, 12.5], .75)@rotz(120*k).T for k in range(3)])
cart = Mesh(np.concatenate([cat('Pin capture'), cat('Pin seat'), beads])); arms = Mesh(np.concatenate([cat('Arm 0'), cat('TPU')])); fair = Mesh(cat('Fairlead'))
print('1. BASE RINGS: 0.1 glue + 3.6 deep, leg 1 every 0.5 deg')
Rs, g = 144.022, .1
arc = [(r, -g-(Rs-math.sqrt(Rs*Rs-r*r))) for r in np.linspace(32, 12, 30)]
rib = lambda a: box([-31, -.8, -g-3.6], [31, .8, -g])@rotz(a).T
rings = {'dish ring': revolve([(12, -g), (32, -g)]+arc), 'cup ring + 6 ribs': np.concatenate([revolve([(30.2, -g), (32, -g), (32, -g-3.6), (30.2, -g-3.6)])]+[rib(a) for a in (0, 60, 120)])}
for n, t in rings.items():
    m = Mesh(t); q = [(distance(leg.at(swingT(0, a)), m), a) for a in np.arange(0, 135.1, .5)]; (d, at), a = min(q, key=lambda s: s[0][0])
    over = next(a for a in np.arange(135, 175, .5) if distance(leg.at(swingT(0, a)), m)[0] < .02)
    print('  %-18s min gap %.2f at %.1f deg, at %s; lowest Z %.2f; touches only at %.1f deg' % (n, d, a, at.round(2), t[..., 2].min(), over))
print('  floor on the axis: solid Z', [(a-1, b-1) for a, b in f(runs([e, e, -1], [0, 0, 1], 5, U))], '; holes: none in the V5 STL')
print('\n2. STRAIGHT LIFT up the bore, every 0.5 mm. min gap (0 = blocked)')
def lift(name, m, others, skip=0., z=100):
    out = []
    for lab, o in others:
        q = [(distance(m.shift([0, 0, h]), o, 40), h) for h in np.arange(skip, z, .5)]; (d, at), h = min(q, key=lambda s: s[0][0])
        out.append('%s %.2f%s' % (lab, d, '' if d > .5 else ' (lift %.1f, at %s)' % (h, at.round(1))))
    print('  %-14s' % name, ' | '.join(out))
lift('SG90 envelope', motor, [('shell', S), ('cartridges', cart), ('cradle', cradle), ('arms', arms)], .5)
lift('drum + horn', drum, [('cradle', cradle), ('shell', S), ('fairleads', fair), ('cartridges', cart)], .1)
lift('cradle', cradle, [('shell', S), ('cartridges', cart), ('fairleads', fair)], .5)
CR = P['SG90 - Floor cradle · PA6-GF']
print('  cradle opening at z15: x', [(a-30, b-30) for a, b in f(runs([-30, e, 15], [1, 0, 0], 60, CR))], ' y at x0', [(a-15, b-15) for a, b in f(runs([e, -15, 15], [0, 1, 0], 30, CR))], ' at z6 x', [(a-30, b-30) for a, b in f(runs([-30, e, 6], [1, 0, 0], 60, CR))], '| drum + horn Ø16')
print('  cradle underside over the drum: z', f(runs([0, 7.6, 0], [0, 0, 1], 30, CR)))
print('\n3. HINGE AXLE sliding along the hinge line')
ax = Mesh(cyl([28, -6, 10.5], [28, 6, 10.5], .97)); T = split(U, 5.); wall = Mesh(T[(np.hypot(T[..., 0], T[..., 1]) > 30.15).all(1)])
for y in (0, 4, 5, 5.3, 5.5): print('  slid +%.1f: gap to outer wall %.2f' % (y, distance(ax.shift([0, y, 0]), wall)[0]))
print('  must slide 12 to clear the arm and both cheeks (9.3 to clear the arm and near cheek). Wall on this line', [(a, b) for a, b in f(runs([28, 0, 10.5+e], [0, 1, 0], 20, U))], ', outside point %.1f deg round from the leg' % math.degrees(math.atan2(15.49, 28)))
print('\n4. TOOL LINES: Ø1 rod gap to each part under 1.0 (0 = blocked)')
al = {k: v for k, v in P.items() if not k.startswith(('Tendon', 'Arm', 'TPU', 'Magnet', 'Plug', 'Astros access'))}
al['lead saddle [proxy]'] = np.concatenate([cyl([2, 0, 38.4], [2, 0, 41.4], 2.7), box([-.7, -3.6, 41.2], [19.8, 3.6, 43.2])]); al = {k: Mesh(v) for k, v in al.items()}
def ray(a, b, r=.5):
    m = Mesh(cyl(a, b, r)); g = {k: round(distance(m, v, 10)[0], 2) for k, v in al.items()}; return {k: v for k, v in g.items() if v < 1} or 'clear by 1 or more'
for k in range(3): b = rotz(120*k)@[16.35, -8.1, 13.9]; print('  reset bead %d, straight down the bore:' % (k+1), ray(b, [b[0], b[1], 103]))
for y, z in ((-2, 20), (0, 20), (2, 20), (0, 30), (-2, 30)): print('  reset bead 1 through the open leg slot from (45,%d,%d):' % (y, z), ray([17.2, -7.7, 13.6], [45, y, z], .4))
print('  hub cord port from outside, 45 deg down:', ray([33, 0, 15.5], [55, 0, 37.5], 1.))
print('  SG90 horn screw from below: floor closed; drum bore Ø2.5 z4.2-7.4 with a typical M2 pan head about Ø3.8')
print('  reset bead to cradle/servo:', [round(min(distance(Mesh(beads[i*len(beads)//3:(i+1)*len(beads)//3]), q)[0] for q in (cradle, motor)), 2) for i in range(3)])
print('\n5. LAUNCH TUBE: leg angle at which it passes the Ø66 envelope, and Ø65.8')
v = leg.t.reshape(-1, 3)
for R in (32.9, 33.0): print('  R%.1f reached at %.2f deg' % (R, next(a for a in np.arange(0, 20, .02) if np.hypot(*((swing(v[:, None], 0, a)[:, 0, :2]).T)).max() > R)))
print('  folded radius: legs %.2f, cords %.2f, lid top Z%.1f' % (np.hypot(v[:, 0], v[:, 1]).max(), np.hypot(cat('Tendon')[..., 0], cat('Tendon')[..., 1]).max(), P['Astros access lid'][..., 2].max()))
print('\n6. LOCK PIN pull and stow magnets (estimates)')
Br, mu0 = 1.38, 4e-7*math.pi
B = lambda z: Br/2*((1+z)/math.hypot(1, 1+z)-z/math.hypot(1, z)); Ar = math.pi*.75e-3**2
for gap in (3.0, 2.8, 1.8, .8): b = B(gap); print('  gap %.1f: field %.4f T; flat-pole pull %.2f mN, with 3x flux gathering %.2f mN' % (gap, b, b*b*Ar/2/mu0*1e3, 9*b*b*Ar/2/mu0*1e3))
print('  against: pin weight 1.18 mN; cross-keeper rub 0.35 x 27-35 mN = 9.5-12.4 mN')
n = 60; q = (np.arange(n)+.5)/n*2-1; X, Y = np.meshgrid(q, q); m = X**2+Y**2 < 1; pt = np.stack([X[m], Y[m]], 1)*1e-3; dA = math.pi*1e-6/len(pt); sig = Br/mu0
d2 = ((pt[:, None]-pt[None])**2).sum(2)
def face(z): return mu0/(4*math.pi)*(sig*dA)**2*(z/(d2+z*z)**1.5).sum()
for gap in (.2, .3, .5, .7, 1., 1.5): z = gap*1e-3; print('  two Ø2x1 N48 discs %.1f apart: pull %.2f N' % (gap, face(z)-2*face(z+1e-3)+face(z+2e-3)))
print('\n7. MASS with ring: base 283.2;', {n: round(283.24+m, 1) for n, m in (('dish PETG', 7.18), ('ribbed cup PETG', 2.90))}, 'before ballast; height 111+3.7 = 114.7')
