"""Second probes: cheek hole size, free room round the pin cup, pin path over the hub during the swing."""
exec(open(__file__.replace('measure2', 'measure'), encoding='utf-8').read().split("for k in ('Arm 01'")[0])
print('cheek hole: shell along y at offsets from (26,12.5), inside -7<y<-3')
for d in (.7, .78, .82, .9, 1.0, 1.1, 1.2):
    print('  dz', d, [r for r in yline(26, 12.5+d, S) if -7 < r[0] < 0], 'dx', [r for r in yline(26+d, 12.5, S) if -7 < r[0] < 0])
print('pin path on the face y=-2.9 of arm: solid under the pin centre at each leg angle')
miss = []
for a in np.arange(0, 135.01, 1):
    t = swing(A, 0, a); s = yline(26, 12.5, t)
    if not any(x <= -2.9 <= y for x, y in s): miss.append(float(a))
print('  angles with no face under pin axis:', miss)
print('parts with vertices inside x22..31, y -16..-10.3, z 8..18:')
for k, v in P.items():
    q = v.reshape(-1, 3); m = (q[:, 0] > 22) & (q[:, 0] < 31) & (q[:, 1] < -10.31) & (q[:, 1] > -16) & (q[:, 2] > 8) & (q[:, 2] < 18)
    if m.any(): print('  ', k, q[m].min(0).round(2), q[m].max(0).round(2))
print('parts with vertices inside x22..31, y 6.05..12, z 2.5..18 (+y side):')
for k, v in P.items():
    q = v.reshape(-1, 3); m = (q[:, 0] > 22) & (q[:, 0] < 31) & (q[:, 1] > 6.05) & (q[:, 1] < 12) & (q[:, 2] > 2.6) & (q[:, 2] < 18)
    if m.any(): print('  ', k, q[m].min(0).round(2), q[m].max(0).round(2))
print('shell +y cheek extent: x-runs at y=4.5')
for z in (3, 6, 10.5, 14, 17, 20, 24): print('  z', z, [(round(a+15, 2), round(b+15, 2)) for a, b in runs([15, 4.5+e, z+e], [1, 0, 0], 20, S)])
def vol(t): return abs(np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum()/6)
for k in ('Lock plunger 01', 'Pin capture 01', 'Pin seat 01', 'Magnet 01 B', 'Plug 01 A · nonmagnetic', 'Arm 01'):
    print(k, round(vol(P[k]), 2), 'mm3')
