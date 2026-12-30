"""V6 (no brake ring, no release pin) leg clearances, 0-135 deg every 1 deg (shell wall 0.25, fork cheeks 15, stuck-leg cases 3), from the V5 routing STL.
Exact triangle distances. mm, deg. Cords are taut Ø0.4 centrelines; gaps to cords have 0.2 taken off.
[proxy] = not in the STL export, rebuilt from the numbers in AstrosV5Route.fs.
"""
import csv, time
from mesh import *
HERE = Path(__file__).resolve().parent; P = load(); K = range(3); t0 = time.time()
ANG = np.arange(0, 135.01, 1.)          # wall and stop are refined to 0.25 deg below
glob = lambda t, k: t@rotz(120*k).T
cat = lambda s: np.concatenate([v for n, v in P.items() if n.startswith(s)])
arm = [Mesh(P[f'Arm 0{k+1}']) for k in K]; pad = [Mesh(P[f'TPU 85A - Sole 0{k+1}']) for k in K]
# shell cut into zones by the corners of each (shortened) triangle, in its nearest station frame
sh = split(P['Astros unibody'], 5.); c = sh.mean(1); st = np.round(np.degrees(np.arctan2(c[:, 1], c[:, 0]))/120).astype(int) % 3
lc = np.einsum('nij,nki->nkj', np.stack([rotz(120*s) for s in st]), sh)
x, y, z = lc[..., 0], abs(lc[..., 1]), lc[..., 2]
stop = ((x > 27.95) & (x < 31.6) & (y <= 2.81) & (z >= 2.49) & (z < 4.75)).all(1)
cheek = ~stop & ((y > 3.2) & (y < 6.05) & (x < 30.6) & (z >= 2.49) & (z < 20) & (np.hypot(x, y) < 30.3)).all(1)
F = {'shell: fork cheeks': sh[cheek], 'shell: leg stop': sh[stop], 'shell: wall, slot edges, floor': sh[~stop & ~cheek], 'lid': P['Astros access lid'],
     'pin capture cups': cat('Pin capture'), 'pin seats': cat('Pin seat'), 'fairleads': cat('Fairlead'), 'servo cradle': cat('SG90 - Floor cradle'),
     'SG90 envelope': cat('SG90 - Motor'), 'lock pins held back 0.2': np.concatenate([P[f'Lock plunger 0{k+1}']-.2*rotz(120*k)[:, 1] for k in K]),
     'cross keepers [proxy]': np.concatenate([glob(np.concatenate([cyl([16.05, -8.1, 12.5], [21.9, -8.1, 12.5], .32), cyl([16.05, -8.1, 12.5], [16.65, -8.1, 12.5], .75), cyl([21.9, -8.1, 12.5], [25.15, -8.1, 12.5], .7)]), k) for k in K]),
     'servo lead and saddle [proxy]': np.concatenate([cyl([2, 0, 38.4], [2, 0, 41.4], 2.7), box([-.7, -3.6, 41.2], [19.8, 3.6, 43.2]), box([11, -1.75, 33.8], [18.1, 1.75, 47.5])])}
F = {k: Mesh(v) for k, v in F.items()}
drum = Mesh(np.concatenate([cat('SG90 - Common'), cat('SG90 - Horn')]))
# cords
a65 = math.radians(65); gx = (7.5+1.45-1.45*math.sin(a65))/math.cos(a65)
def pl(p): p = np.array(p); return np.stack([p[:-1], p[1:], p[1:]], 1)
def drumarc(l): return [(7.5*math.cos(a65+t), 7.5*math.sin(a65+t), 5.8) for t in np.linspace(math.radians(l*4.7/7.5)+1e-6, 0, 30)]
RUN = [(gx-1.45*math.cos(t), 1.45-1.45*math.sin(t), 5.8) for t in np.linspace(a65, math.pi/2, 8)]+[(28, 0, 5.8)]
def hubarc(l): return [(28+4.7*math.sin(t), 0, 10.5-4.7*math.cos(t)) for t in np.linspace(0, math.radians(135-l)+1e-6, 40)]
CA = np.arange(0, 136, 1.)
cord = {(k, a): Mesh(glob(pl(drumarc(a)+RUN+hubarc(a)[1:]), k)) for k in K for a in CA}
near = lambda a: float(min(135, round(a)))
rows, best = [], {}
def note(case, part, k, a, d, minus=0.):
    g, at = d
    if at is None: return
    g = max(0, g-minus); at = rotz(120*k).T@at; key = (case, part)
    if key not in best or g < best[key][0]-1e-6: best[key] = (g, k+1, a, at)
    rows.append((case, part, k+1, a, round(g, 4), *at.round(2)))
