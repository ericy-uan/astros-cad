"""Point/ray probes of the V5 STL: is each feature really there? mm."""
from mesh import *
P = load(); S = P['Astros unibody']; A = P['Arm 01']
D = P['SG90 - Common shaft · three outputs']
print('parts', len(P))
e = 0.013   # keep rays off mesh edges
print('\nAXLE LINE x28 z10.5 along y from -20 (y = s-20). solid runs')
for k in ('Astros unibody', 'Arm 01', 'Pin 01', 'Torsion spring - A', 'Lock plunger 01', 'Pin capture 01'):
    print('  %-20s' % k, [(round(a-20, 2), round(b-20, 2)) for a, b in runs([28+e, -20, 10.5+e], [0, 1, 0], 40, P[k])])
print('  shell 1.2 above the axle centre', [(round(a-20, 2), round(b-20, 2)) for a, b in runs([28+e, -20, 11.7], [0, 1, 0], 40, S)])
print('  half chord of the bore at x28: %.2f ; outer wall %.2f ; axle length 12' % (math.sqrt(30.2**2-28**2), math.sqrt(32**2-28**2)))
print('\nPLUNGER LINE x26 z12.5 along y')
for k in ('Astros unibody', 'Arm 01', 'Plug 01 A · nonmagnetic', 'Lock plunger 01', 'Pin capture 01', 'Pin seat 01'):
    print('  %-26s' % k, [(round(a-20, 2), round(b-20, 2)) for a, b in runs([26+e, -20, 12.5+e], [0, 1, 0], 40, P[k])])
print('  arm at socket B (28,7.6716)', [(round(a-20, 2), round(b-20, 2)) for a, b in runs([28+e, -20, 7.6716+e], [0, 1, 0], 40, A)])
print('\nARM shank section, x runs at y=0.7')
for z in (8, 10.5, 13.7, 16, 20, 25, 30, 35, 40, 44): print('  z%5.1f' % z, [(round(a+20, 2), round(b+20, 2)) for a, b in runs([20, .7, z+e], [1, 0, 0], 20, A)])
print('\nHUB PORT along u from hinge centre', runs([28, e, 10.5], [1, 0, 1], 8, A), 'offset y1', runs([28, 1, 10.5], [1, 0, 1], 8, A))
print('\nDRUM radial profile at azimuths (outer solid edge by z)')
for z in np.arange(4.3, 9.8, .3):
    print('  z%4.1f' % z, {az: runs([0.001, .002, z], rotz(az)@[1, 0, 0], 12, D) for az in (20, 30, 90)})
print('\nMOTOR/CRADLE vertical runs')
C = P['SG90 - Floor cradle · PA6-GF']
for x, y in ((-24, 0), (-24, 7.5), (-15, 7.6), (0, 7.6), (0, .3), (12, 0), (12, 7.5), (-15, .3)): print('  x%5.1f y%4.1f cradle z' % (x, y), runs([x+e, y+e, 0], [0, 0, 1], 60, C))
print('\nSHELL floor and wall: vertical at several points')
for x, y in ((0, 0), (10, 3), (20, 20), (25, 0), (29.5, 0), (31, 0), (31, 2.7), (31.2, 3.0)): print('  x%5.1f y%4.1f' % (x, y), runs([x+e, y+e, -1], [0, 0, 1], 113, S), '(z+1)')
print('\nSHELL wall by height at azimuths (radial solid runs)')
for az in (0, 5, 8, 12, 60, 90, 180): print('  az%4d' % az, {z: runs([0, 0, z+e], rotz(az+.01)@[1, 0, 0], 40, S) for z in (4, 8, 12, 30, 40, 47, 49, 60, 90)})
L = P['Astros access lid']
print('\nLID z runs at r', {r: runs([r, .01, 100], [0, 0, 1], 15, L) for r in (0, 20, 27, 29, 31)}, '(z-100)')
def com(t):
    v = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2]))/6; return v.sum(), (t.sum(1)/4*v[:, None]).sum(0)/v.sum()
mv = [(com(P[k]), rho) for k, rho in (('Arm 01', 1.24), ('TPU 85A - Sole 01', 1.19), ('Magnet 01 B', 7.5), ('Plug 01 A · nonmagnetic', 1.24))]
M = sum(v*rho/1000 for (v, c), rho in mv); X = sum(v*rho/1000*c for (v, c), rho in mv)/M
print('\nLEG mass %.3f g, centre of mass' % M, X.round(2), 'relative to hinge', (X-[28, 0, 10.5]).round(2))
for g in (1, 5, 10, 20):
    F = M/1000*g*9.80665
    print('  %2d g: axial (launch) moment about hinge %+.2f N.mm (positive opens); outward lateral %.2f N.mm = %.3f N at the foot (34 mm lever)' % (g, F*(X[0]-28), F*(X[2]-10.5), F*(X[2]-10.5)/34))
print('\nDIAMETER by part', {k: round(2*np.hypot(v[..., 0], v[..., 1]).max(), 2) for k, v in P.items() if np.hypot(v[..., 0], v[..., 1]).max() > 31.9})
