"""Final sizing for the V6 drum support and servo joint. Units mm, N, N mm, MPa.
Run: python -B support_sizing.py     Hand formulas only. Calculated, not a test.
Input tags: M measured from the V5 STLs, J from another job's file, A assumed."""
import math
pi, rad = math.pi, math.radians

CORD_Z, DRUM_Z0, DRUM_FACE, FLOOR = 5.8, 4.2, 7.4, 2.5        # M
FRAME_Z0, DRUM_R = 10.4, 7.4                                  # M; J cord centre radius with 0.2 braid
# Typical / worst everywhere
HORN_DROP = (3.8, 4.2)      # A servo boss face to flat face of the horn
EAR_DROP = (8.8, 9.1)       # A servo boss face to underside of ears
SIDE = (6.7, 8.5)           # J cords/link_size.txt: worst 8.5 N with a 9.5 N link; typical is a 7.5 N link, scaled
LIMIT = 9.5                 # J strongest link the cords job accepts, other two cords slack
JAM_T = (101.0, 110.0)      # J cords/link_size.txt, peak torque with one leg jammed
STALL_5V = {'weak clone': 122.6, 'book SG90': 183.9, 'servo that just passes the test': 206.0, 'book SG92R': 255.4}  # J, scaled to 5 V
MU = (0.3, 0.4)             # A
SPAN = (10.0, 8.0)          # A between the servo's two shaft bearings
IN = (3.0, 4.0)             # A boss face to the middle of the bearing nearest the drum
ROOT, HOLE = (4.4, 4.0), (1.6, 2.0)   # A spline root, screw hole up the output shaft
SLOP = (0.05, 0.12)         # A play in the bearing nearest the drum, each way


def show(name, vals, unit='', f='%.2f'):
    print('  %-62s' % name, ' / '.join(f % v for v in vals), unit)


print('All results: typical / worst case\n\n1 HEIGHTS')
boss = [DRUM_FACE + h for h in HORN_DROP]
show('servo boss face Z', boss)
show('ear ledge top Z', [b + e for b, e in zip(boss, EAR_DROP)], '(frame top is Z20.4)')
tall = [h - 0.3 + DRUM_FACE - DRUM_Z0 for h in HORN_DROP]
show('drum with horn, height', tall)
show('gap under the cradle, minus that height (no doorway)', [FRAME_Z0 - FLOOR - t for t in tall])
tip = [b - 3.2 for b in boss]
show('screw 2.0 x 6: thread in the servo shaft', [5.9 + 6 - t for t in tip])
show('horn on the spline when fitted: hub top minus spline tip', [b - 0.3 - t for b, t in zip(boss, tip)])
show('same after a 1.7 drop, if the screw is lost', [b - 0.3 - t - (DRUM_Z0 - FLOOR) for b, t in zip(boss, tip)])

print('\n2 IS A LOWER BEARING NEEDED? one leg jammed')
lever = [b - CORD_Z for b in boss]
M = [f * l for f, l in zip(SIDE, lever)]
show('side pull', SIDE, 'N')
show('bending at the servo face', M, 'N mm', '%.0f')
show('bending stress in the hollow spline root', [32 * m * D / (pi * (D**4 - d**4)) for m, D, d in zip(M, ROOT, HOLE)], 'MPa', '%.1f')
R1 = [f * (l + i + s) / s for f, l, i, s in zip(SIDE, lever, IN, SPAN)]
R2 = [r - f for r, f in zip(R1, SIDE)]
show('force on the servo bearing nearest the drum', R1, 'N', '%.0f')
print('  gear force at stall on the same bearings, output gear radius 7 (A): %.0f N at 206, %.0f N at 255 N mm' % (206 / 7, 255.4 / 7))
fr = [mu * (a * 2.4 + b * 1.5) for mu, a, b in zip(MU, R1, R2)]
show('extra drag in the servo during that jam', fr, 'N mm', '%.0f')
for n, s in STALL_5V.items():
    show('stall at 5 V / jam torque, ' + n, [s / (t + q) for t, q in zip(JAM_T, fr)], 'x')
print('  side pull can never pass the strongest accepted link: %.1f N = %.0f g. Bench weight 1000 g = 9.8 N' % (LIMIT, LIMIT / 9.81e-3))
print('  bench weight on a cord at R7.4 also loads the servo with %.0f N mm; in-servo drag then about %.0f to %.0f N mm'
      % (9.81 * DRUM_R, *[mu * (9.81 * (l + i + s) / s * 2.4 + 9.81 * (l + i) / s * 1.5) for mu, l, i, s in zip(MU, lever, IN, SPAN)]))

print('\n3 LOWER SUPPORTS COMPARED')
show('2.5 steel pin in a 2.6 bore, perfectly in line, jam only', [mu * f * 1.25 for mu, f in zip(MU, SIDE)], 'N mm', '%.1f')
for k in (15, 60, 300):
    show('  pin 0.3 / 0.6 out of line, all the time, joint %d N/mm (A)' % k, [mu * k * (x - 0.05) * 1.25 for mu, x in zip(MU, (0.3, 0.6))], 'N mm', '%.1f')
