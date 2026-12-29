"""A4 paper mock-up sheets for the native V5 frustum and gussets. Millimetre scale."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from math import *
from pathlib import Path
root=Path(__file__).resolve().parent
p=Canvas(str(root/'flare_patterns.pdf'),pagesize=A4,invariant=1,pageCompression=1)
p.setTitle("Astros V5 | Airbrake paper patterns")
p.setAuthor("Astros CanSat")
ink='#112f43';grey='#4d6675';blue='#00786d';orange='#b64a17';light='#bccdd2'
def point(x,y):return x*mm,A4[1]-y*mm
def txt(x,y,s,size=9,color=ink,bold=False,centre=False):
    p.setFillColor(HexColor(color))
    p.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
    (p.drawCentredString if centre else p.drawString)(*point(x,y),s)
def path(seq,col=ink,w=.22,dash=(),closed=False):
    p.setStrokeColor(HexColor(col));p.setLineWidth(w*mm);p.setDash([i*mm for i in dash])
    line=p.beginPath();line.moveTo(*point(*seq[0]))
    for c in seq[1:]:line.lineTo(*point(*c))
    if closed:line.close()
    p.drawPath(line,stroke=1,fill=0);p.setDash([])
def header(num,title,cap):
    txt(12,13,'ASTROS     /     V5     /     RECOVERY',9,blue,True)
    txt(176,13,'0'+str(num)+'   /   02',9,grey,True)
    txt(12,23,title,19,ink,True)
    txt(12,30,cap,9,grey)
    path([(12,35),(198,35)],light,.25)
def footer():
    path([(12,269),(198,269)],light,.25)
    txt(12,276,'A4  /  PRINT AT 100%',9,orange,True)
    txt(12,282,'Check the bar in both directions before cutting.',8.7,grey)
    txt(12,287,'Net outlines only. Use a taped butt joint for the paper trial.',8.7,grey)
    path([(135,276),(185,276)],ink,.3)
    for x in range(135,186,10):path([(x,274),(x,278)],ink,.25)
    txt(160,284,'50 mm',9,ink,True,True)
    path([(193,274),(193,284)],ink,.3)
    for y in [274,284]:path([(191,y),(195,y)],ink,.25)
    txt(193,289,'10 mm',7,ink,True,True)
s=hypot(48,24);a0=radians(60)*48/s
ri=32*s/48;ro=80*s/48
header(1,'Six airbrake panels','One sector per bay. The solid edge is the cut line. The dashed creases are trial folds for a paper mock-up.')
for j in range(6):
    x=55+100*(j%2); top=42+66*(j//2); y=top+ro
    def pos(r,a):return (x+r*sin(a),y-r*cos(a))
    aa=[-a0/2+a0*i/240 for i in range(241)]
    path([pos(ro,a) for a in aa]+[pos(ri,a) for a in reversed(aa)],closed=True)
    for k in range(4):
        mid=-a0/2+a0*(k+.5)/4
        for d,col,ds in [(-1,blue,(1.5,1)),(1,orange,(.5,.8))]:
            path([pos(ri,mid),pos(ro,mid+d*pi/ro)],col,.15,ds)
    txt(x,top+16,'0'+str(j+1),10,ink,True,True)
    txt(x,top+23,'LIP',6,grey,True,True)
    txt(x,top+48,'ROOT',6,grey,True,True)
    for u in [-1,1]:
        a=u*(a0/2-.5/79*48/s)
        p.setStrokeColor(HexColor(orange));p.setLineWidth(.15*mm);p.circle(*point(*pos(79*s/48,a)),.29*mm)
txt(12,242,'Outer arc 83.776 mm     /     Inner arc 33.510 mm     /     Slant 53.666 mm     /     Sector 53.666 degrees',9,ink,True)
path([(12,250),(23,250)],blue,.26,(1.5,1));txt(26,251,'Valley fold',8.8,blue,True)
path([(67,250),(78,250)],orange,.26,(.5,.8));txt(81,251,'Mountain fold',8.8,orange,True)
txt(133,251,'Small circles mark stay ends.',8.5,grey)
txt(12,258,'Fold each pair together toward the root. Leave the six radial edges clear for the fin joins.',8.8,grey)
txt(12,263,'Join the curved panels first. Test a full opening and check the packed diameter in a 66 mm gauge.',8.8,grey)
footer();p.showPage()
header(2,'Fin gussets and root strip','The vertical edge bonds to the body. The long diagonal follows the panel. Dashed lines mark the fold bisectors.')
h=34.56;D=48*h/(s+h);H=h-(h-24)*h/(s+h)
for j in range(6):
    x=12+57*(j%3);y=84+53*(j//3)
    path([(x,y),(x,y-h),(x+48,y-24)],closed=True)
    path([(x,y),(x+D,y-H)],blue,.18,(1.5,1))
    txt(x+22,y-20,'F0'+str(j+1),9,ink,True,True)
    txt(x+48,y-26,'LIP',6,grey,True,True)
    txt(x+2.2,y-17,'ROOT',6,grey,True)
w=3;l=2*pi*32.1
path([(193,46),(193+w,46),(193+w,46+l),(193,46+l)],closed=True)
p.saveState();p.translate(*point(189,46+l));p.rotate(90)
p.setFont('Helvetica-Bold',8);p.setFillColor(HexColor(blue))
p.drawString(0,0,'PROPOSED ROOT STRIP    /    3.00 x 201.69 mm at R32.1    /    Butt joint, trim after trial wrap')
p.restoreState()
txt(12,153,'Assembly trial',13,ink,True)
for i,(a,b) in enumerate([
    ('01    Set the flare angle','Hold the inner rim at Z53 and the outer rim at Z77. The outside diameter is 160 mm.'),
    ('02    Fit one gusset per join','Set the body edge from Z53 to Z87.56. The crease reaches X18.803, Z30.423 from the bottom corner.'),
    ('03    Fold the panel upward','Bring the long diagonal onto the body edge. Wrap the folded gusset around the body.'),
    ('04    Route the stays in pairs','Place each pair at Z5, 12 degrees either side of the fin. Leave both sides of the 6.8 mm leg slot clear.'),
    ('05    Check the complete package','The ideal fold reaches Z106.67. Include seams, anchors, restraints and the lid in the gauge test.')]):
    y=164+i*17
    txt(12,y,a,9.6,blue,True);txt(12,y+5.6,b,8.55,grey)
txt(12,253,'PAPER FIT TRIAL ONLY',9.5,orange,True)
txt(12,259,'The strip and pleats are proposals. Test film recovery, fastener loads and snag clearance before flight use.',8.6,grey)
txt(12,264,'These layouts exclude lap joints, hems, hole allowances and manufacturing compensation.',8.6,grey)
footer();p.showPage();p.save()
print('Sector edge lengths',a0*ri,a0*ro,'leg',ro-ri,'strip',l)
assert abs(a0*ri*6-2*pi*32)<1e-8 and abs(a0*ro*6-2*pi*80)<1e-8
