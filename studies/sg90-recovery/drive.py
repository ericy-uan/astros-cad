"""SG90 cord travel and static torque sensitivity. Dimensions in mm, torque in N mm.
Only the SG90 stall value, V4 geometry and requested mechanism are design inputs.
Loads and efficiencies are hypothetical test points. No inferred magnetic force.
"""
from math import radians,degrees,cos,sin,hypot,pi,sqrt
import csv
from pathlib import Path
root=Path(__file__).resolve().parent
def save(f,a):
    with (root/f).open('w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=list(a[0]))
        w.writeheader()
        w.writerows(a)
cord=.4
hub=4.5+cord/2
drum=7.3+cord/2
travel=hub*radians(135)
start=radians(65)
post_radius=1.25+cord/2
guide=(drum+post_radius-post_radius*sin(start))/cos(start)
takeup=.55
servo=(travel+takeup)/drum
stall=1.8*98.0665
print('stroke mm, slack allowance mm, taut deg, worst travel deg, sector reserve deg',travel,takeup,degrees(travel/drum),degrees(servo),120-degrees(servo))
# Tangencies at the 25 degree flanged guide, upper and lower arcs in orthogonal planes.
print('drum tangent XY, line to floor, line to stop',drum*cos(start),drum*sin(start),10.5-hub-.2-2.5,10.5-hub-.2-4.7145)
assert degrees(servo)<120 and 10.5-hub-.2>4.7145
loads=[]
for torque in (2,5,8,10,15,20,25,30):
    for eff in (.5,.65,.8):
        tension=torque/hub
        req=tension*3*drum/eff
        loads.append(dict(per_leg_total_Nmm=torque,transmission_efficiency=eff,cord_tension_N=tension,servo_Nmm=req,stall_fraction=req/stall))
save('torque.csv',loads)
print('per-leg budget at 25% stall, 65% efficiency',.25*stall*.65*hub/(3*drum))
traj=[]
for i in range(541):
    t=i/4
    s=hub*radians(t)
    traj.append(dict(leg_deg=t,nominal_servo_deg=degrees(s/drum),take_up_mm=s,remaining_mm=travel-s))
save('travel.csv',traj)
# Folded centreline including both buried terminations. Hand-trim excess only after preload calibration.
routes=[]
A=(4*cos(2*pi/3),4*sin(2*pi/3),5.8)
P=(drum*cos(start),drum*sin(start),5.8)
def eye(t):return (guide-post_radius*cos(t),post_radius*(1-sin(t)),5.8)
Q=eye(start)
free_run=hypot(P[0]-Q[0],P[1]-Q[1])+post_radius*radians(25)+28-guide
length=hypot(A[0]-P[0],A[1]-P[1])+free_run+travel+hub-2.55
print('post centre x,y, free span, buried-to-buried chord and arc length mm',guide,post_radius,free_run,length)
for i in range(3):
    a=i*2*pi/3
    xyz=[('anchor',A),('drum tangent',P)]+[('fairlead',eye(radians(t))) for t in range(65,91)]
    xyz+=[('hub tangent',(28,0,5.8))]+[('wrap',(28+hub*sin(radians(t)),0,10.5-hub*cos(radians(t)))) for t in range(1,136)]
    xyz+=[('pot',(28+2.55/sqrt(2),0,10.5+2.55/sqrt(2)))]
    for name,(x,y,z) in xyz:
        routes.append(dict(leg=i+1,point=name,x=x*cos(a)-y*sin(a),y=x*sin(a)+y*cos(a),z=z))
save('cord_routes.csv',routes)
# The hub and shaft take up equal and opposite amounts of line throughout the swing.
for r in traj:
    wound=drum*radians(r['nominal_servo_deg'])
    remaining=hub*radians(135-r['leg_deg'])
    assert abs(wound+remaining-travel)<1e-9

# Symmetric transmission does not imply equal load sharing. Angles assume tension.
print('local ratio, index angle, shaft-side tip arc clearance',drum/hub,degrees(start),drum*(2*pi/3-servo))
print('line clearance at neighbouring tangent',drum*(1-cos(2*pi/3-servo))-cord)
assert drum*(1-cos(2*pi/3-servo))>cord
a=[]
for ts in [(5,5,5),(5,5,8),(5,5,15),(2,5,10)]:
    for etas in [(.65,)*3,(.70,.65,.55)]:
        loads=[t*drum/(hub*e) for t,e in zip(ts,etas)]
        a.append(dict(leg_Nmm=str(ts),efficiencies=str(etas),demand_Nmm=sum(loads),stall_percent=100*sum(loads)/stall,
                      **{f'power_share_{i+1}_pct':100*u/sum(loads) for i,u in enumerate(loads)}))
save('split.csv',a)
