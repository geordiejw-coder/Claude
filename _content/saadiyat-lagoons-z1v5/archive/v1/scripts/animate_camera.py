"""Gimbal path: C2 splines through metric key poses. 24 mm on a 36 mm-tall (9:16) gate = zero distortion.
Beats run on the brief's timecodes; DISS-frame dissolves join the beats that are not physically adjacent."""
import numpy as np, math
from scipy.interpolate import CubicSpline
from plan import *
DISS=10
Z=1.55;U=FF+1.55
# frame: (position), (look-at)
SHOTS=[
 ('entrance',0,62,[(0,(10.15,12.95,Z),(9.10,18.6,1.42)),(67,(10.0,14.35,Z),(9.55,18.9,1.40))]),
 ('formal_living',62,120,[(57,(12.05,11.75,Z),(14.6,6.2,1.18)),(125,(12.45,10.55,Z),(15.5,6.6,1.12))]),
 ('kitchen_to_living',120,525,[(115,(5.35,25.55,Z),(3.15,28.05,1.32)),(180,(5.72,25.60,Z),(4.15,29.2,1.30)),(240,(6.60,25.62,Z),(6.85,29.6,1.38)),(290,(7.72,25.78,Z),(9.4,29.2,1.55)),(335,(8.33,26.05,Z),(11.5,28.6,2.25)),(372,(8.55,26.5,Z),(12.2,28.7,3.55)),(412,(8.72,27.2,Z),(12.2,29.9,2.70)),(465,(9.25,28.6,Z),(14.0,32.2,1.55)),(530,(10.2,29.70,Z),(16.9,33.2,1.48))]),
 ('stairs',525,588,[(520,(7.95,21.20,1.70),(2.4,20.95,3.05)),(593,(4.95,21.28,3.10),(2.4,20.45,4.35))]),
 ('landing_office',588,645,[(583,(9.75,15.55,U),(16.5,14.05,FF+1.30)),(650,(11.75,14.75,U),(17.2,14.15,FF+1.25))]),
 ('master',645,810,[(640,(8.25,25.65,U),(6.1,30.3,FF+1.22)),(718,(7.95,26.55,U),(7.95,30.4,FF+1.32)),(810,(7.05,27.95,U),(6.78,31.5,FF+1.48))]),
]
def _path(keys):
    f=np.array([k[0] for k in keys],float);p=np.array([k[1] for k in keys],float);t=np.array([k[2] for k in keys],float)
    d=t-p;yaw=np.unwrap(np.arctan2(d[:,1],d[:,0]));pit=np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1]));Y=np.column_stack([p,yaw,pit])
    if len(keys)==2:
        def g(x):
            u=np.clip((x-f[0])/(f[1]-f[0]),0,1);e=.55*u+.45*(u*u*(3-2*u));return Y[0]+(Y[1]-Y[0])*e
        return g
    s=CubicSpline(f,Y,bc_type='clamped');return s
PATHS=[_path(s[3]) for s in SHOTS]
def shot_range(i):
    _,a,b,_=SHOTS[i];return (a if i==0 else a-DISS//2),(b if i==len(SHOTS)-1 else b+DISS//2)
def pose(i,f):return PATHS[i](f)
def jobs():
    """every (shot, frame) that needs a 3-D render"""
    return [(i,f) for i in range(len(SHOTS)) for f in range(*shot_range(i))]
def layers(f):
    """[(shot, weight)] for output frame f"""
    for i in range(1,len(SHOTS)):
        c=SHOTS[i][1]
        if c-DISS//2<=f<c+DISS//2:
            u=(f-(c-DISS//2)+.5)/DISS;u=u*u*(3-2*u);return [(i-1,1-u),(i,u)]
    for i,(n,a,b,_) in enumerate(SHOTS):
        if a<=f<b:return [(i,1.)]
def apply(cam,i,f):
    import mathutils
    x,y,z,yaw,pit=pose(i,f);d=mathutils.Vector((math.cos(yaw)*math.cos(pit),math.sin(yaw)*math.cos(pit),math.sin(pit)))
    cam.location=(x,y,z);cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
# per-shot exposure (stops, relative) - what a camera operator would ride between rooms
EXPOSURE={'entrance':.35,'formal_living':.5,'kitchen_to_living':.0,'stairs':.2,'landing_office':.55,'master':-.1}
def qa_motion():
    out=[]
    for i,s in enumerate(SHOTS):
        r=np.arange(*shot_range(i));P=np.array([pose(i,f) for f in r]);v=np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1)*FPS;w=np.degrees(np.abs(np.diff(P[:,3:],axis=0))).max(1)*FPS
        out.append((s[0],round(v.max(),2),round(w.max(),1)))
    return out
if __name__=='__main__':
    for q in qa_motion():print('%-18s peak %.2f m/s  %.1f deg/s'%q)
