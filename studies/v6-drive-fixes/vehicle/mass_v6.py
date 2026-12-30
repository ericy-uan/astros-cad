"""V6 mass table (no brake ring). Run:  python mass_v6.py
Reads the team's STL export (read only) and writes mass_v6.csv and mass_v6_summary.txt.
Lengths mm, mass g. Z0 = outside floor.

Basis words used in the table
  measured  = volume and centre taken from the STL triangles, then mass = volume x density x print fill
  team      = estimate in the team workbook, NOT weighed
  assumed   = our guess
When you weigh a real part, put it in WEIGHED below. The weighed value then replaces the estimate.
"""
import csv, io, sys, zipfile
from math import sqrt, cos, radians
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ZIP = HERE.parents[1]/'Astros - SG90 recovery'/'exports'/'Astros V5 routing.zip'

# ---------------------------------------------------------------- things students fill in
WEIGHED = {}          # e.g. {'Unibody shell': 56.2, 'Battery 1200 mAh': 23.4}   (grams for the whole row)
JOB_PARTS = {         # total grams for all three legs, and the height of their centre. None = still waiting
    'CATCH parts (stow job)': (None, 42.),
    'LOCK parts (lock job)': (None, 12.5),
    'LINK parts (cords job)': (None, 6.),
    'SUPPORT parts (support job)': (None, 5.),
}
# ---------------------------------------------------------------- densities g/cm3: low, best, high
PETG = (1.24, 1.27, 1.28)     # 1.27 team table; 1.28 Bambu PETG HF data sheet
PA6GF = (1.14, 1.17, 1.20)    # 1.14 Bambu, 1.20 Polymaker data sheets
TPU = (1.17, 1.19, 1.21)      # 1.19 NinjaFlex data sheet (team note)
STEEL = (7.8, 7.85, 7.9)
NDFEB = (7.4, 7.5, 7.6)
CORD = (0.97, 1.0, 1.1)
FILL = (0.92, 0.97, 1.02)     # ASSUMED: real print mass / (volume x density), 100 % infill or all-wall
SOLID = (1., 1., 1.)
# strip: 25 x 5 mild steel flat bar, cut to length after weighing
STRIP_W, STRIP_T, STRIP_BOTTOM = 25., 5., 22.
STRIP_G_PER_MM = STRIP_W*STRIP_T*STEEL[1]/1000
STRIP_SCREWS = 2.0            # two M3 x 16 and lock nuts, ASSUMED
STRIP_MIN, STRIP_MAX = 31., 80. # room for two screw holes; Z22 to Z102, clear of the lid. Above 80: see design.md, second strip
TARGET, OK = 325., (308., 342.)   # inside OK: leave the can alone (8 g margin for scales, mud, damp)

def stl(b):
    n = int.from_bytes(b[80:84], 'little')
    d = np.frombuffer(b, dtype=np.dtype([('n', '<3f4'), ('v', '<9f4'), ('a', '<u2')]), offset=84, count=n)
    return d['v'].reshape(-1, 3, 3).astype(float)

def solids():
    """name -> (volume, centroid) by summing signed tetrahedra"""
    out = {}
    with zipfile.ZipFile(ZIP) as z:
        for k in z.namelist():
            if not k.endswith('.stl') or 'Surface' in k or 'envelope' in k: continue
            t = stl(z.read(k)); v = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2]))/6
            out[Path(k).stem.split('gear - ')[-1]] = (v.sum(), (t.sum(1)/4*v[:, None]).sum(0)/v.sum())
    return out

ROWS = []
def row(group, part, n, lo, nom, hi, z, dz, basis, note='', vol=None, rho=None, xy=(0., 0.), chute=False):
    if part in WEIGHED: lo = nom = hi = WEIGHED[part]; basis = 'WEIGHED'
    ROWS.append(dict(group=group, part=part, n=n, volume_each=vol, density=rho, lo=lo, nom=nom, hi=hi,
                     z=z, dz=dz, basis=basis, note=note, x=xy[0], y=xy[1], chute=chute))

