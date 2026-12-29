"""First-order drive load, passive bias and three-line compliance study.
No material property, bearing friction, torque under power or latch time is measured.
"""
from math import *
import numpy as np
from itertools import product, permutations
from pathlib import Path
import sys,csv
from cartridge import read,station,write
def arm_values(meshes):
    total=0.;M=np.zeros(3)
    for k,m in meshes.items():
        if station(k)!=0:continue
        density=(7.5 if 'Magnet' in k else 1.19 if 'TPU' in k else 1.24)
        mass=density*m.volume/1.e6
        total+=mass;M+=mass*m.center_mass
    return total,M/total-np.array([28,0,10.5])
def analyse(f):
    mass,offset=arm_values(read(f))
    print('leg 01 moving mass g, cg offset mm',mass*1000,offset)
    print('20g inertial moment normal/axial when folded, Nmm',mass*20*9.80665*offset[2],mass*20*9.80665*abs(offset[0]))
    out=[]
    for velocity in [0,10,12.5,15,20]:
        for case,Cn,friction,preload,kt in [('low',.9,.25,.25,.3),('reference',1.2,.75,.5,.5),('adverse',1.8,2.,1.,1.)]:
            for deg in np.linspace(0,135,541):
                t=radians(deg)
                gravity=mass*9.80665*(offset[0]*cos(t)+offset[2]*sin(t))
                # Approximate axial resultant through three projected patches. Loads are assumed
                # to oppose deployment. Ignore body shielding and use conservative end arms.
                q=.5*1.225*velocity**2*Cn*1e-6
                beam=q*6*31*abs(sin(t))*(20*abs(sin(t))+2.5*abs(cos(t)))
                end=q*6*5*abs(cos(t))*35.5
                pad=q*6*6.364*abs(cos(t-radians(135)))*36.63
                aero=beam+end+pad
                bias=preload+kt*t
                M=aero+bias+friction-gravity
                out.append(dict(test=case,v_mps=velocity,leg_deg=deg,aero_Nmm=aero,bias_Nmm=bias,
                     friction_Nmm=friction,gravity_assist_Nmm=gravity,required_Nmm=M,
                     line_N=M/4.7,shaft_3_at_65pct_Nmm=M*3*7.5/(.65*4.7)))
    write('leg_load_curve',out)
    maxima=[]
    for velocity in [0,10,12.5,15,20]:
        for case in ['low','reference','adverse']:
            U=[r for r in out if r['test']==case and r['v_mps']==velocity]
            peak=max(U,key=lambda x:x['required_Nmm'])
            maxima.append(dict(test=case,v_mps=velocity,peak_at_deg=peak['leg_deg'],peak_Nmm=peak['required_Nmm'],
                               end_Nmm=U[-1]['required_Nmm'],servo_stall_pct_65pct=100*peak['shaft_3_at_65pct_Nmm']/(1.8*98.0665)))
    write('leg_load_limits',maxima)
    print('15 m/s',maxima[9:12])
    # Full-stroke upper bound. Use each leg's peak resistance at all angles and
    # assume that the first arm fully loads its mechanical stop while the last catches up.
    # Treat line, knots, seats and any compliance at the anchor as one spring.
    limit=.25*1.8*98.0665
    Tref=maxima[10]['peak_Nmm']
    Tbad=maxima[11]['peak_Nmm']
    cases={'same':(Tref,Tref,Tref),'small_spread':(Tref*.8,Tref,Tref*1.2),'slow_third':(Tref,Tref,Tbad),
           'three_adverse':(Tbad,)*3,'5_Nmm_each':(5.,5.,5.),'severe_asymmetry':(2.,5.,8.)}
    budget=[]
    for k in [1,1.5,2,2.5,3,3.5,4,5,6,8,10,15,20,50]:
        for span in [0,.025,.05,.10,.15,.20,.30,.4]:
            for case,target in cases.items():
                worst=[]
                for slacks in product([0.,span],repeat=3):
                    take=max(e+M/(4.7*k) for e,M in zip(slacks,target))
                    loads=[k*(take-e) for e in slacks]
                    torque=sum(loads)*7.5/.65
                    worst.append((torque,take,max(loads)))
                req=max(row[0] for row in worst)
                reserve=max(row[1] for row in worst)
                budget.append(dict(scenario=case,stiffness_N_per_mm=k,slack_spread_mm=span,
                      worst_needed_extra_mm=reserve,shaft_deg=84.6+degrees(reserve/7.5),max_line_N=max(row[2] for row in worst),
                      worst_servo_Nmm=req,stall_fraction=req/(1.8*98.0665),screen_ok=(req<=limit and reserve<=.55)))
    write('compliance',budget)
    for case in cases:
        row=next(r for r in budget if r['scenario']==case and r['stiffness_N_per_mm']==3 and r['slack_spread_mm']==.05)
        print(case,round(row['worst_needed_extra_mm'],4),'mm',round(row['shaft_deg'],3),'deg',round(row['worst_servo_Nmm'],3),'Nmm',row['screen_ok'])
    print('admissible K, 0.05 mm span, slow third', [r['stiffness_N_per_mm'] for r in budget if r['scenario']=='slow_third' and r['slack_spread_mm']==.05 and r['screen_ok']])
    # At stow a pull-only line cannot stop motion away from the case.
    # Reverse the legacy sleeve bias as a design target only.
    J=pi*(2**4-1.2**4)/32
    print('required effective G for chosen nominal bias MPa',.5*7.5/J,'max shear strain end band excluded',(1+radians(135))/7.5)
if __name__=='__main__':
    analyse(Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Downloads'/'Astros V5 routing.zip')
