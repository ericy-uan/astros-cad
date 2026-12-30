"""Sizing sums for the V6 vehicle documents, nominal and worst case. Run:  python size_v6.py
Writes size_v6.txt. Calculated only. Torque and force limits come from servo-drive/torque/v6_no_ring.txt.
"""
import sys
from math import sqrt, pi, atan, degrees
import mass_v6 as m
G = 9.81; out = []
def say(s=''): print(s); out.append(s)
sys.stdout.reconfigure(encoding='utf-8'); m.build()

say('1. BALLAST STRIP, 25 x 5 mild steel, %.3f g/mm, aim 325 g, leave alone if 308 to 342 g' % m.STRIP_G_PER_MM)
for w in (240, 246, 250, 260, 270, 281, 285, 292, 300, 307, 308, 330, 342, 345):
    L, e = m.strip(w)
    if w > m.OK[1]: say('   weighed %d g: too heavy, take mass out' % w); continue
    if not L: say('   weighed %d g: no strip' % w); continue
    # worst case: scale 1 g out, saw cut 1 mm out, bar section 4 % light or heavy (ASSUMED)
    d = 1+m.STRIP_G_PER_MM+.04*L*m.STRIP_G_PER_MM
    say('   weighed %d g: L %.0f mm, final %.0f g, worst %.0f to %.0f%s' % (w, L, w+e[0], w+e[0]-d, w+e[0]+d, '' if L <= m.STRIP_MAX else '  (over 80: cut as two strips)'))
for Ls in (31, 43, 60, 80):
    M = Ls*m.STRIP_G_PER_MM+m.STRIP_SCREWS; say('   %d mm strip with screws %.0f g: 20 g pull = %.0f g on the scale; 340 g landing %.0f N per screw, %.0f MPa in a 3 mm plate' % (Ls, M, 20*M, M/1000*G*170, M/1000*G*170/9))
L, e = m.strip(m.total())
say('   strip load at 20 g: %.1f N; at a 340 g hard landing (buildability.md): %.0f N, %.0f N per M3 screw, %.0f MPa bearing in 3 mm plate'
    % (e[0]/1000*G*20, e[0]/1000*G*340, e[0]/1000*G*340/2, e[0]/1000*G*340/2/9))

say('\n2. SERVO. Stall torque scaled in proportion to voltage (ASSUMED) against the 86.5 N mm adverse peak')
PEAK, KG = 86.5, 98.0665
for n, t, v in [('weak SG90 clone', 1.2, 4.8), ('SG90', 1.8, 4.8), ('SG92R', 2.5, 4.8), ('MG90S', 1.8, 4.8), ('MG90D', 2.1, 4.8)]:
    say('   %-16s' % n+' | '.join('%.1f V %3.0f = %.2fx' % (x, t*KG*x/v, t*KG*x/v/PEAK) for x in (3.5, 3.7, 4.2, 5.0)))
say('   pass mark 2 x 86.5 = 173 at the voltage you fly. A servo that just makes 173 at 4.2 V makes %.0f at 5.0 V and only %.0f at 3.5 V' % (173*5/4.2, 173*3.5/4.2))
for T, V in ((173, 4.2), (173*5/4.2, 5.), (2.5*KG*5/4.8, 5.)): say('   25 mm lever: %.0f N mm at %.1f V = %.0f g on the scale' % (T, V, T/25/G*1000))
from math import exp, radians
def drive(grams_z40, lock=0.):   # own quasi-static sum: adverse friction, hub 4.7, drum 7.5; lock = pin drag per leg, N mm
    c = (grams_z40/1000*G*29.5+2.3+lock)/(4.7*exp(-.3*radians(25))*(1-.35/4.7)); return 22.5*c, c
