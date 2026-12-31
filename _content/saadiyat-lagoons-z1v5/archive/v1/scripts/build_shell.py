"""Architectural shell from exact plan coordinates (metres). No furniture."""
import numpy as np, math
from plan import *
from lib import wall
P='plaster'

def glazing(M,axis,a0,a1,c,z0,z1,n,transom=(),t=.055,d=.09,mat='glass',slide=True):
    """Slim dark frames (n equal panes) with one sheet of glass. c = centre-line."""
    def b(m,s0,s1,zb,zt,dd=d,o=0):
        if axis=='x':M.box(m,s0,s1,c-dd/2+o,c+dd/2+o,zb,zt,.25)
        else:M.box(m,c-dd/2+o,c+dd/2+o,s0,s1,zb,zt,.25)
    b('frame',a0,a1,z0,z0+.035);b('frame',a0,a1,z1-t,z1)
    for i in range(n+1):
        s=a0+(a1-a0)*i/n;w=t if 0<i<n else t
        s0=min(max(s-w/2,a0),a1-w);b('frame',s0,s0+w,z0,z1)
    for z in transom:b('frame',a0,a1,z-t/2,z+t/2)
    if axis=='x':M.grid(mat,(a0,c,z0),(a1-a0,0,0),(0,0,z1-z0),9)
    else:M.grid(mat,(c,a0,z0),(0,a1-a0,0),(0,0,z1-z0),9)

def fins(M,axis,a0,a1,c,z0,z1,pitch=.15,w=.030,d=.040):
    n=int(round((a1-a0)/pitch))
    for i in range(n+1):
        s=a0+(a1-a0)*i/n
        if axis=='x':M.box('slat',s-w/2,s+w/2,c-d/2,c+d/2,z0,z1,.5)
        else:M.box('slat',c-d/2,c+d/2,s-w/2,s+w/2,z0,z1,.5)
    for z in (z0,(z0+z1)/2,z1-.05):
        if axis=='x':M.box('slat',a0,a1,c-.012,c+.012,z,z+.05,.5)
        else:M.box('slat',c-.012,c+.012,a0,a1,z,z+.05,.5)

def slab(M,x0,x1,y0,y1,floor='marble_floor'):          # GF ceiling + FF finish
    M.box({'z':'ceiling','*':P},x0,x1,y0,y1,GF_CEIL,GF_CEIL+.12,.12)
    M.box({'Z':floor,'*':'marble'},x0,x1,y0,y1,GF_CEIL+.12,FF,.06)
def roof(M,x0,x1,y0,y1):M.box({'z':'ceiling','*':'ext_white'},x0,x1,y0,y1,FF_CEIL,FF_CEIL+.35,.12)
def gap(M,x0,x1,y0,y1,z,sides='xXyY',w=.018):           # thin perimeter shadow gap
    e=.0015
    if 'x' in sides:M.box('gap',x0,x0+w,y0,y1,z-e,z,1.,faces='zX')
    if 'X' in sides:M.box('gap',x1-w,x1,y0,y1,z-e,z,1.,faces='zx')
    if 'y' in sides:M.box('gap',x0,x1,y0,y0+w,z-e,z,1.,faces='zY')
    if 'Y' in sides:M.box('gap',x0,x1,y1-w,y1,z-e,z,1.,faces='zy')
def skirt(M,axis,a0,a1,c,sg,z=0.,h=.08,t=.012):
    if axis=='x':M.box('skirting',a0,a1,min(c,c+sg*t),max(c,c+sg*t),z,z+h,.12)
    else:M.box('skirting',min(c,c+sg*t),max(c,c+sg*t),a0,a1,z,z+h,.12)
LIGHTS=[]                                               # (x,y,z,power scale) picked up by the bake
def spots(M,pts,z,rot=False):
    for x,y in pts:
        a,b=(.075,.15) if rot else (.15,.075)
        M.box('white',x-a,x+a,y-b,y+b,z-.004,z+.001,.2)
        for s in (-1,1):
            dx,dy=(0,s*.07) if rot else (s*.07,0)
            M.cyl('frame',(x+dx,y+dy,z-.0055),.046,.002,18,.0004);M.cyl('spot_disc',(x+dx,y+dy,z-.0068),.030,.0014,14,.0003)
        LIGHTS.append((x,y,z-.03,1.))
