"""FIT check, final numbers. New parts rebuilt from the numbers in AstrosCordLink.fs, tested against the V5 routing STLs.
Run: python -I check_fit_checker.py      (does not replace the designer's check_fit.py)
Exact triangle distance (review/mesh.py, tri.cs). Curved surfaces are faceted: error about 0.01. mm."""
import sys, math; sys.dont_write_bytecode = True
sys.path.insert(0, r"PROJECT\servo-drive\review")
from mesh import *
P = lambda *a: np.array(a, float)
S = math.sqrt(.5)
# ---- numbers from the .fs
HINGE, FACE, HUB, POST = P(28, 0, 10.5), 25.5, 4.5, P(18.068, 1.45, 0)
d = dict(hole=1.3, holeR=4.35, grooveW=1.6, grooveD=1.2, hookZ=22.5, link=8.5, line=.12, braid=.2, screwZ=33.9, pilot=1.6, pilotL=4, headD=4, headH=1.6, gateGap=.9, lipR=8)
out, along = P(S, 0, S), P(-S, 0, S)
floorX = FACE + d['grooveD']; wall = d['holeR'] + d['hole']/2
reach = (HINGE[0] + wall*S - floorX)/S
corner = P(floorX, 0, HINGE[2] + (wall+reach)*S)
bend = corner + (.6*d['braid'] + .02)*P(-.924, 0, -.383)
clamp = P(FACE + .25, 0, d['screwZ'] - d['headD']/2 + .1)
slope = (clamp[0]-bend[0])/(clamp[2]-bend[2])
hookA = P(bend[0] + slope*(d['hookZ']-bend[2]), 0, d['hookZ'])
topZ = d['hookZ'] + d['link']
hookB = P(bend[0] + slope*(topZ-bend[2]), 0, topZ)
leave = HINGE + (HUB + d['braid']/2)*out
up = (hookB-hookA)/np.linalg.norm(hookB-hookA)
print('corner', corner.round(3), 'bend', bend.round(3), 'hookA', hookA.round(3), 'hookB', hookB.round(3), 'leave', leave.round(3))