def build():
    ROWS.clear(); S = solids()
    def printed(group, label, start, rho, fill, note=''):
        m = [S[k] for k in S if k.startswith(start)]; assert m, start
        V = sum(v for v, _ in m); c = sum(v*c for v, c in m)/V
        row(group, label, len(m), *[V*r*f/1000 for r, f in zip(rho, fill)], c[2], 0., 'measured volume', note,
            V/len(m), rho[1], (c[0], c[1]))
    A = 'Printed, V6 keeps'
    printed(A, 'Unibody shell', 'Astros unibody', PETG, FILL, 'PETG')
    printed(A, 'Access lid', 'Astros access lid', PETG, FILL, 'PETG')
    printed(A, 'Leg arms', 'Arm 0', PETG, FILL, 'PETG')
    printed(A, 'TPU 85A soles', 'TPU 85A', TPU, FILL, 'TPU 85A')
    printed(A, 'Fairleads', 'Fairlead', PETG, FILL, 'PETG')
    H = 'Hardware, V6 keeps'
    printed(H, 'Hinge pins 2 mm', 'Pin 0', STEEL, SOLID, 'steel')
    printed(H, 'Cords', 'Tendon folded', CORD, SOLID, 'UHMWPE braid')
    row(H, 'Cable saddle', 1, *[335.846*r*f/1000 for r, f in zip(PETG, FILL)], 20., 15., 'team volume (mass.py)', 'height assumed', 335.846, 1.27)
    B = 'V5 PLACEHOLDER, another job will replace'
    printed(B, 'Drum, V5 shape', 'SG90 - Common shaft', PETG, FILL, 'exports disagree: 536 to 734 mm3')
    printed(B, 'Servo cradle, V5 shape', 'SG90 - Floor cradle', PA6GF, FILL, 'PA6-GF')
    printed(B, 'Lock pins, V5 shape', 'Lock plunger', STEEL, SOLID, 'steel')
    printed(B, 'Hub magnets, V5', 'Magnet', NDFEB, SOLID, 'NdFeB')
    printed(B, 'Hub plugs, V5', 'Plug', PETG, FILL, 'PETG')
    k = 3*(53.148*1.27+6.193*7.85+1.932*8.5+8.947*7.85+.3245*7.85)/1000
    row(B, 'Lock cup, seat, keeper, V5', 3, .9*k, k, 1.1*k, 12.5, 3., 'team volume (mass.py)', 'replaces the smaller cup and seat in the STL')
    C = 'Electronics'
    for p, m, lo, hi, z, dz in [('Feather RP2040', 5, 4.5, 6, 75, 15), ('Adalogger', 5, 4.5, 6, 75, 15), ('BME280', 2, 1.5, 2.5, 90, 12),
            ('GPS PA1010D', 9, 6, 9.5, 100, 8), ('RFM95W radio', 6, 3, 6.5, 75, 15), ('SCD-40', 3, 2, 4, 90, 12),
            ('SGP30 unit', 4, 3, 6, 90, 12), ('IMU', 3, 1.5, 3.5, 75, 15), ('Charger and 5 V boost', 5, 4, 7, 75, 15),
            ('Qwiic hub', 3, 2, 4, 75, 15), ('Qwiic cables, all', 6, 4, 8, 75, 15), ('MicroSD', 1, .3, 1, 75, 15),
            ('Antenna and pigtail', 6, 4, 8, 108, 8), ('Switch, leads, copper tape', 10, 6, 14, 90, 12), ('Flight PCB', 10, 7, 15, 75, 15)]:
        row(C, p, 1, lo, m, hi, z, dz, 'team estimate', 'range and height assumed')
    row(C, 'Battery 1200 mAh', 1, 22, 23, 26, 53, 12, 'team estimate', 'height: our proposed place beside the servo, Z22 to 84', xy=(4, 12.2))
    row(C, 'Servo SG92R with horn', 1, 9, 9, 11, 24.4, 3, 'maker figure (9 g)', 'centre of the 28 tall envelope', xy=(-5.5, 0))
    row(C, 'Servo capacitor and lead', 1, 2, 4, 5, 45, 10, 'assumed', '3 g lead allowance from mass.py plus 1 g capacitor')
    row(C, 'Servo power transistor board', 1, .5, 1, 3, 75, 15, 'assumed', 'added by the check: was in the parts list only')
    row(C, 'Battery Y lead', 1, 1, 2, 3, 85, 15, 'assumed', 'added by the check: needed by design.md')
    row(C, 'Battery strap and foam', 1, .5, 1, 3, 53, 12, 'assumed', 'added by the check: needed by design.md', xy=(4, 12.2))
    D = 'Structure and recovery'
    row(D, 'Aluminium core and double spine', 1, 30, 40, 45, 65, 12, 'team estimate', 'not in any CAD we read')
    row(D, 'Mounting plates', 1, 8, 12, 14, 75, 15, 'team estimate', 'acrylic in the workbook')
    row(D, 'Lid fixing, screws, glue', 1, 3, 6, 9, 85, 20, 'assumed', 'allowance from mass.py')
    row(D, 'Parachute and lines', 1, 18, 25, 35, 118, 12, 'team estimate', 'packed on top; school rule lets the parachute sit outside the 115 mm', chute=True)
    for p, (m, z) in JOB_PARTS.items():
        row('WAITING FOR ANOTHER JOB', p, '', *(m or 0,)*3, z, 0., 'BLANK' if m is None else 'from that job', 'not in the total until filled in')
    return ROWS

def total(rows=None, key='nom'): return sum(r[key] for r in rows or ROWS)
def spread(rows=None):
    """likely range: root-sum-square of the row half ranges either side of the best guess"""
    rows = rows or ROWS
    return total(rows)-sqrt(sum((r['nom']-r['lo'])**2 for r in rows)), total(rows)+sqrt(sum((r['hi']-r['nom'])**2 for r in rows))
def cog(rows, dz=0, extra=()):
    m = sum(r['nom'] for r in rows)+sum(e[0] for e in extra)
    f = lambda k: (sum(r['nom']*r[k] for r in rows)+sum(e[0]*e[{'x': 1, 'y': 2}[k]] for e in extra))/m
    z = (sum(r['nom']*(r['z']+dz*r['dz']) for r in rows)+sum(e[0]*e[3] for e in extra))/m
    return m, f('x'), f('y'), z
