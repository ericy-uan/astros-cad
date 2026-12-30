"""Sizing of the V6 lock pin. Calculated only, nothing bench tested. mm, N, MPa. Run: python -B lock_sizing.py"""
import math, itertools
R = 2*math.sqrt(2)              # pin to hinge axis, (26,12.5) to (28,10.5)  [measured]
FACE, CHEEK = -3.0, -3.3        # arm face and cheek face, local y            [measured]
WALL_OUT = 32.0                 # shell outer radius                          [measured]

# ---- chosen sizes (same defaults as AstrosLockPin.fs) ----
pin_d, pin_l = 2.0, 10.0
guide_d, socket_d, rod_d = 2.1, 2.3, 1.3
depth, chamfer, early = 4.5, 0.3, 1.5       # socket depth, lead-in, degrees the hole is set early
room = 2.4                                  # spring length behind the withdrawn pin
wire, od, active, free = 0.15, 1.85, 11, 8.0
G = 79000.                                  # music wire [assumed handbook value]

rear_out, rear_in = FACE-pin_l, FACE-pin_l+depth
end = rear_out-room
print('1 LAYOUT  withdrawn pin y %.1f to %.1f | locked y %.1f to %.1f | bore end y %.1f' % (rear_out, FACE, rear_in, FACE+depth, end))
print('  shell left outside the bore end: %.2f mm' % (WALL_OUT-math.hypot(26+guide_d/2, end)))
print('  hub web outside / inside the socket: %.2f bare (%.2f with boss) / %.2f' % (4.5-R-socket_d/2, 4.5-R-socket_d/2+.63, R-socket_d/2-1.05))

print('\n2 DOES IT DROP IN?  worst corner of: hole position +-0.1 in both directions, stop +-1 deg, hinge play 0.05')
def window(clear, bias, e_pos, e_ang, play):
    """least radial margin left when the leg is on its stop, and how far short of the stop a leg can lock.
    t = how far the hub hole has passed the pin (positive = past). Before the stop it swept every lower t."""
    worst, short = 9, 0
    for et, er, ea, p, side in itertools.product((-e_pos, 0, e_pos), (-e_pos, 0, e_pos), (-e_ang, 0, e_ang), (0, play), range(8)):
        t = R*math.radians(bias+ea)+et+p*math.cos(side*math.pi/4); r = er+p*math.sin(side*math.pi/4)
        gap = clear-math.hypot(min(t, 0), r)          # passed already = it had its chance at t=0
        worst = min(worst, gap)
        if t > 0 and clear > abs(r): short = max(short, math.degrees((t-math.sqrt(clear**2-r*r))/R))
    return worst, short
for name, c, b in (('old pin 1.5 in 1.6', .05, 0), ('new, no early set', (guide_d-pin_d+socket_d-pin_d)/2, 0), ('new, set %.1f deg early' % early, (guide_d-pin_d+socket_d-pin_d)/2, early)):
    g, s = window(c, b, .1, 1., .05); g0, _ = window(c, b, 0, 0, 0)
    print('  %-24s margin nominal %+.3f, worst %+.3f mm -> %s | worst leg locks %.1f deg short of its stop' % (name, g0, g, 'drops in' if g > 0 else 'CAN MISS', s))
c = (guide_d-pin_d+socket_d-pin_d)/2; half = math.degrees(c/R)
print('  same sum, other errors (socket 2.3, then opened to 2.4):')
for name, a in (('0.1 out on shell AND on arm', (.2, 1., .05)), ('stop 2 deg out (0.2 of stop height)', (.1, 2., .05)), ('hinge play 0.10', (.1, 1., .1))):
    print('    %-36s %+.3f, %+.3f mm' % (name, window(c, early, *a)[0], window(c+.05, early, *a)[0]))