def oak_door(M,axis,s0,s1,c0,c1,z0=0,h=2.35,leaf=True):
    """oak lining + architrave around an opening in a wall c0..c1; closed oak leaf"""
    f=.07;e=.012
    def b(m,a0,a1,o0,o1,zb,zt,**k):
        if axis=='x':M.bx(m,a0,a1,o0,o1,zb,zt,r=.003,**k)
        else:M.bx(m,o0,o1,a0,a1,zb,zt,r=.003,**k)
    b('oak',s0-f+.03,s0+.03,c0-e,c1+e,z0,z0+h+.04);b('oak',s1-.03,s1+f-.03,c0-e,c1+e,z0,z0+h+.04);b('oak',s0-f+.03,s1+f-.03,c0-e,c1+e,z0+h-.03,z0+h+.04)
    if leaf:
        m=(c0+c1)/2;b('oak',s0+.032,s1-.032,m-.022,m+.022,z0+.006,z0+h-.032)
        for q in (-1,1):
            b('silver',s1-.13,s1-.115,m+q*.05-.006,m+q*.05+.006,z0+1.0,z0+1.012)
            b('silver',s1-.24,s1-.115,m+q*.058-.006,m+q*.058+.006,z0+1.0,z0+1.016)

def build(M):
    # ---- ground-floor slabs (one continuous 1200 x 1200 marble field)
    for r in ((2.3,14.,24.95,30.52),(2.3,9.24,19.05,24.95),(7.47,11.6,12.1,17.12),(7.47,9.24,17.12,19.05),(11.6,18.3,5.7,17.1)):
        M.box({'Z':'marble_floor','*':'ext_white'},*r,-.25,0,.05)
    # ---- ceilings / first-floor slabs
    slab(M,2.0,9.20,24.95,30.2,'parquet')
    M.box('ext_white',2.,9.37,30.2,31.35,GF_CEIL-.02,FF,.2)                               # balcony slab
    slab(M,2.0,7.10,22.0,24.95,'parquet');slab(M,7.10,9.20,19.05,24.95);slab(M,5.60,7.10,19.05,20.55)
    slab(M,7.47,11.6,14.80,19.05);slab(M,11.35,18.3,5.7,17.1)
    for r in ((2.,14.01,24.95,30.8),(2.,9.45,19.,24.95),(7.47,11.6,12.1,19.1),(2.,7.67,10.,19.),(11.35,18.6,5.4,22.)):roof(M,*r)
    # ---- rear wing walls
    KD=(4.97,8.58,0,3.02);LD=(9.47,12.48,0,3.02);HI=(9.47,12.48,3.9,6.5)
    wall(M,P,'x',2.3,14.01,30.25,30.55,0,GF_CEIL,(KD,LD))
    wall(M,P,'x',9.20,14.01,30.25,30.55,GF_CEIL,FF_CEIL,(HI,))
    wall(M,P,'x',9.18,14.01,24.95,25.25,0,FF_CEIL,((9.47,12.48,0,3.02),HI))
    M.box(P,13.71,14.01,24.95,30.55,0,FF_CEIL)
    M.box(P,2.3,2.61,22.0,30.55,0,GF_CEIL)
    wall(M,P,'x',2.3,7.67,24.95,25.25,0,GF_CEIL,((3.25,4.15,0,2.35),));oak_door(M,'x',3.25,4.15,24.95,25.25)
    M.box(P,9.20,9.37,25.25,30.25,GF_CEIL,FF_CEIL)
    glazing(M,'x',4.97,8.58,30.38,0,3.02,3);glazing(M,'x',9.47,10.99,30.38,0,3.02,1)                                                # living slider: right leaf slid open
    M.box('frame',10.99,12.48,30.335,30.425,-.0,.012,.3);M.box('frame',10.99,12.48,30.335,30.425,2.965,3.02,.3);M.box('frame',12.425,12.48,30.335,30.425,0,3.02,.3)
    M.box('frame',9.60,9.65,30.44,30.48,.02,2.97,.3);M.box('frame',11.05,11.10,30.44,30.48,.02,2.97,.3);M.grid('glass',(9.65,30.46,.03),(1.4,0,0),(0,0,2.93),9)
    glazing(M,'x',9.47,12.48,25.10,0,3.02,3)
    for c,o in ((30.38,.17),(25.10,-.17)):
        glazing(M,'x',9.47,12.48,c,3.9,6.5,2);fins(M,'x',9.44,12.51,c+o,3.75,6.65)
    # ---- corridor, stairs
    M.box(P,7.47,7.67,21.9,24.95,0,GF_CEIL)
    M.box(P,2.61,7.67,21.9,22.07,0,FF_CEIL)
    wall(M,P,'x',2.61,7.67,19.05,19.25,0,FF_CEIL,((2.75,3.65,0,2.35),));oak_door(M,'x',2.75,3.65,19.05,19.25)
    wall(M,P,'y',19.05,22.07,2.3,2.61,0,FF_CEIL,((19.40,21.76,2.52,6.45),))
    glazing(M,'y',19.40,21.76,2.40,2.52,6.45,1,(3.35,));fins(M,'y',19.37,21.79,2.22,2.45,6.5)
    glazing(M,'y',17.12,24.95,9.23,0,3.10,5,d=.10);M.box(P,9.18,9.45,17.0,24.95,3.10,GF_CEIL)
    M.box(P,9.20,9.45,19.0,25.9,FF,FF_CEIL)
    glazing(M,'x',9.18,11.35,17.12,0,3.10,2,d=.10);M.box(P,9.18,11.6,17.05,17.2,3.10,GF_CEIL)
    # lift wall with brushed-silver doors, both floors
    wall(M,P,'y',12.1,19.25,7.47,7.67,0,FF_CEIL,((17.25,18.35,0,2.2),(17.25,18.35,FF,FF+2.2)))
    for z in (0,FF):
        M.bx('brushed',7.55,7.59,17.25,17.797,z,z+2.2,r=.002);M.bx('brushed',7.55,7.59,17.803,18.35,z,z+2.2,r=.002)
        for a in (17.25,18.31):M.bx('silver',7.54,7.685,a,a+.04,z,z+2.2,r=.002)
        M.bx('silver',7.54,7.685,17.25,18.35,z+2.16,z+2.2,r=.002);M.bx('silver',7.67,7.678,18.55,18.63,z+1.0,z+1.16,r=.002)
    # oak store doors facing the stair on both floors
    for z,h in ((0,GF_CEIL),(FF,3.2)):
        for i in range(3):M.bx('oak',5.85+i*.595,5.85+i*.595+.589,19.25,19.275,z+.01,z+min(h,2.7),r=.002)
    # ---- entrance hall (double height at the door) and east wing
    wall(M,P,'x',7.47,11.6,12.08,12.33,0,FF_CEIL,((7.75,11.27,0,3.3),(7.75,11.27,3.6,6.5)))
    glazing(M,'x',7.75,11.27,12.2,0,3.3,3);glazing(M,'x',7.75,11.27,12.2,3.6,6.5,3)
    M.bx('charcoal_door',10.10,11.22,12.21,12.27,.04,3.24)
    EO=((5.95,7.15,0,3.02),(7.20,8.40,0,3.02),(12.65,14.75,0,3.02),(15.85,16.80,0,2.35))
    wall(M,P,'y',5.7,17.2,11.35,11.6,0,GF_CEIL,EO);oak_door(M,'y',15.85,16.80,11.35,11.6)
    glazing(M,'y',5.95,7.15,11.47,0,3.02,1);M.bx('charcoal_door',11.44,11.51,7.21,8.39,.01,3.01)
    M.bx('silver',11.53,11.55,8.18,8.21,.9,1.9)
    wall(M,P,'x',11.35,18.3,5.7,5.95,0,GF_CEIL,((11.6,15.2,0,3.02),));glazing(M,'x',11.6,15.2,5.82,0,3.02,3)
    wall(M,P,'y',5.7,17.2,18.0,18.3,0,GF_CEIL,((13.3,16.6,0,3.02),));glazing(M,'y',13.3,16.6,18.12,0,3.02,3)
    M.box(P,11.6,13.05,14.8,15.0,0,GF_CEIL);M.box(P,12.9,13.05,15.0,17.1,0,GF_CEIL);M.box(P,12.9,18.,16.9,17.1,0,GF_CEIL)
    M.box(P,12.9,13.05,10.95,12.95,0,GF_CEIL);M.box(P,13.05,18.,12.75,12.95,0,GF_CEIL);M.box(P,13.05,18.,10.95,11.1,0,GF_CEIL)
    # ---- first floor: master, closet passage, retreat, office
    z=FF
    M.box(P,2.0,2.3,22.07,30.5,z,FF_CEIL)
    wall(M,P,'x',2.0,9.37,30.2,30.5,z,FF_CEIL,((4.97,8.52,z,z+2.85),));glazing(M,'x',4.97,8.52,30.36,z,z+2.85,3)
    wall(M,P,'x',2.3,9.2,25.75,25.9,z,FF_CEIL,((7.40,8.60,z,z+2.85),))
    M.box('oak',7.25,7.40,22.07,25.75,z,FF_CEIL,swap=False);M.box('oak',8.60,8.75,22.07,25.9,z,FF_CEIL)
    wall(M,P,'x',7.1,9.2,21.95,22.12,z,FF_CEIL,((7.55,8.45,z,z+2.35),));oak_door(M,'x',7.55,8.45,21.95,22.12,z)
    for a,b in ((4.97,8.52),):                                                          # balcony guard
        M.grid('glass_guard',(2.6,31.25,z+.05),(6.7,0,0),(0,0,1.05),9);M.box('silver',2.6,9.3,31.225,31.275,z+1.10,z+1.13,.6)
    M.box(P,11.35,11.6,15.95,19.1,z,FF_CEIL);M.box(P,11.35,11.6,5.4,12.35,z,FF_CEIL)
    wall(M,P,'x',9.2,11.6,18.95,19.1,z,FF_CEIL,((9.5,11.3,z,z+2.9),));glazing(M,'x',9.5,11.3,19.02,z,z+2.9,2);fins(M,'x',9.5,11.3,19.2,z,z+2.95)
    M.box(P,11.35,18.57,15.95,16.1,z,FF_CEIL)
    wall(M,P,'x',11.35,18.57,12.2,12.35,z,FF_CEIL,((12.0,12.9,z,z+2.35),));oak_door(M,'x',12.0,12.9,12.2,12.35,z)
    wall(M,P,'y',12.2,16.1,18.27,18.57,z,FF_CEIL,((12.95,15.80,z,z+2.85),));glazing(M,'y',12.95,15.80,18.42,z,z+2.85,2);fins(M,'y',12.9,15.85,18.66,z-.1,z+3.)
    # ---- stairs: 22 risers of 163.6 mm, half landing against the finned window
    go=.279;R=RISER;yn0,yn1=20.70,21.90;ys0,ys1=19.25,20.45
    for i in range(14):
        x1=7.67-i*go;x0=x1-go;t=(i+1)*R
        M.box(P,x0,x1,yn0,yn1,0,t-.03,.1,faces='yX');M.bx('marble',x0-.002,x1+.022,yn0-.006,yn1,t-.034,t,r=.004,off=(i*.37,i*.61));M.box('marble',x0+.02,x1,yn0-.003,yn1,t-R,t-.034,.08,faces='X',off=(i*.3,.5))
    zl=15*R;M.box({'Z':'marble','z':P,'*':P},2.61,7.67-14*go,ys0,yn1,zl-.2,zl,.06);M.box('marble',7.67-14*go-.002,7.67-14*go+.02,yn0,yn1,zl-R,zl,.08)
    xs=7.67-14*go;g2=(5.60-xs)/6
    for i in range(6):
        x0=xs+i*g2;x1=x0+g2;t=zl+(i+1)*R
        M.bx('marble',x0-.022,x1+.002,ys0,ys1+.006,t-.034,t,r=.004,off=(i*.47,i*.21));M.box('marble',x0,x0+.03,ys0,ys1+.003,t-R,t-.034,.08,faces='xY')
        a,b=zl-.2+(i)*R,zl-.2+(i+1)*R
        for y,s in ((ys1,1),(ys0+.001,-1)):
            M.grid(P,(x0,y,a),((0,0,t-.034-a) if s>0 else (g2,0,R)),((g2,0,R) if s>0 else (0,0,t-.034-a)),.12,uv=lambda V:V[:,[0,2]])
        M.grid(P,(x0,ys0,a),(0,ys1-ys0,0),(g2,0,R),.12,uv=lambda V:V[:,[0,1]])
    for y,x0,x1,c in ((21.888,3.76,7.67,-1),):                                            # stepped marble skirting on the wall
        for i in range(14):M.box('marble',7.67-(i+1)*go,7.67-i*go+.02,y,21.9,(i+1)*R,(i+1)*R+.10+R*.3,.1,faces='yZX')
    # frameless guards, stand-off pins, slim silver rail
    def guard(p,q,h0=-.12,h1=.98,pins=True):
        p,q=np.array(p,float),np.array(q,float);L=np.linalg.norm((q-p)[:2]);n=max(1,int(round(L/1.25)));d=q-p;nv=np.cross(d,(0,0,1.));nv/=np.linalg.norm(nv)
        for i in range(n):
            a=p+d*(i/n+.004);b=p+d*((i+1)/n-.004)
            for o in (-.006,.006):M.grid('glass_guard',a+nv*o+(0,0,h0),b-a,(0,0,h1-h0),9)
            M.grid('glass_guard',a+nv*.006+(0,0,h1),-nv*.012,b-a,9)
            if pins:
                for f in (.2,.8):
                    for dz in (-.02,-.09):
                        c=a+(b-a)*f+(0,0,dz);M.tube('silver',[c-nv*.03,c+nv*.03],.017,12)
        M.tube('silver',[p+(0,0,h1+.02),q+(0,0,h1+.02)],.019,12)
    guard((7.62,20.665,R*.4+.05),(3.80,20.665,14*R+.05));guard((3.80,20.485,zl+.08),(5.62,20.485,FF+.04))
    guard((5.62,20.58,FF),(7.10,20.58,FF));guard((7.13,20.60,FF),(7.13,21.88,FF))
    guard((7.70,14.83,FF),(11.40,14.83,FF));guard((11.42,14.80,FF),(11.42,12.36,FF))
    # ---- shadow gaps, skirtings, twin downlights
    gap(M,2.61,9.2,25.25,30.25,GF_CEIL,'xyY');gap(M,9.37,13.71,25.25,30.25,FF_CEIL);gap(M,7.67,9.18,17.1,24.95,GF_CEIL,'xX');gap(M,7.67,11.35,14.8,17.1,GF_CEIL,'xXY')
    gap(M,11.6,18.,5.95,10.95,GF_CEIL);gap(M,11.6,12.9,10.95,14.8,GF_CEIL,'xXY');gap(M,13.05,18.,12.95,16.9,GF_CEIL)
    gap(M,2.3,9.2,25.9,30.2,FF_CEIL);gap(M,11.47,18.27,12.35,15.95,FF_CEIL,'XyY');gap(M,7.67,11.35,12.33,18.95,FF_CEIL);gap(M,2.61,7.67,19.25,21.9,FF_CEIL,'xyY')
    for a in (('x',4.2,7.67,25.25,1),('x',12.5,13.71,25.25,1),('y',25.25,30.25,13.71,-1),('x',12.5,13.71,30.25,-1),('x',8.6,9.45,30.25,-1),('y',21.9,24.95,7.67,1),
              ('y',12.33,17.2,7.67,1),('y',14.8,15.8,11.35,-1),('x',13.05,18.,10.95,-1),('y',5.95,10.95,18.,-1),('x',15.2,18.,5.95,1),('y',10.95,12.65,11.6,1),('x',11.6,13.05,14.8,-1),
              ('y',10.95,12.95,12.9,-1),('x',13.05,18.,12.95,1),('x',13.05,18.,16.9,-1),('y',8.45,10.95,11.6,1),('x',3.7,5.85,19.25,1)):skirt(M,*a)
    for a in (('y',25.9,30.2,2.3,1),('x',2.3,4.95,30.2,-1),('x',2.3,7.4,25.9,1),('y',25.9,30.2,9.2,-1),('x',11.6,18.27,15.95,-1),('x',12.95,18.27,12.35,1),('y',14.8,19.,7.67,1)):skirt(M,*a,z=FF)
    spots(M,[(3.6,29.5),(5.3,29.5),(8.4,29.5),(5.3,25.9),(8.4,25.9),(3.6,25.9)],GF_CEIL)
    spots(M,[(8.4,24.),(8.4,22.),(8.4,20.),(8.4,18.),(8.4,16.),(10.4,16.),(12.25,14.),(12.25,12.)],GF_CEIL,True)
    spots(M,[(12.6,10.),(14.8,10.3),(17.,10.3),(12.6,7.),(14.8,6.7),(17.,6.7),(14.,16.),(17.,16.),(14.,13.7),(17.,13.7)],GF_CEIL)
    spots(M,[(10.4,29.4),(12.6,29.4),(10.4,26.1),(12.6,26.1)],FF_CEIL)
    spots(M,[(3.6,29.3),(5.6,29.3),(7.8,29.3),(3.6,26.8),(7.9,26.8),(8.0,24.)],FF_CEIL)
    spots(M,[(12.6,15.3),(14.9,15.3),(17.2,15.3),(12.6,13.),(14.9,13.),(17.2,13.),(9.4,16.),(9.4,18.),(8.2,20.),(6.3,19.9),(6.7,21.3),(4.9,21.3),(3.2,20.6)],FF_CEIL,True)
