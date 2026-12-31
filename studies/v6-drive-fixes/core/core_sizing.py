"""Hand sums for the V6 core. Run: python core_sizing.py   (writes core_sizing.txt)
Lengths mm, forces N, stress MPa. Simple beam sums, not a stress simulation. Nothing here is a test.
"""
from pathlib import Path

G = 9.81
PETG = 40.0        # ASSUMED printed PETG strength along the layers
LAYER = 30.0       # ASSUMED strength between layers (same figure as the lock design)
NOTCH = 3.0        # ASSUMED stress rise at a hole edge
out = []
def say(s=''): print(s); out.append(s)

# ---------------------------------------------------------------- mass
say('MASS (calculated, nothing weighed)')
plate, spine = 13839*1.27e-3*.97, 25699*1.27e-3*.97      # volumes from Onshape, 0.97 = print fill
rows = [('Old V6 total, no ballast (mass_v6.py)', 281.0), ('Take off old core and plates', -52.0), ('Take off old lid fixing allowance, keep 2 g glue', -4.0),
        ('Parachute plate', plate), ('Spine', spine), ('8 countersunk M3 screws, ASSUMED 0.6 g each', 4.8), ('8 brass inserts, ASSUMED 0.5 g each', 4.0),
        ('Dish ring', 7.2), ('Qwiic hub not needed with a flight PCB', -3.0), ('9 small M2.5 screws, ASSUMED 0.3 g each', 2.7), ('Catch, lock and servo mount parts, ASSUMED', 6.0)]
for n, m in rows: say('  %-52s %+7.1f g' % (n, m))
base = sum(m for _, m in rows)
strip = (325-base-2)/(25*5*7.85e-3)
say('  %-52s %7.1f g' % ('Total before ballast', base))
say('  Strip for 325 g, with 2 g of screws: %.0f mm. Drawn: 30 mm. Most that fits: 38 g' % strip)
bar = 30.0       # as drawn in V6
total = base+2+bar*25*5*7.85e-3
say('  Total with a %.0f mm strip: %.0f g (rule 300 to 350)' % (bar, total))
say('  Every estimate could be off by about 20 g, so weigh the can before cutting the strip')

# ---------------------------------------------------------------- parachute plate
say('\nPARACHUTE PLATE. Worst case: only two opposite wall screws carry')
R, t = 30.0, 6.0
def bend(name, F, width, x):
    s = F/2*(R-x)/(width*t*t/6)
    say('  %-46s %4.1f MPa, %4.1f at a hole edge, %4.1f times spare' % (name, s, s*NOTCH, PETG/(s*NOTCH)))
for F, why in [(50, 'school rule'), (total/1000*G*20, 'whole can stopped at 20 g')]:
    say(' Pull %.0f N (%s)' % (F, why))
    bend('at the line holes', F, 34.9-5, 5)
    bend('at the spine screw, X-16', F, 19-6.3, 16)
    bend('beside the battery hatch, Y12', F, 13.6, 12)
    bend('end of the battery hatch, Y16', F, 11.0, 16)
    say('  Each wall screw %.0f N if two carry, %.0f N if four' % (F/2, F/4))
    say('  Screw pressing on the can wall %.1f MPa (3 x 1.8)' % (F/2/(3*1.8)))
    say('  Tearing up to the can rim %.1f MPa in shear (8.6 of wall above the screw)' % (F/2/(2*(8.6-1.7)*1.8)))
    say('  Line pressing on the plate %.1f MPa' % (F/(5*2.5)))

# ---------------------------------------------------------------- spine
hung = spine+23+bar*25*5*7.85e-3+2+65+10
F = hung/1000*G*20
say('\nSPINE at 20 g. It carries about %.0f g (boards ASSUMED 65 g), so %.0f N' % (hung, F))
say('  Along the can: %.0f N on each of two inserts' % (F/2))
Z = 20*2.5**2/6
say('  Sideways in Y: %.0f N on one bottom lip, %.1f MPa against %.0f between layers' % (F/2, F/2*8/Z, LAYER))
M = F*45
say('  Sideways in X: no bottom stop, so the two top screws hold it: %.0f N on each insert' % (M/31.95))
say('  Inserts have not been pull tested. Ask for %.0f N (2 times the worst)' % (2*M/31.95))
say('\nLID: no parachute load. 15 g at 20 g is %.0f N on two screws' % (.015*G*20))
(Path(__file__).with_name('core_sizing.txt')).write_text('\n'.join(out)+'\n', encoding='utf-8')
