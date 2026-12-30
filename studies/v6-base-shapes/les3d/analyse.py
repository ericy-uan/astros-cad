"""Reads runs/*.json, writes results.csv. Uncertainty = 1.96 * largest standard error of block means over block lengths 3..12 D/U."""
import json, glob, os, csv, math
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__))
def stderr(x, dt, lens=(3, 5, 8, 12)):
    best = 0
    for L in lens:
        n = int(round(L / dt)); k = len(x) // n
        if k >= 5: best = max(best, x[len(x) - k * n:].reshape(k, n).mean(1).std(ddof=1) / math.sqrt(k))
    return best
def load(p, T0=None):
    d = json.load(open(p)); s = np.array(d['series']); dt = d['dt']; T0 = d['T0'] if T0 is None else T0
    s = s[int(T0 / dt):]; base, top, side = s[:, 2], s[:, 5], s[:, 8]; cd = base + top + side
    lat = s[:, 0] + s[:, 3] + s[:, 6]
    f = lambda x: (x.mean(), 1.96 * stderr(x, dt))
    return d, dict(cd=f(cd), base=f(base), top=f(top), side=f(side), latx=f(lat), cmy=f(s[:, 10]), T=len(cd) * dt, h1=cd[:len(cd)//2].mean(), h2=cd[len(cd)//2:].mean(), rms=cd.std())
def main():
    rows = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'runs', '*.json')), key=os.path.getmtime):
        try: d, r = load(p)
        except Exception as e: continue
        if d['bad']: rows.append([d['job']['name'], d['job']['shape'], d['D'], 'DIVERGED']); continue
        rows.append([d['job']['name'], d['job']['shape'], d['D'], d['Re'], d['U'], d['cs'], d['job'].get('tilt', 0), round(r['T'], 1)] + ['%.4f' % v for k in ('cd', 'base', 'top', 'side') for v in r[k]] + ['%.4f' % r['h1'], '%.4f' % r['h2'], '%.4f' % r['latx'][0], '%.4f' % r['cmy'][0], '%.4f' % r['cmy'][1], '%.4f' % d['blockage'], round(d['wall'])])
    with open(os.path.join(ROOT, 'results.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow('run,shape,cells_per_D,Re,U_lattice,Cs,tilt_deg,avg_time_D_over_U,Cd,Cd_u95,base_part,base_u95,top_part,top_u95,side_part,side_u95,Cd_first_half,Cd_second_half,Cx_lateral,CMy_about_z55,CMy_u95,blockage,wall_s'.split(',')); w.writerows(rows)
if __name__ == '__main__':
    main(); print(open(os.path.join(ROOT, 'results.csv')).read())