def ball(c, r, n=24):
    a = np.linspace(0, math.pi, n//2+1); prof = [(r*math.sin(q), c[2]-r*math.cos(q)) for q in a]
    t = revolve(prof, n).copy(); t[..., 0] += c[0]; t[..., 1] += c[1]; return t
rb = d['braid']/2
seat = lambda p, r: P(min(p[0], floorX-r-.05), p[1], p[2])      # aboveFloor in the .fs
chain = {
 'cord end': [cyl(leave, bend, rb), ball(bend, rb), cyl(bend, hookA, rb), cyl(seat(hookA-1.6*up, .4), seat(hookA, .4), .4)],
 'link':     [cyl(hookA, hookB, d['line']/2), ball(hookA+2.1*up, .3), ball(hookB-2.1*up, .3)],
 'tail':     [cyl(hookB, hookB+.7*up, .4), cyl(hookB, clamp, rb)],
 'screw':    [cyl(P(FACE-d['headH'], 0, d['screwZ']), P(FACE, 0, d['screwZ']), d['headD']/2),
              cyl(P(FACE-.2, 0, d['screwZ']), P(FACE+d['pilotL']-.3, 0, d['screwZ']), d['pilot']/2)]}
start = HINGE + d['holeR']*out
run = (start[0] - FACE + d['hole']/2*S + .3)/S
cuts = {'hole': cyl(start, start+run*along, d['hole']/2),
        'groove': box(P(FACE-1, -d['grooveW']/2, 18.5), P(FACE+d['grooveD'], d['grooveW']/2, d['screwZ']-d['pilot']/2-.6)),
        'pilot': cyl(P(FACE-1, 0, d['screwZ']), P(FACE+d['pilotL'], 0, d['screwZ']), d['pilot']/2)}
x, y = POST[0], -d['gateGap']-.6
gate = [cyl(P(x, y, 2.5), P(x, y, 7.35), .6), box(P(x-.6, y, 2.5), P(x+.6, POST[1], 5.1)), box(P(x-.6, y, 6.5), P(x+.6, POST[1], 7.35))]
ring = lambda z0, z1: revolve([(7, z0), (d['lipR'], z0), (d['lipR'], z1), (7, z1)], 240)
lips = [ring(4.2, 5.1), ring(6.5, 7.4)]

M = load(); names = list(M)
short = lambda n: n.encode('ascii', 'replace').decode()
def has(n, *s): return any(q in n for q in s)
def station(n):
    for k in range(3):
        if n.endswith('0%d' % (k+1)) or ('0%d ' % (k+1)) in n: return k
    return None
def moves(n): return station(n) is not None and has(n, 'Arm ', 'Sole ', 'Plug ', 'Magnet ')
MS = {n: Mesh(split(M[n], 3.0)) for n in names}
def posed(n, deg): return MS[n].at(swingT(station(n), deg)) if moves(n) else MS[n]
def gapto(part, n, deg, cap=8.):
    """signed: 0 if surfaces cross, -1 if the part sits wholly inside the body"""
    o = posed(n, deg)
    g = distance(part, o, cap)[0]
    if g > 0 and g < cap:
        if inside(part.tri()[0, 0], o.tri())[0]: g = -1.
    return g

print('\n--- body finding points (mesh that contains each)')
for nm, p, ks in [('arm', P(28,0,25), (0,1,2)), ('fairlead', P(18.17,2.12,3.79), (0,1,2)), ('drum', P(6,0,5.8), (0,)),
                  ('cord', P(23,0,5.8), (0,1,2)), ('shell', P(-31.1,0,49), (0,)), ('servo', P(-5,0,25), (0,))]:
    for k in ks: print(' ', nm, k+1, [short(n) for n in names if inside(rotz(120*k)@p, M[n])[0]])

# ---- swept chain
skip_always = lambda n: has(n, 'Tendon')
angles = list(range(0, 136, 5))
res = {}; maxr = {}; minr_all = 0
for k in range(3):
    for pn, solids in chain.items():
        ms = [Mesh(split(t@rotz(120*k).T, 2.0)) for t in solids]
        for deg in angles:
            T = swingT(k, deg)
            for s in ms:
                part = s.at(T)
                if deg == 0: maxr[pn] = max(maxr.get(pn, 0), np.hypot(*part.tri().reshape(-1,3)[:, :2].T).max())
                for n in names:
                    if skip_always(n) or (n.endswith('Arm 0%d' % (k+1))): continue
                    g = gapto(part, n, deg)
                    key = (pn, short(n).split(' ?')[0] if 'SG90' in n else short(n))
                    if g < res.get(key, (8.,))[0]: res[key] = (g, k+1, deg)
    print('station', k+1, 'done', flush=True)
print('\n--- chain parts v all bodies except own arm and old cord drawing, 0..135 step 5, 3 smallest per part')
for pn in chain:
    rows = sorted((v[0], key[1], v[1], v[2]) for key, v in res.items() if key[0] == pn)
    print(' ', pn, 'max radius folded %.2f' % maxr[pn], [(round(float(g), 3), n, 'st%d' % s, a) for g, n, s, a in rows[:4]])

print('\n--- cut tools v hub inserts and axle (station 1, same frame), gap')
for cn, t in cuts.items():
    m = Mesh(split(t, 2.0))
    print(' ', cn, {short(n)[:14]: round(float(distance(m, MS[n], 30)[0]), 2) for n in names if station(n) == 0 and has(n, 'Plug', 'agnet', 'Pin', 'Torsion', 'Lock')})

print('\n--- gate and lips v all bodies, legs 0..135 (own fairlead / drum excluded)')
def fixed(label, solids, k, excl):
    best = {}
    for t in solids:
        m = Mesh(split(t@rotz(120*k).T, 2.0))
        for n in names:
            if has(n, *excl) or skip_always(n): continue
            for deg in (angles if moves(n) else [0]):
                g = gapto(m, n, deg)
                if g < best.get(n, (8.,))[0]: best[n] = (g, deg)
    print(' ', label, [(round(float(g), 3), short(n), a) for n, (g, a) in sorted(best.items(), key=lambda i: i[1][0])[:5]])
for k in range(3): fixed('gate %d' % (k+1), gate, k, ('Fairlead 0%d' % (k+1),))
fixed('lips', lips, 0, ('Common shaft',))

# ---- own-arm fit of the drawn chain against the groove walls (analytic, station 1 frame)
print('\n--- own arm, analytic (positive = clear)')
x_at = lambda z: bend[0] + slope*(z-bend[2])
for nm, z, r in (('loop A low end', hookA[2]-1.6*up[2], .4), ('knot A', (hookA+2.1*up)[2], .3), ('bend', bend[2], rb), ('loop B', hookB[2], .4)):
    g = floorX - (seat(P(x_at(z), 0, z), r)[0] + r if 'loop' in nm else x_at(z) + r); print('  %-15s to groove floor %.3f ; with 0.15 growth %.3f ; to side wall %.3f' % (nm, g, g-.15, d['grooveW']/2-r-.15))
rel = lambda p: ((p-HINGE)@out, (p-HINGE)@along)
for nm, p in (('leave', leave), ('bend', bend)):
    o, t = rel(p); print('  braid in hole at %-6s offset from hole axis %.3f, wall gap %.3f (t=%.2f)' % (nm, o-d['holeR'], d['hole']/2-abs(o-d['holeR'])-rb, t))
print('  pilot end to outer face %.2f ; groove-to-pilot web %.2f ; screw head z %.1f..%.1f' % (30.5-(FACE+d['pilotL']), d['screwZ']-d['pilot']/2-(d['screwZ']-d['pilot']/2-.6), d['screwZ']-d['headD']/2, d['screwZ']+d['headD']/2))