# fallback: spigot dia 6.3 under the drum, Z2.6 to 4.2, in a bush bore 6.5, top Z4.0
zb = 3.3
Rb = [f * (b + i - CORD_Z) / (b + i - zb) for f, b, i in zip(SIDE, boss, IN)]
fb = [mu * (r * 3.15 + (f - r) * 2.4) for mu, r, f in zip(MU, Rb, SIDE)]
show('fallback bush: share of the side pull it takes', Rb, 'N', '%.1f')
show('fallback bush: total drag in a jam', fb, 'N mm (it replaces the servo drag above)', '%.0f')
show('fallback bush: pressure on 1.4 x 6.3', [r / (1.4 * 6.3) for r in Rb], 'MPa', '%.1f')

print('\n4 HOW FAR THE DRUM MOVES')
lean = [2 * s / L for s, L in zip(SLOP, SPAN)]
shift = [s + a * (l + i) for s, a, l, i in zip(SLOP, lean, lever, IN)]
show('sideways at the cord, from servo play', shift)
show('dip of the drum edge at r8', [a * 8 for a in lean], '(gap below is 1.7)')
show('cord the two free legs lose after the link snaps, shift x cos 60', [s / 2 for s in shift], '(cords job has 0.14 to 0.29 spare)')
print('  1 deg more servo winds %.2f of cord' % (rad(1) * DRUM_R))
print('  Drum centre off the servo axis by e. Lengths are set at 93 deg, flight is 94.5 deg (J):')
for e in (0.05, 0.12, 0.15, 0.22):
    print('    e %.2f: cord error when open %.3f, when stowed %.2f (least slack when stowed 0.32, J)'
          % (e, 2 * e * math.sin(rad(0.75)), 2 * e * math.sin(rad(46.5))))


def seen(sweep):  # one pointer at the rim, servo cannot turn a full circle: worst reading per unit e
    return min(max(math.cos(rad(a - p)) for a in range(0, sweep + 1)) - min(math.cos(rad(a - p)) for a in range(0, sweep + 1)) for p in range(360))


print('    one pointer, 160 deg sweep: the gap changes by at least %.2f e. A change of 0.10 means e is %.2f or less' % (seen(160), 0.1 / seen(160)))
print('  one spline tooth (20 or 21 teeth, J): %.0f deg = %.1f of cord' % (360 / 21, rad(360 / 21) * DRUM_R))

print('\n5 HORN IN THE DRUM SLOT, arm 1.5 thick (A), bearing from r4.9 to 7.8, book SG92R stalled at 5 V')
for dogs in (2, 1):
    F = 255.4 / (6.35 * dogs)
    print('  %d arm(s) working: %.0f N each, slot wall %.1f MPa, arm root bending %.0f MPa' % (dogs, F, F / (2.9 * 1.5), F * (6.35 - 3.5) / (1.5 * 4.6**2 / 6)))
print('  play today, measured by turning the STL horn: 1.5 to 1.6 deg = %.2f to %.2f of cord. Glued: none' % (rad(1.5) * 7.5, rad(1.6) * 7.5))
print('  printed slot 5.0, or about 4.7 with 0.15 growth on each wall (A). Horn 4.6 wide still goes in; 4.8 does not')
show('screw pull needed to stop the drum tipping', [f * (DRUM_FACE - CORD_Z) / 3.0 for f in SIDE], 'N', '%.1f')
show('screw pull needed to stop it sliding, no glue at all', [f / 0.2 for f in SIDE], 'N (mu 0.2)', '%.0f')
print('  seat pressure under the screw head at 60 N: %.1f MPa; shear through the 1.5 web: %.1f MPa' % (60 / (pi * (2**2 - 1.1**2)), 60 / (pi * 4 * 1.5)))

print('\n6 SERVO HELD BY ITS TWO EAR SCREWS, 28 apart (A)')
show('sideways per screw, normal jam / SG92R stalled at 5 V', [110 / 28, 255.4 / 27], 'N', '%.1f')
show('lift per screw at 20 g, 9 / 12 g servo', [0.009 * 196 / 2, 0.012 * 196 / 2], 'N', '%.1f')
show('extra pull on one ear edge from a jam', [m / 11.8 for m in M], 'N', '%.1f')

print('\n7 CRADLE GLUE. Post 4 x 13 at X-24, one front foot 3 x 5.5 at X11.5')
Mo = [m * 196 * (25 - FLOOR) for m in (0.013, 0.016)]
show('20 g along X, post only (today)', [m / (13 * 4**2 / 6) for m in Mo], 'MPa peel')
show('20 g along X, with the foot 35.5 away', [m / 35.5 / (3 * 5.5) for m in Mo], 'MPa pull')
show('20 g along Y, post alone (foot ignored)', [m / (4 * 13**2 / 6) for m in Mo], 'MPa peel')
h = FRAME_Z0 - FLOOR
F = [t / 35.5 for t in (110, 255.4)]
show('servo turning reaction at the foot, jam / stalled SG92R', F, 'N', '%.1f')
show('  peel at the foot, 5.5 wide', [f * h / 2 / (3 * 5.5**2 / 6) for f in F], 'MPa')
show('  same with a 3.5 wide foot', [f * h / 2 / (3 * 3.5**2 / 6) for f in F], 'MPa')
E = 2053.0                      # damp PA6-GF, see options.md
kf = 12 * E * (3 * 5.5**3 / 12) / h**3
show('foot give in a jam', [f * 24 / 35.5 / kf for f in SIDE], '', '%.3f')

vol = 2 * 4.7 * 13 * 6 - 2 * pi * 0.8**2 * 6 + 3 * 5.5 * h
print('\n8 ADDED CRADLE PLASTIC about %.0f mm3, %.1f g at 1.2 g/cm3 (A)' % (vol, vol * 1.2e-3))
