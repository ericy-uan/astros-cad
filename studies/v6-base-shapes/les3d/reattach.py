"""Mean side-flow reattachment and rear-centre / front-centre Cp from the time-averaged centre-plane slices (finest grid)."""
import json, glob, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__))
def slice0(name, l=0):
    d = json.load(open(os.path.join(ROOT, 'runs', name + '.json'))); L = d['levels'][l]
    a = np.fromfile(os.path.join(ROOT, 'runs', '%s.L%d.f32' % (name, l)), np.float32).reshape(L['nz'], L['nx'], 5); return d, L, a
def reattach(name):
    d, L, a = slice0(name); s = d['D'] / 64; U = d['U']; ln = d['job'].get('len', 111)
    z = (np.arange(L['nz']) + .5 + L['z0']) / s; out = []
    iR = int(round(32 * s)) - L['x0']; iL = -int(round(32 * s)) - 1 - L['x0']
    for i in (iR, iL):
        u = a[:, i, 2] / U; m = (z > 4) & (z < ln - 1); zz, uu = z[m], u[m]
        k = np.where((uu[:-1] < 0) & (uu[1:] >= 0))[0]
        # last upward crossing followed by mostly forward flow; none -> not reattached
        out.append((round(float(np.interp(0, uu[k[-1]:k[-1]+2], zz[k[-1]:k[-1]+2])), 1) if len(k) else None, round(float((uu < 0).mean()), 2)))
    c = -L['x0']; cp = lambda zz: float(a[int(round(zz * s)) - L['z0'], c-1:c+1, 0].mean() / 3 / (0.5 * U * U))
    return dict(run=name, reattach_z_mm=[o[0] for o in out], reversed_fraction=[o[1] for o in out], Cp_rear_centre=round(cp(ln + 1), 3), Cp_ahead_10mm=round(cp(-10), 3))
if __name__ == '__main__':
    for p in sorted(glob.glob(os.path.join(ROOT, 'runs', '*.json')), key=os.path.getmtime):
        n = os.path.basename(p)[:-5]
        try: print(reattach(n))
        except Exception as e: print(n, repr(e))