print('  a pin can sit in the socket from %.1f to %.1f deg' % (135-early-half, 135-early+half))
print('  free play of a locked leg: nominal %.1f deg back from the stop (foot %.1f mm), worst %.1f deg (%.1f mm)' % (early+half, 36.6*math.radians(early+half), 2*half, 36.6*math.radians(2*half)))

print('\n3 SPRING  %.2f wire, OD %.2f, %d active + 2 end coils, free %.1f' % (wire, od, active, free))
D = od-wire; C = D/wire; Kw = (4*C-1)/(4*C-4)+.615/C; solid = (active+2)*wire
m = math.pi*pin_d**2/4*pin_l*7.85e-6*9.81          # pin weight N
for tag, s in (('nominal', 1.), ('soft -25%', .75), ('stiff +25%', 1.25)):
    k = s*G*wire**4/(8*D**3*active); Fo, Fi = k*(free-room), k*(free-room-depth)
    print('  %-10s k %.3f N/mm | force withdrawn %.2f N, locked %.2f N | 20 g on pin %.3f N, held %.1fx | shear when solid %.0f MPa'
          % (tag, k, Fo, Fi, 20*m, Fi/(20*m), 8*k*(free-solid)*D/(math.pi*wire**3)*Kw))
    a = Fo/(m/9.81)*1000; print('             time to drop %.1f mm: about %.1f ms' % (depth, 1000*math.sqrt(2*depth/a)))
def rate(w, o): return G*w**4/(8*(o-w)**3*active)
print('  at the edges of the size limits:')
for tag, kk, fr in (('free 8.0, OD 1.90, soft 25%', .75*rate(.15, 1.90), 8.), ('free 8.5, OD 1.75', rate(.15, 1.75), 8.5), ('OLD limit free 7.5, soft 25%: rejected', .75*rate(.15, 1.85), 7.5)):
    print('    %-40s withdrawn %.2f N (%.0f g), locked %.3f N (%.1f g) = %.2fx the pin at 20 g' % (tag, kk*(fr-room), kk*(fr-room)/.00981, kk*(fr-room-depth), kk*(fr-room-depth)/.00981, kk*(fr-room-depth)/(20*m)))
for tag, s in (('nominal', 1.), ('soft', .75)):
    kk = s*rate(wire, od); W = kk*((free-room)**2-(free-room-depth)**2)/2/1000          # J to push the pin fully out
    print('  side knock that could throw the pin right out, no friction, %s: %.1f m/s (spring gives way above %.0f g)' % (tag, math.sqrt(2*W/(m/9.81)), kk*(free-room-depth)/m))
print('  solid length %.2f, space %.2f withdrawn, %.2f if the leg leans 0.3 on the pin | pin can be pushed %.2f past flush for reset' % (solid, room, room-.3, room-solid))

print('\n4 DRAG ON THE SERVO  (pin presses the leg sideways, so both faces rub)')
k = G*wire**4/(8*D**3*active); peak = {'nominal': 60.7, 'adverse': 86.5}; stall = {'clone': 103., 'SG90': 154.5, 'SG92R': 214.5}
for tag, mu, rr, eff, s in (('nominal', .2, 3.5, .897, 1.), ('adverse', .35, 4.5, .812, 1.25)):
    leg = mu*s*k*(free-room)*(R+rr); servo = 3*leg*7.5/4.7/eff; p = peak[tag]+servo
    print('  %s: %.2f N mm per leg, +%.1f N mm at the servo: %.1f -> %.1f | ' % (tag, leg, servo, peak[tag], p)+', '.join('%s %.2fx' % (n, v/p) for n, v in stall.items()))

print('\n5 STRENGTH  load tries to fold the leg; the whole load goes through the pin')
def tilt(L, a):
    """how much of d*L really works when a rigid pin tips in one socket (load a outside the face)"""
    x = -a+math.sqrt(a*a+a*L+L*L/2); return 2*x-L