def strip(weighed, target=TARGET):
    """length of 25 x 5 steel strip for a weighed can, and its mass row (g, x, y, z)"""
    L = 0. if weighed >= OK[0] else max(STRIP_MIN, (target-weighed-STRIP_SCREWS)/STRIP_G_PER_MM)
    return L, (L*STRIP_G_PER_MM+STRIP_SCREWS if L else 0., 0., -12., STRIP_BOTTOM+L/2)

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); build(); out = []
    def say(s=''): print(s); out.append(s)
    with open(HERE/'mass_v6.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['group', 'part', 'qty', 'volume each mm3', 'density g/cm3', 'low g', 'best g', 'high g', 'centre Z mm', 'Z uncertainty mm', 'basis', 'note', 'WEIGHED g'])
        for r in ROWS:
            blank = r['basis'] == 'BLANK'
            w.writerow([r['group'], r['part'], r['n'], '' if r['volume_each'] is None else round(r['volume_each'], 1), r['density'] or '',
                        *(['', '', ''] if blank else [round(r[k], 2) for k in ('lo', 'nom', 'hi')]), round(r['z'], 1), r['dz'], r['basis'], r['note'], WEIGHED.get(r['part'], '')])
        lo, hi = spread(); L, e = strip(total())
        for name, a, b, c in [('TOTAL before ballast, every row low / best / high', total(key='lo'), total(), total(key='hi')), ('TOTAL before ballast, likely range', lo, total(), hi)]:
            w.writerow(['TOTAL', name, '', '', '', round(a, 1), round(b, 1), round(c, 1), round(cog(ROWS)[3], 1), '', 'calculated', 'waiting rows count as zero'])
        w.writerow(['BALLAST', 'Steel strip 25 x 5, length %.0f mm, with 2 screws' % L, 1, round(L*STRIP_W*STRIP_T, 0), 7.85, '', round(e[0], 1), '', round(e[3], 1), '', 'calculated', 'cut only after weighing the finished can'])
        w.writerow(['TOTAL', 'With strip', '', '', '', '', round(total()+e[0], 1), '', round(cog(ROWS, 0, [e])[3], 1), '', 'calculated', ''])
    say('V6 MASS, no ring. Calculated, nothing weighed. Waiting rows count as zero.')
    for g in dict.fromkeys(r['group'] for r in ROWS):
        q = [r for r in ROWS if r['group'] == g]; say('  %-42s %6.1f   (%.1f to %.1f)' % (g, total(q), total(q, 'lo'), total(q, 'hi')))
    say('  TOTAL before ballast %.1f g | likely %.0f to %.0f | every row low/high %.0f to %.0f' % (total(), lo, hi, total(key='lo'), total(key='hi')))
    say('  change %.1f g to reach 300, %.1f g to reach 325, room to 350 %.1f g' % (300-total(), 325-total(), 350-total()))
    say('\nWHAT-IF (best guess totals, before any strip)')
    core = 40+12
    for n, d in [('as planned', 0), ('no aluminium core or acrylic plates', -core), ('core swapped for 20 g of printed frame', 20-core),
                 ('hatch magnets 23 g and carbon tape 15 g still fly', 38), ('2000 mAh battery (34 g) instead of 1200, does not fit', 11), ('PETG dish base ring', 7.2)]:
        M = total()+d; L, e = strip(M); say('  %-52s %6.1f g  strip %s' % (n, M, ('none needed' if M <= OK[1] else 'TOO HEAVY') if L == 0 else '%.0f mm = %.0f g%s' % (L, e[0], '' if L <= STRIP_MAX else ', cut as two strips (design.md)')))
    say('\nCENTRE OF GRAVITY (heights of electronics, core and parachute are ASSUMED)')
    L, e = strip(total()); noch = [r for r in ROWS if not r['chute']]
    legs = [r for r in ROWS if r['part'] in ('Leg arms', 'TPU 85A soles')]
    drop = sum(r['nom']*(r['z']-10.5)*(cos(radians(135))-1) for r in legs)
    for n, rows, ex, sh in [('in rocket, no strip', ROWS, [], 0), ('in rocket, with strip', ROWS, [e], 0), ('chute out, legs folded, with strip', noch, [e], 0), ('landed, legs open, with strip', noch, [e], drop)]:
        m, x, y, z = cog(rows, 0, ex); a, b = [cog(rows, s, ex)[3]+sh/m for s in (-1, 1)]
        say('  %-38s %.0f g  x %+.1f  y %+.1f  Z %.1f  (Z %.0f to %.0f if every assumed height is low/high)' % (n, m, x, y, z+sh/m, a, b))
    known = [r for r in ROWS if r['basis'].startswith('measured')]
    say('  STL parts alone: %.1f g at Z %.1f (this one is measured geometry)' % (cog(known)[0], cog(known)[3]))
    (HERE/'mass_v6_summary.txt').write_text('\n'.join(out)+'\n', encoding='utf-8')