say('   with the OTHER JOBS\' DRAFTS of 29 Dec (they may change): catch band 42 to 46 g, lock pin drag 1.66 N mm per leg, links from 5.0 N')
for g, k in ((42, 0), (42, 1.66), (46, 0), (46, 1.66)):
    q, c = drive(g, k); say('   catch %d g, lock drag %.2f: %.0f N mm, cord %.2f N | servo at pass mark, 5 V %.1fx, good SG92R %.1fx | weakest link %.2fx' % (g, k, q, c, 173*5/4.2/q, 2.5*KG*5/4.8/q, 5/c))
say('   the catch job\'s own model gives 101 N mm and 4.5 N at the top of its band: servo at pass mark %.1fx, good SG92R %.1fx, link of 5.0 N %.2fx, of 6.0 N %.2fx' % (173*5/4.2/101, 2.5*KG*5/4.8/101, 5/4.5, 6/4.5))
say('   straight from the cell at 3.5 V, 2 x 101 needs %.0f N mm at 4.2 V: more than the SG92R catalogue figure of %.0f' % (202*4.2/3.5, 2.5*KG*4.2/4.8))
say('   if ALL legs are held shut and the servo is run: SG92R at 5 V pulls %.1f N per cord, links break at 5.0 to 8.0 N' % (2.5*KG*5/4.8/3/7.5))

say('\n3. CURRENT')
stall48 = .65
for n, i, eff, cell, av in [('nominal', stall48, .88, 3.7, .20), ('worst', .75, .80, 3.5, .35)]:
    b = i*5/(eff*cell)
    say('   %-8s stall: boost out %.2f A of 1.0 A; cell gives %.2f A for servo + %.2f A for the rest = %.2f A (cell: 0.6 A advised, 1.2 A max)' % (n, i, b, av, b+av))
i = .65*86.5/(2.5*KG*5/4.8); say('   normal opening: current taken as proportional to torque (ASSUMED), %.2f A at 5 V, cell gives %.2f A with the electronics' % (i, i*5/(.88*3.7)+.2))
load = {'RP2040 board': (30, 50), 'SD card': (20, 50), 'BME280': (1, 1), 'GPS': (30, 35), 'LoRa radio, 10 % sending': (37, 50), 'SCD-40': (15, 18), 'SGP30': (49, 49), 'IMU': (1, 5), 'servo idle through boost': (16, 25), 'boost, hub, LEDs': (5, 20)}
for i, n in ((0, 'nominal'), (1, 'worst')):
    t = sum(v[i] for v in load.values()); say('   %-8s average %d mA: 3 h uses %.0f mAh of 1200; runs %.1f h on 80 %% of the cell' % (n, t, 3*t, 960/t))

say('\n4. BENCH TEST NUMBERS')
grams = lambda N: N/G*1000
for n, N in [('catch job hold needed, 0.361 N', .361), ('catch job band low', .41), ('catch job band high', .45), ('one leg at 20 g sideways, 4.55 N mm at Z40', 4.55/29.5),
             ('leg own weight, 1.605 g at 14.47, felt at Z40', 1.605e-3*G*14.47/29.5),
             ('catch low limit with a magnet in the arm, 9.58 N mm at Z40', 9.58/29.5), ('hinge friction aim 0.5 N mm at Z40', .5/29.5), ('hinge friction limit 2.0 N mm at Z40', 2/29.5), ('link proof load, cords job', 4.512), ('link low', 5.), ('link high, cords job', 8.),
             ('fold-back push, 5 g landing shared by three', 128/24.5), ('parachute 50 N', 50.), ('battery 23 g at 20 g', .023*G*20), ('strip at 20 g', e[0]/1000*G*20), ('whole can 325 g at 20 g', .325*G*20)]:
    say('   %-46s %6.3f N = %5.0f g' % (n, N, grams(N)))
for h in (.1, .25, .5, 1.): say('   drop %.2f m: hits at %.1f m/s' % (h, sqrt(2*G*h)))
say('   foam drop from 0.5 m: average g = 500 / stopping distance in mm, so 20 g needs 25 mm; 50 mm gives 10 g')