hub, guide = depth-chamfer, (CHEEK-rear_in)-chamfer
A_h, A_g = pin_d*tilt(hub, .3), pin_d*tilt(guide, .3)
old = 1.5*tilt(1.9, .15)
print('  working length hub %.1f, shell guide %.1f | effective area hub %.1f, guide %.1f mm2 (old lock %.1f)' % (hub, guide, A_h, A_g, old))
def peak(F, L, a): return F/(pin_d*L)*(4+6*a/L)          # highest pressure before anything gives (rigid pin, linear pressure)
cases = (('5 g, three legs', .32*5*9.81/3), ('5 g, one leg', .35*5*9.81), ('20 g, three legs', .32*20*9.81/3), ('20 g, one leg', .35*20*9.81))
print('  %-18s %6s %6s | plain bearing old/hub | all yielded: old, hub, guide | first peak: hub, guide | pin shear, bending' % ('case', 'foot', 'pin'))
for n, foot in cases:
    F = foot*24.5/R; q = F/A_h; dep = F/(q*pin_d)
    print('  %-18s %6.1f %6.0f | %4.0f %4.0f | %4.0f %4.0f %4.0f | %4.0f %4.0f | %4.0f %4.0f' % (n, foot, F, F/(1.5*1.9), F/(pin_d*hub), F/old, q, F/A_g, peak(F, hub, .3), peak(F, guide, .3), F/(math.pi*pin_d**2/4), F*(.3+dep/2)/(math.pi*pin_d**3/32)))
print('  load at which the whole hole has yielded (NOT the start of damage), and the g it equals (material values sourced in options.md):')
for n, A, s in (('old lock, PETG 47', old, 47), ('shell guide, PETG 47', A_g, 47), ('hub, PA6-GF dry 80', A_h, 80), ('hub, PA6-GF soaked 40', A_h, 40), ('hub, PETG 47', A_h, 47)):
    F = A*s; print('   %-24s %4.0f N = %4.1f g on one leg, %4.1f g shared by three' % (n, F, F*R/24.5/(.35*9.81), 3*F*R/24.5/(.32*9.81)))
lean_h, lean_g = pin_d*tilt(hub, .45), pin_d*tilt(guide-.3, .45)
print('  load at which the hottest point first yields:')
for n, L, s in (('shell guide, PETG 47', guide, 47), ('shell guide, PETG 30 upright', guide, 30), ('hub, PA6-GF dry 80', hub, 80), ('hub, PA6-GF soaked 40', hub, 40), ('hub, PETG 47', hub, 47)):
    F = s/peak(1, L, .3); print('   %-28s %4.0f N = %4.1f g on one leg, %4.1f g shared by three' % (n, F, F*R/24.5/(.35*9.81), 3*F*R/24.5/(.32*9.81)))
print('  worst fit, leg leaning 0.3 away from the pin: shell guide PETG 47 %.1f g on one leg, hub dry %.1f, hub soaked %.1f' % tuple(A*s*R/24.5/(.35*9.81) for A, s in ((lean_g, 47), (lean_h, 80), (lean_h, 40))))
print('  arm beam 6 x 5 at 20 g on one leg: %.0f MPa bending' % (.35*20*9.81*24.5/(6*25/6)))

print('\n6 LOCK CHECK WITH THE ROD: from the outside of the wall to the pin tip along the lock line')
y0 = math.sqrt(WALL_OUT**2-26**2); print('  locked %.1f mm deep, not locked %.1f mm deep' % (y0-(FACE+depth), y0-FACE))
print('  %.1f mm deep means the rod is stopped by the side of the arm: the leg is not open' % (y0-3))
print('  reset: lift the leg %.0f deg from the stop before pulling the rod out; the rod lets it go about %.0f' % (early+math.degrees((chamfer+(socket_d-pin_d)/2)/R), early+math.degrees(((guide_d-1)/2+(rod_d-1)/2)/R)))
print('  drill reach from outside to the bore end: %.1f mm (a 2.1 jobber drill is about 49 long overall [assumed standard size])' % (y0-end))
