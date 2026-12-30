"""summary.csv: each shape against B0. U = max(block-average 95 %, |first half - second half|). Difference U adds in quadrature."""
import os, csv, math
from analyse import load, ROOT
from reattach import reattach
R = {}
for s in 'B0 C1 C2 C3 C4 C5 C6 C7 D1 D2 K1 K2 K3'.split():
    d, r = load(os.path.join(ROOT, 'runs', s + '_a.json')); R[s] = (r['cd'][0], max(r['cd'][1], abs(r['h1'] - r['h2'])), r['base'][0], r['top'][0], r['side'][0], reattach(s + '_a')['reattach_z_mm'])
b, ub = R['B0'][:2]; w = csv.writer(open(os.path.join(ROOT, 'summary.csv'), 'w', newline='')); w.writerow('id,Cd,U,base,top,side,dCd,dCd_pct,U_diff,larger_than_noise,reattach_z_mm'.split(','))
for s, (c, u, x, y, z, ra) in sorted(R.items(), key=lambda t: -t[1][0]):
    du = math.hypot(u, ub); row = [s, '%.3f' % c, '%.3f' % u, '%.3f' % x, '%.3f' % y, '%.3f' % z, '%+.3f' % (c - b), '%+.1f' % (100 * (c / b - 1)), '%.3f' % du, '-' if s == 'B0' else ('yes' if abs(c - b) > du else 'no'), '%.0f' % (sum(ra) / 2)]; w.writerow(row); print(*row, sep='\t')

# ---- buildable 3.6 mm rings, 48 cells per diameter, repeated from different random starts ----
import numpy as np
from scipy.stats import t as tdist
G = {'B0': ['B0_D48', 'B0_D48_2', 'B0_D48_3', 'B0_D48_4'], 'C2b': ['C2b_1', 'C2b_2'], 'D1b': ['D1b_1', 'D1b_2'], 'C3b': ['C3b_1', 'C3b_2']}
V = {k: np.array([load(os.path.join(ROOT, 'runs', n + '.json'))[1]['cd'][0] for n in v]) for k, v in G.items()}
dof = sum(len(v) - 1 for v in V.values()); sp = math.sqrt(sum(((v - v.mean())**2).sum() for v in V.values()) / dof); tc = tdist.ppf(.975, dof)
rows = [[], ['repeats at 48 cells/D; pooled run-to-run SD %.4f, %d dof' % (sp, dof)], 'id,runs,Cd_mean,Cd_runs,dCd_vs_B0,U95_diff,dCd_pct,larger_than_spread'.split(',')]
for k, v in V.items():
    g = v.mean() - V['B0'].mean(); u = tc * sp * math.sqrt(1/len(v) + 1/len(V['B0'])); rows.append([k, len(v), '%.4f' % v.mean(), ' '.join('%.4f' % x for x in v)] + (['', '', '', ''] if k == 'B0' else ['%+.4f' % g, '%.4f' % u, '%+.1f' % (100*g/V['B0'].mean()), 'yes' if abs(g) > u else 'no']))
ks = ['C2b', 'D1b', 'C3b']
for i in range(3):
    for j in range(i): rows.append(['%s-%s' % (ks[i], ks[j]), '', '', '', '%+.4f' % (V[ks[i]].mean() - V[ks[j]].mean()), '%.4f' % (tc * sp), '', 'yes' if abs(V[ks[i]].mean() - V[ks[j]].mean()) > tc * sp else 'no'])
rows += [[], ['tilt 10 deg, 48 cells/D, single runs']] + ['id,Cd,Cd_u95,CMy_about_z55,CMy_u95,Cx'.split(',')]
for k, n in [('B0', 'B0_tilt10_D48'), ('C2b', 'C2b_tilt10'), ('D1b', 'D1b_tilt10'), ('C3b', 'C3b_tilt10')]:
    r = load(os.path.join(ROOT, 'runs', n + '.json'))[1]; rows.append([k] + ['%.4f' % x for x in (r['cd'][0], max(r['cd'][1], abs(r['h1'] - r['h2'])), *r['cmy'], r['latx'][0])])
w.writerows(rows)
for r in rows: print(*r, sep='\t')