for a in ANG:
    D = drum.at(np.c_[rotz(a*4.7/7.5), [0, 0, 0]])
    for k in K:
        T = swingT(k, a)
        for nm, m in (('arm', arm[k]), ('pad', pad[k])):
            m = m.at(T)
            for part, f in F.items():
                if 'cheeks' in part and a % 15: continue
                note('all together', f'{nm} to {part}', k, a, distance(m, f, 30))
            note('all together', f'{nm} to drum', k, a, distance(m, D, 30))
            for n in K:
                if n == k: continue
                note('all together', f'{nm} to other legs', k, a, distance(m, arm[n].at(swingT(n, a)))); note('all together', f'{nm} to other legs', k, a, distance(m, pad[n].at(swingT(n, a))))
                note('all together', f"{nm} to another leg's cord", k, a, distance(m, cord[n, near(a)], 30), .2)
for a in np.arange(0, 135.01, .25):
    for nm, m in (('arm', arm[0]), ('pad', pad[0])): note('all together', nm+' to shell: wall, slot edges, floor', 0, a, distance(m.at(swingT(0, a)), F['shell: wall, slot edges, floor'], 30))
print('legs together, %d poses, %.0f s' % (len(ANG), time.time()-t0), flush=True)
for lag in (0., 45., 90.):
    for j in K:
        for a in ANG[::3]:
            for k in K:
                if k == j: continue
                for m in (arm[k], pad[k]):
                    m = m.at(swingT(k, a)); case = f'one leg stuck at {lag:.0f}'
                    for q in (arm[j], pad[j]): note(case, 'moving leg to stuck leg', k, a, distance(m, q.at(swingT(j, lag))))
                    note(case, "moving leg to stuck leg's cord", k, a, distance(m, cord[j, lag], 60), .2)
                for q in (arm[j], pad[j]): note(case, "stuck leg to moving leg's cord", j, a, distance(q.at(swingT(j, lag)), cord[k, near(a)], 60), .2)
# cords against fixed and moving parts
for a in CA[::3]:
    for k in K:
        w = cord[k, a]
        for part, f in F.items():
            if part != 'fairleads': note('cords', f'cord to {part}', k, a, distance(w, f, 30), .2)
        for n in K:
            if n > k: note('cords', 'cord to cord', k, a, distance(w, cord[n, a], 30), .4)
        free = Mesh(glob(pl(RUN[-2:-1]+[(26.5, 0, 5.8)]), k)); note('cords', 'free cord run (x18-26.5) to its own arm', k, a, distance(free, arm[k].at(swingT(k, a)), 30), .2)
        note('cords', 'free cord run to its own pad', k, a, distance(free, pad[k].at(swingT(k, a)), 40), .2)
print('all %.0f s\n' % (time.time()-t0))
print('%-20s %-48s %7s leg  deg   station x,y,z' % ('case', 'pair', 'min gap'))
for (cs, p), (g, k, a, at) in best.items(): print('%-20s %-48s %7.3f  %d  %6.2f  %s' % (cs, p, g, k, a, at.round(2)))
S = Mesh(P['Astros unibody'])
print('\nstop zone check, arm 1 to whole shell:', [(a, round(distance(arm[0].at(swingT(0, a)), S)[0], 3)) for a in (0, 60, 100, 130, 133, 134, 134.5)])
# sideways slop: turn the stowed / opening leg about a horizontal radial axis through the hinge centre and see when it rubs
wall = F['shell: wall, slot edges, floor']
def tilt(deg): a = math.radians(deg); R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); h = np.array([28, 0, 10.5]); return np.c_[R, h-R@h]
for op in (0, 5, 20):
    for q in np.arange(0, 3, .05):
        T = _mulT = (lambda A, B: np.c_[A[:, :3]@B[:, :3], A[:, :3]@B[:, 3]+A[:, 3]])(tilt(q), swingT(0, op))
        g = min(distance(arm[0].at(T), wall)[0], distance(pad[0].at(T), wall)[0]); c2 = distance(arm[0].at(T), F['shell: fork cheeks'])[0]
        if min(g, c2) <= 0: print('leg at %2d deg open: sideways lean of %.2f deg (%.2f at the foot) touches %s' % (op, q, 36*math.radians(q), 'slot edge' if g <= 0 else 'fork cheek')); break
with (HERE/'clearances.csv').open('w', newline='', encoding='utf8') as f:
    w = csv.writer(f); w.writerow('case pair leg angle_deg gap_mm x y z'.split()); w.writerows(rows)