say('\n5. PARACHUTE, flat round, drag coefficient 0.75 (ASSUMED), can drag ignored')
dia = lambda M, v, cd=.75: sqrt(2*M/1000*G/(1.225*v*v*cd)*4/pi)*1000
for v in (10, 12, 15): say('   %d m/s: %.0f mm at 325 g (%.0f at 308 g, %.0f at 342 g)' % (v, dia(325, v), dia(308, v), dia(342, v)))
D = 250.
sp = lambda M, cd: sqrt(2*M/1000*G/(1.225*cd*pi*(D/1000)**2/4))
say('   250 mm: %.1f m/s nominal; %.1f to %.1f for 308 to 342 g and drag 0.9 to 0.6' % (sp(325, .75), sp(308, .9), sp(342, .6)))

from math import acosh
fall = lambda v, h: v/G*acosh(exp(G*h/v**2))    # seconds to fall h with the canopy open from the start, final speed v
say('   LIGHT DROP at a quarter of the flight mass: final speed is half. Speed read over the last 2 m:')
for H in (4, 5, 6): say('     from %d m: ' % H+', '.join('flight %d m/s reads %.1f' % (v, 2/(fall(v/2, H)-fall(v/2, H-2))) for v in (10, 12, 15)))
say('   FULL MASS, speed read over the last 3 m (why a window drop cannot be judged on 10 to 15 m/s):')
for H in (6, 9, 15, 20): say('     from %d m: ' % H+', '.join('flight %d m/s reads %.1f' % (v, 3/(fall(v, H)-fall(v, H-3))) for v in (10, 12, 15)))
say('\n6. TIPPING on flat ground, foot circle 51 (feet touch 48 to 54), sole plane 15 below the floor')
for z in (54, 61.5, 69): say('   centre at Z%.1f: tips at %.0f deg' % (z, degrees(atan(51*.5/(z+15)))))

say('\n7. MONEY. Workbook v10 plus V6 changes. Prices marked in parts.md. The four other jobs are NOT in this sum')
import openpyxl
ws = openpyxl.load_workbook(m.HERE.parents[1]/'CanSat 26-27 - Astros_v10.xlsx', data_only=True, read_only=True)['Budget']
base = sum(r[0] for r in ws.iter_rows(min_row=2, max_row=32, min_col=6, max_col=6, values_only=True) if isinstance(r[0], (int, float)))
cut = {'carbon tape': 7.99, 'hatch magnets': 7.99}
add = {'spare SG92R': (4, 4, 4), 'braid cord': (0, 15, 23), 'fluorocarbon link line': (7.29, 7.29, 7.29), 'battery Y lead': (0, 2, 4), 'battery strap and foam': (0, 1, 2), 'steel rod for pins': (0, 2, 4), 'capacitor': (0, .5, 1), 'servo power transistor': (0, 1, 3), 'steel strip (else from ballast line)': (0, 0, 3),
       'screws, inserts, epoxy': (3, 6, 10), 'PA6-GF and TPU share': (0, 5, 8), 'postage, one to three small sellers': (4, 8, 12)}
s = [sum(v[i] for v in add.values()) for i in range(3)]
say('   workbook %.2f, cuts -%.2f, additions %.2f / %.2f / %.2f (low / best / high)' % (base, sum(cut.values()), *s))
tot = [base-sum(cut.values())+x for x in s]
say('   total %.2f / %.2f / %.2f, left under 400: %.2f / %.2f / %.2f' % (*tot, *[400-x for x in tot]))
say('   without the two cuts, best guess: %.2f, left %.2f' % (base+s[1], 400-base-s[1]))

say('\n8. ARM GAP, arm 6.0 in fork 6.6 (0.30 each side)')
for n, a, f in [('nominal', 0, 0), ('likely, arm +0.10 and slot -0.10', .1, -.1), ('worst, arm +0.20 and slot -0.30', .2, -.3), ('loose, arm -0.10 and slot +0.10', -.1, .1)]:
    say('   %-36s gap %.2f each side' % (n, (6.6+f-6-a)/2))
(m.HERE/'size_v6.txt').write_text('\n'.join(out)+'\n', encoding='utf-8')
