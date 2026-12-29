"""Verify keeper travel from Onshape fixture results and independent kinematic limits.
Dimensions mm, loads N. Assumptions below are test inputs only.
"""
from pathlib import Path
from math import asin, sin, radians, degrees, sqrt, pi
import csv,json,re
root=Path(__file__).resolve().parent
def save(f,rows):
    with (root/(f+'.csv')).open('w',newline='',encoding='utf8') as out:
        w=csv.DictWriter(out,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
cases=[('backstop',-.2,0),('riding',0,0),('nearly',1.8,0),('halfway',2,.325),
       ('locked',2,.65),('backload',1.9,.65),('blocked',1.8,.65)]
checked=[]
for case,d,w in cases:
    r=json.loads((root/'gate_tests'/(case+'.json')).read_text(encoding='utf-8-sig'))
    assert not r.get('notices')
    answers=re.findall(r'^([a-zA-Z]+/[a-zA-Z]+) = *(.*?)$',r['console'],re.M)
    assert len(answers)==14
    bad=[pair for pair,a in answers if 'INTERFERE' in a]
    assert bad==(['nose/head'] if case=='blocked' else [])
    for pair,c in answers:
        checked.append(dict(case=case,primary_mm=d,cross_mm=w,pair=pair,
                  onshape_result=' '.join(sorted(set(c.split()))) or 'no contact',
                  deliberate_rejection=(case=='blocked' and pair=='nose/head')))
save('fixture_checks',checked)
# Two orthogonal rods in a common plane. For the head/nose pair, both widest
# diameters occur at z=12.5. At other elevations the projected overlap can only shrink.
def contact(d,w):
    a=max(-9.3+d,-8.1-.7)
    b=min(-8.5+d,-8.1+.7)
    return min(b-a,w) # gap sign only, apart from the axis-aligned benchmark cases
rate=77000*.1**4/(8*1.64**3*8)
rows=[]
for motion,n in [('pin',220),('keeper',65),('load',10)]:
    for i in range(n+1):
        d,w=((-0.2+i/100,0) if motion=='pin' else (2,i/100) if motion=='keeper' else (2-i/100,.65))
        assert contact(d,w)<1.e-8
        gap_head_back=d+.2
        gap_seat=2-d
        gap_piston=.65-w
        stem_guide=.43-.32
        gap_pin=26-.75-(24.5+w)
        s=2.55+w
        # Closed spring ends excluded. Compare solid height at nine to ten effective turns.
        assert min(gap_head_back,gap_seat,gap_piston,stem_guide,gap_pin,s-1)>-1e-8
        rows.append(dict(stage=motion,insertion_mm=round(d,4),keeper_mm=round(w,4),
         backstop_gap_mm=round(gap_head_back,4),front_seat_gap_mm=round(gap_seat,4),
         keeper_to_shank_mm=round(gap_pin,4),spring_length_mm=round(s,4),
         assumed_spring_force_N=rate*(3.85-s),magnet_gap_mm=round(2.8-d,4)))
save('keeper_motion',rows)
print('kernel comparisons',len(checked),'pose checks',len(rows),'reverse overlap test',contact(1.8,.65))
print('nominal spring N/mm',rate,'force upper/lower',rate*1.30,rate*.65)
# Pin diameter 1.5, socket diameter 1.6, socket centre r=sqrt(8). Nominal mismatch
# allowable from angular error only. Diametral printing error is separate.
err=[]
for e in [0,.01,.02,.03,.04,.05,.06,.10,.15,.2]:
    available=.05-e
    delta=2*asin(max(0,available)/(2*sqrt(8)))
    err.append(dict(other_radial_error_mm=e,remaining_radial_budget_mm=available,
        nominal_fit=available>1.e-10,leg_error_deg=degrees(delta),shaft_error_deg=degrees(delta*4.7/7.5),
        line_length_mismatch_mm=4.7*delta))
save('index_tolerance',err)
print('ideal angular window deg, cord mismatch mm',err[0]['leg_error_deg'],err[0]['line_length_mismatch_mm'])
# No force from the magnet is assumed. Worst orientation for primary axial
# force and keeper return are separate bounds, not simultaneous.
m_pin=15.369293*7.85e-6
m_keeper=8.94663*7.85e-6
force=[]
for G in [1,3,5,10,20]:
    for mu in [.1,.2,.35]:
        force.append(dict(acceleration_g=G,assumed_friction=mu,
           primary_inertia_N=m_pin*G*9.80665,keeper_inertia_N=m_keeper*G*9.80665,
           min_pull_N_before_guide_drag=m_pin*G*9.80665+mu*rate*1.30,
           return_margin_N_before_guide_drag=rate*.65-m_keeper*G*9.80665))
save('lock_loads',force)
print('steel pin, keeper grams',m_pin*1e3,m_keeper*1e3,'worst test case',force[-1])
# First-pass useful moment range for contact at a straight, fully engaged pin.
out=[]
for torque in [2,5,10,25,50,100,200,500]:
    F=torque/sqrt(8)
    out.append(dict(applied_leg_Nmm=torque,transverse_N=F,pin_single_shear_MPa=F/(pi*.75**2),
        socket_bearing_MPa=F/(1.5*1.9),cantilever_stress_MPa_at_1mm=32*F/(pi*1.5**3)))
save('pin_stress_sensitivity',out)
