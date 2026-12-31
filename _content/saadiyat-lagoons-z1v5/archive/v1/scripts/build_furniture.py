"""Furniture placed on the positions drawn in plans/*.png. Every piece is built from its own floor
datum (z=0 local) so nothing floats; qa_grounded() checks the footing heights."""
import numpy as np, math
from plan import *
FEET=[]
def foot(M,name,z):FEET.append((name,z,float(M.T[2,3])))

def leg(M,mat,x,y,z0,z1,r=.012,dx=0,dy=0):M.tube(mat,[(x+dx,y+dy,z0),(x,y,z1)],r,8)
def dining_chair(M,x,y,rz):
    with M.at(x,y,0,rz):        # faces +y
        foot(M,'dining chair',0);M.rbox('cognac',(0,0,.455),(.46,.46,.06),r=.025,k=3,puff=.12)
        with M.at(0,-.215,.43,0,9):M.rbox('cognac_weave',(0,0,.24),(.45,.035,.50),r=.016,k=2,step=.06)
        for a in (-1,1):
            for b in (-1,1):leg(M,'cognac',a*.19,b*.18,0,.43,.013,a*.015,b*.02)
def stool(M,x,y,rz,z=0):
    with M.at(x,y,z,rz):
        foot(M,'bar stool',0);M.rbox('linen_cream',(0,0,.68),(.44,.42,.09),r=.035,k=3,puff=.12);
        with M.at(0,-.20,.70,0,8):M.rbox('linen_cream',(0,0,.15),(.43,.06,.30),r=.028,k=3)
        for a in (-1,1):
            for b in (-1,1):leg(M,'bronze',a*.18,b*.17,0,.64,.010,a*.02,b*.02)
        for a in (-1,1):M.tube('bronze',[(a*.19,-.18,.22),(a*.19,.18,.22)],.007,8);M.tube('bronze',[(-.19,a*.18,.22),(.19,a*.18,.22)],.007,8)
def cushion(M,mat,x,y,z,w,h,t,rz=0,rx=0):
    with M.at(x,y,z,rz,rx):M.rbox(mat,(0,0,h/2),(w,t,h),r=t*.42,k=4,step=.06,puff=.35)
def barrel(M,mat,x,y,rz,plinth='bronze',s=1.):
    """swivel tub chair: curved shell with falling arms"""
    with M.at(x,y,0,rz,sc=s):
        foot(M,'tub chair',0);M.cyl(plinth,(0,0,0),.24,.06);M.lathe(mat,[(0,.06),(.30,.06),(.355,.10),(.36,.30),(.33,.40),(.2,.435),(0,.44)],seg=32)
        th=np.radians(np.linspace(-215,35,40));R=.375;p=np.stack([R*np.cos(th),R*np.sin(th),0*th],1)
        k=np.abs(np.linspace(-1,1,40));top=.74-.24*np.clip((k-.25)/.75,0,1)**1.6
        a=np.linspace(0,2*np.pi,17)[:-1];m=len(a);n=len(th);e=np.sqrt(np.clip(1-(np.clip(k-.90,0,1)/.10)**2,0.02,1))
        r=R+np.cos(a)[None]*.055*e[:,None];zc=(top+.12)/2;zh=(top-.12)/2
        pr=np.sign(np.sin(a))*np.abs(np.sin(a))**.55
        V=np.stack([r*np.cos(th)[:,None],r*np.sin(th)[:,None],zc[:,None]+zh[:,None]*pr[None]],-1)
        V=np.concatenate([V,V[:,:1]],1);N=np.cross(np.gradient(V,axis=0),np.gradient(V,axis=1));c=V[:,:-1].mean(1,keepdims=True)
        N*=np.sign(((V-c)*N).sum(-1).mean());i=np.arange(n*(m+1)).reshape(n,m+1);Q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
        M.add(mat,V.reshape(-1,3),N.reshape(-1,3),np.stack([np.repeat(th*R,m+1),V[...,2].ravel()],1),Q,eps=.012)
def flowers(M,x,y,z,r=.16,h=.30,cols=('flower_white',),vase='glass_smoke',n=26,leaf='leaf_dark'):
    g=M.rng;M.lathe(vase,[(0,0),(.05,0),(.065,.03),(.06,.12),(.045,.17),(.05,.18)],(x,y,z),20)
    d=g.normal(size=(n,3));d/=np.linalg.norm(d,axis=1,keepdims=True);d[:,2]=np.abs(d[:,2])*.8
    for i,q in enumerate(d):
        c=np.array([x,y,z+.17])+q*(r,r,h*.55)*(.65+.4*g.random())+(0,0,.03);M.tube('leaf_dark' if 0 else 'trunk',[(x,y,z+.1),tuple((c+(x,y,z+.17))/2+(0,0,.02)),tuple(c)],.0018,5)
        k=22;a=np.arange(k)*2.4;e=np.linspace(1.4,.05,k);D=np.stack([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)],1);N=np.stack([-np.cos(a)*np.sin(e),-np.sin(a)*np.sin(e),np.cos(e)],1);s=.034+.018*g.random()
        M.leaves(cols[i%len(cols)],np.tile(c,(k,1)),D,N,s,s*.85,bend=-.25)
    k=130;u=g.normal(size=(k,3));u/=np.linalg.norm(u,axis=1,keepdims=True);u[:,2]=np.abs(u[:,2])*.7-.15;M.leaves(leaf,np.array([x,y,z+.19])+u*(r,r,h*.4)*g.random((k,1)),u+g.normal(size=(k,3))*.3,u+(0,0,.7),.075,.028)
def place(M,x,y,z,fl=1):
    M.lathe('ceramic',[(0,.004),(.09,.004),(.135,.018),(.137,.022),(.09,.010),(0,.010)],(x,y,z),28);M.lathe('white',[(0,.012),(.06,.012),(.095,.026),(.097,.030),(.06,.018),(0,.018)],(x,y,z),28)
    g=M.rng;M.leaves('leaf_dark',np.tile((x,y,z+.03),(9,1))+g.normal(size=(9,3))*(.02,.03,.004),g.normal(size=(9,3))*(1,1,.1),np.tile((0,0,1.),(9,1)),.06,.018)
def halo(M,cx,cy,z,L,w,rz=0,tilt=0,bow=0,ceil=GF_CEIL):
    """slim bronze stadium ring, light on the inner/lower face, hung on hairline wires from a disc"""
    n=26;a=np.linspace(-np.pi/2,np.pi/2,n);r=w/2;s=L/2-r
    p=np.concatenate([np.stack([s+r*np.cos(a),r*np.sin(a)],1),np.stack([np.linspace(s,-s,14)[1:-1],np.full(12,r)],1),np.stack([-s-r*np.cos(a),-r*np.sin(a)],1),np.stack([np.linspace(-s,s,14)[1:-1],np.full(12,-r)],1)])
    P=np.column_stack([p,bow*(p[:,0]/(L/2))**2])
    with M.at(cx,cy,z,rz,0,tilt):
        M.sweep('bronze',P,[(-.012,-.02),(.012,-.02),(.012,.02),(-.012,.02)],closed=True,smooth=False)
        c=P.copy();c[:,:2]*=(1-.024/w);M.sweep('led',c*(1,1,1),[(-.004,-.015),(.004,-.015),(.004,.011),(-.004,.011)],closed=True,smooth=False)
        W=[(M.T@np.array([sx*s,sy*r,bow*(s/(L/2))**2+.02,1]))[:3] for sx in(-1,1) for sy in (-1,1)]
    T=M.T;M.T=np.eye(4)
    for q in W:M.tube('silver',[q,(q[0]*.55+cx*.45,q[1]*.55+cy*.45,ceil)],.0012,5)
    M.cyl('bronze',(cx,cy,ceil-.035),.17,.034,40);M.T=T
def sofa_run(M,mat,x,y,rz,w,d=.98,n=2,arm=(1,1),sh=.42,bh=.76,cmat=None,extra=()):
    """run along local +x, back on local -y; x,y = back-left corner"""
    with M.at(x,y,0,rz):
        foot(M,'sofa',0)
        for a in (.1,w-.1):
            for b in (.1,d-.1):M.cyl('frame',(a,b,0),.02,.09,12)
        M.bx(mat,0,w,0,d,.08,.27,r=.03,k=3);M.bx(mat,0,w,0,.20,.2,bh-.08,r=.06,k=4)
        a0,a1=(.17 if arm[0] else 0),(w-.17 if arm[1] else w)
        if arm[0]:M.bx(mat,0,.19,0,d,.2,.58,r=.06,k=4)
        if arm[1]:M.bx(mat,w-.19,w,0,d,.2,.58,r=.06,k=4)
        for i in range(n):
            l=(a1-a0)/n;M.rbox(mat,(a0+l*(i+.5),.18+(d-.16)/2,.355),(l-.008,d-.16,.18),r=.055,k=4,puff=.12);cushion(M,mat,a0+l*(i+.5),.29,.42,l-.03,bh-.40,.19,rx=9)
        for (cx,m,rr) in extra:cushion(M,m,cx,.47,.45,.44,.40,.15,rz=rr,rx=16)
def round_table(M,x,y,r,h,top='grey_marble',base='bronze',z=0,t=.02):
    with M.at(x,y,z):foot(M,'side table',0);M.cyl(base,(0,0,0),r*.62,.012);M.cyl(base,(0,0,0),.02,h-.01);M.cyl(top,(0,0,h-t),r,t,40,.004)
def rug(M,mat,x0,x1,y0,y1,z=0,h=.014):M.rbox(mat,((x0+x1)/2,(y0+y1)/2,z+h/2),(x1-x0,y1-y0,h),r=.005,k=1,step=.05,off=(-x0,-y0))
def books(M,x,y,z,n=3,rz=0):
    with M.at(x,y,z,rz):
        q=0
        for i in range(n):t=.018+.012*M.rng.random();M.rbox(('book2','book','white')[i%3],(0,0,q+t/2),(.27-.02*i,.20-.012*i,t),r=.002,k=1);q+=t

def kitchen(M):
    X=2.61;hb=.88;ct=.92
    M.bx('black',X,X+.55,25.27,30.23,0,.10)                                     # recessed plinth
    for a,b in ((25.27,25.86),(25.866,26.46),(29.03,29.62),(29.626,30.23)):M.bx('oak',X,X+.63,a,b,.10,3.10,r=.002)
    for a in (25.86,29.62):M.bx('bronze',X+.632,X+.64,a-.035,a-.028,1.0,1.5,r=.002);M.bx('bronze',X+.632,X+.64,a+.034,a+.041,1.0,1.5,r=.002)
    M.bx('oak',X,X+.58,26.46,29.03,.10,hb-.03,r=.001);n=4
    for i in range(n):
        a=26.462+i*2.566/n;b=a+2.566/n-.004;M.bx('oak',X+.58,X+.60,a,b,.10,.62,r=.0015);M.bx('oak',X+.58,X+.60,a,b,.626,hb-.03,r=.0015)
    M.bx('calacatta',X,X+.63,26.462,29.028,hb,ct,r=.003,off=(.4,.2));M.box('calacatta',X,X+.012,26.462,29.028,ct,1.55,.08,faces='X',off=(1.1,.3))
    # uppers: oak frame, smoked glass, shelves with crockery, LED strip under
    z0,z1=1.55,3.06;D=.37;M.bx('oak',X,X+D-.02,26.462,29.028,z0,z0+.02,r=.001);M.bx('oak',X,X+D-.02,26.462,29.028,z1-.02,z1,r=.001);M.box('oak',X,X+.01,26.462,29.028,z0,z1,.12,faces='X')
    for i in range(n+1):y=26.462+i*2.566/n;M.bx('oak',X,X+D-.02,max(y-.009,26.462),min(y+.009,29.028),z0,z1,r=.001)
    for z in (2.05,2.55):M.bx('oak',X+.01,X+D-.04,26.47,29.02,z-.009,z+.009,r=.001)
    for i in range(n):
        a=26.464+i*2.566/n;b=a+2.566/n-.005;w=.05;x=X+D
        for q in ((a,a+w,z0,z1),(b-w,b,z0,z1),(a+w,b-w,z0,z0+w),(a+w,b-w,z1-w,z1)):M.bx('oak',x-.02,x,*q,r=.0015,swap=q[1]-q[0]>.1)
        M.grid('glass_smoke',(x-.01,a+w,z0+w),(0,b-a-2*w,0),(0,0,z1-z0-2*w),9)
        for z in (z0+.02,2.059,2.559):
            for j in range(3):
                y=a+.13+j*.19;k=int(M.rng.integers(0,3))
                if k==0:
                    for t in range(4):M.lathe('ceramic',[(0,0),(.05,.002),(.085,.012+0),(.086,.016),(0,.008)],(X+.17,y,z+t*.011),18)
                elif k==1:M.lathe('white',[(0,0),(.025,0),(.055,.03),(.07,.065),(.066,.065),(.05,.032),(0,.008)],(X+.18,y,z),18)
                else:
                    for t in (0,.085):M.lathe('ceramic',[(0,0),(.03,0),(.036,.03),(.036,.085),(.033,.085),(.032,.01),(0,.006)],(X+.13+t,y,z),14)
    M.box('led',X+.05,X+.065,26.5,28.99,z0-.008,z0-.001,1.);M.bx('plaster',X,X+.66,25.25,30.25,3.10,3.4,r=.001)
    M.bx('screen',X+.09,X+.55,27.9,28.7,ct,ct+.006,r=.002);M.lathe('silver',[(0,0),(.09,0),(.095,.02),(.08,.11),(.045,.15),(0,.155)],(X+.24,28.45,ct+.006),24)
    M.lathe('ceramic',[(0,0),(.05,0),(.055,.15),(.05,.17),(0,.17)],(X+.16,26.75,ct),20);M.lathe('ceramic',[(0,0),(.042,0),(.045,.11),(.04,.12),(0,.12)],(X+.16,26.89,ct),20);M.bx('dark_wood',X+.03,X+.055,27.1,27.42,ct,ct+.42,r=.006)
    # waterfall island
    x0,x1,y0,y1=3.99,4.97,26.35,29.10;foot(M,'island',0)
    M.bx('calacatta',x0,x1,y0,y1,.88,.92,r=.002,off=(0,.6));M.bx('calacatta',x0,x1,y0,y0+.04,0,.881,r=.002,off=(.1,1.4));M.bx('calacatta',x0,x1,y1-.04,y1,0,.881,r=.002,off=(.7,1.1))
    M.bx('oak',x0+.03,x1-.32,y0+.04,y1-.04,.08,.88,r=.001);M.bx('black',x0+.07,x1-.36,y0+.04,y1-.04,0,.08)
    for i in range(1,5):y=y0+.04+i*(y1-y0-.08)/5;M.box('gap',x0+.0285,x0+.031,y-.0015,y+.0015,.09,.87,1.);M.box('gap',x1-.3205,x1-.3185,y-.0015,y+.0015,.09,.87,1.)
    M.box('black',4.20,4.60,28.15,28.75,.915,.9215,.1);M.box('screen',4.215,4.585,28.165,28.735,.90,.9217,.1)
    t=np.linspace(0,np.pi,12);M.tube('bronze',np.vstack([[(4.66,28.45,.92),(4.66,28.45,1.17)],np.stack([4.58+.08*np.cos(t),0*t+28.45,1.20+.08*np.sin(t)],1),[(4.50,28.45,1.13)]]),.011,12)
    flowers(M,4.45,26.95,.92,.20,.40,('flower_plum','flower_white','flower_plum'),n=22);M.lathe('dark_wood',[(0,0),(.09,0),(.15,.045),(.155,.055),(.14,.05),(.08,.012),(0,.012)],(4.45,27.62,.92),28)
    for y in (27.0,27.72,28.44):stool(M,5.12,y,90)
def dining(M):
    rug(M,'rug_grey',5.72,8.02,26.12,29.55);cx,cy=6.87,27.75
    L,w=2.72,1.04;a=np.linspace(0,2*np.pi,72,endpoint=False);e=.42
    # honed grey marble top, soft super-ellipse, on two fluted drums
    px=np.sign(np.cos(a))*np.abs(np.cos(a))**e*w/2;py=np.sign(np.sin(a))*np.abs(np.sin(a))**(e*.75)*L/2
    foot(M,'dining table',.014)
    rr=[(q,.775) for q in np.linspace(0,.94,15)]+[(.985,.775),(1.,.768),(1.,.742),(.98,.735),(.6,.735),(0,.735)];k=len(rr)
    V=np.concatenate([np.stack([cx+px*f,cy+py*f,np.full(72,z)],1) for f,z in rr]);nz=np.array([1]*16+[.5,-.3,-1,-1,-1.]);nr=np.array([0]*16+[1,1,0,0,0.])
    n2=np.stack([px/(w/2)**2,py/(L/2)**2],1);n2/=np.linalg.norm(n2,axis=1,keepdims=True)
    N=np.concatenate([np.column_stack([n2*nr[j],np.full(72,nz[j])]) for j in range(k)]);i=np.arange(k*72).reshape(k,72);j2=np.roll(i,-1,1)
    M.add('grey_marble',V,N,V[:,:2],np.stack([i[:-1],i[1:],j2[1:],j2[:-1]],-1).reshape(-1,4))
    for y in (cy-.72,cy+.72):M.lathe('dark_wood',[(0,.014),(.25,.014),(.25,.735)],(cx,y,0),40)
    for i in range(4):
        y=cy-.99+i*.66;dining_chair(M,cx-.70,y,-90);dining_chair(M,cx+.70,y,90);place(M,cx-.30,y,.775);place(M,cx+.30,y,.775)
    flowers(M,cx,cy+.05,.775,.20,.34,n=30,vase='ceramic')
    for y,h in ((cy-.42,.10),(cy-.52,.07),(cy+.55,.09)):M.cyl('candle',(cx+.02,y,.775),.033,h,18);M.ball('flame',(cx+.02,y,.775+h+.012),.005,8,2.)
    halo(M,6.72,26.98,2.02,1.45,.62,82,5,.0);halo(M,7.02,28.50,2.14,1.45,.62,98,-7,.0)
def living(M):
    rug(M,'rug_pale',9.62,13.15,25.62,29.95)
    sofa_run(M,'linen_grey',9.55,28.35,-90,2.95,n=2,arm=(1,0),extra=((.55,'linen_dark',8),(1.6,'linen_grey',-10)))
    sofa_run(M,'linen_grey',12.95,25.42,180,2.42,n=2,arm=(1,0),extra=()) if 0 else None
    with M.at(0,0,0):
        sofa_run(M,'linen_grey',10.50,25.40,0,2.45,n=2,arm=(0,1),extra=((.6,'linen_dark',-8),(1.75,'pale_blue',10)))
    barrel(M,'pale_blue',11.22,29.24,165,'white');barrel(M,'pale_blue',12.26,29.24,190,'white')
    for m,x,y in (('linen_dark',11.22,29.38),('linen_dark',12.26,29.38)):cushion(M,m,x,y,.43,.38,.32,.13,rx=-14)
    foot(M,'coffee table',.014);M.rbox('blue_table',(11.75,27.35,.36),(1.15,1.05,.05),r=.024,k=3)
    for a in (-1,1):
        for b in (-1,1):M.cyl('blue_table',(11.75+a*.36,27.35+b*.32,.014),.045,.33,20)
    books(M,11.5,27.2,.385,3,15);flowers(M,11.98,27.52,.385,.11,.24,n=9,vase='ceramic');M.lathe('bronze',[(0,0),(.07,0),(.12,.03),(.122,.036),(.06,.01),(0,.01)],(11.72,27.66,.385),24)
    round_table(M,13.05,29.45,.20,.46,'bronze','bronze')
    # wall-hung oak media unit + screen on the feature wall
    X=13.71;M.bx('oak',X-.42,X,26.0,29.35,.30,.335,r=.002,swap=True);M.bx('oak',X-.42,X,26.0,29.35,.62,.655,r=.002,swap=True)
    for y in (26.0,26.75,28.0,28.7,29.317):M.bx('oak',X-.42,X,y,y+.033,.335,.62,r=.001)
    M.bx('blue_table',X-.41,X-.39,26.79,27.99,.34,.615,r=.001);M.box('oak',X-.012,X-.001,26.0,29.35,.3,.655,.12,faces='x')
    M.bx('screen',X-.055,X-.012,26.95,28.45,1.02,1.88,r=.004);books(M,X-.2,28.3,.335,3,80);M.lathe('ceramic',[(0,0),(.05,0),(.09,.08),(.07,.17),(.03,.21),(.035,.23)],(X-.2,29.0,.655),24);M.lathe('white',[(0,0),(.04,0),(.065,.06),(.02,.15),(.025,.17)],(X-.22,29.18,.655),24)
    books(M,X-.2,26.35,.655,2,85);M.lathe('ceramic',[(0,0),(.06,0),(.08,.07),(.06,.13),(0,.14)],(X-.2,26.4,.335),20)
def curtains(M):
    z=GF_CEIL-.01;q=30.13
    for a,b,s in ((4.55,5.12,1),(8.62,9.42,2),(12.50,13.10,3)):M.curtain('drape',(a,q),(b,q),.012,z,.045,.12,s)
    M.curtain('sheer',(5.10,30.19),(5.55,30.19),.012,z,.03,.10,5)
    M.curtain('drape',(12.50,25.37),(13.05,25.37),.012,z,.045,.12,6)
    M.curtain('drape',(9.40,16.96),(9.74,16.96),.012,z,.04,.12,7);M.curtain('sheer',(9.70,16.98),(10.02,16.98),.012,z,.03,.10,8)   # courtyard window
    for a,b,s in ((11.70,12.28,9),(14.75,15.75,10)):M.curtain('drape',(a,6.07),(b,6.07),.012,z,.045,.13,s)
    M.curtain('drape',(11.70,6.0),(11.70,6.40),.012,z,.03,.13,11)
    for a,b,s in ((13.2,13.7,12),(16.2,16.75,13)):M.curtain('drape',(17.88,a),(17.88,b),.012,z,.04,.13,s)
    zz=FF_CEIL-.01
    M.curtain('sheer',(4.2,30.06),(6.05,30.06),FF+.012,zz,.045,.13,14);M.curtain('sheer',(7.55,30.06),(9.0,30.06),FF+.012,zz,.045,.13,15)
    M.curtain('drape',(8.85,30.10),(9.17,30.10),FF+.012,zz,.035,.09,20);M.curtain('drape',(3.95,30.12),(4.35,30.12),FF+.012,zz,.035,.10,21)
    for a,b,s,m in ((12.42,13.05,16,'drape'),(13.0,13.3,17,'sheer'),(15.35,15.90,18,'drape'),(15.1,15.4,19,'sheer')):M.curtain(m,(18.12,a),(18.12,b),FF+.012,zz,.045,.12,s)
def entrance(M):
    M.bx('oak',7.69,8.05,13.1,14.5,.70,.75,r=.004);[M.bx('oak',7.70,8.04,y,y+.05,0,.70,r=.003) for y in (13.15,14.4)];foot(M,'console',0)
    flowers(M,7.87,13.4,.75,.13,.3,n=12,vase='ceramic');M.lathe('bronze',[(0,0),(.09,0),(.15,.04),(.152,.046),(.08,.012),(0,.012)],(7.87,13.95,.75),28);M.bx('art',7.672,7.70,13.2,14.35,1.25,2.4,r=.003,off=(-13.2,-1.25))
def formal(M):
    rug(M,'rug_dark',12.45,17.35,6.45,10.45);sofa_run(M,'taupe',13.55,10.90,0,0) if 0 else None
    # L-sofa on north and east walls
    with M.at(17.95,10.92,0,180):sofa_run(M,'taupe',0,0,0,4.2,n=3,arm=(0,1),extra=((1.4,'linen_cream',8),(2.5,'book',-6) if 0 else (2.5,'taupe',-6),(3.6,'linen_cream',10)))
    with M.at(17.95,7.55,0,90):sofa_run(M,'taupe',0,0,0,2.38,n=2,arm=(1,0),extra=((.6,'linen_cream',-8),(1.7,'blush',8)))
    barrel(M,'blush',14.15,6.95,0,'dark_wood',1.08);barrel(M,'blush',15.35,6.95,0,'dark_wood',1.08);round_table(M,16.05,6.75,.19,.56,'copper','copper');round_table(M,13.45,7.0,.17,.50,'copper','copper')
    barrel(M,'linen_dark',13.0,8.25,-90,'frame');barrel(M,'linen_dark',13.0,9.25,-90,'frame')
    foot(M,'coffee table',.014);M.lathe('grey_marble',[(0,.35),(.50,.35),(.515,.338),(.515,.315),(.50,.305),(0,.305)][::-1],(14.95,8.6,0),48);M.lathe('dark_wood',[(0,.014),(.33,.014),(.33,.305)],(14.95,8.6,0),40)
    flowers(M,14.9,8.68,.35,.14,.28,n=12,vase='ceramic');books(M,15.2,8.42,.35,3,30);round_table(M,15.72,8.15,.24,.44,'copper','copper')
    with M.at(17.55,6.45,0):foot(M,'floor lamp',0);M.cyl('copper',(0,0,0),.14,.02);M.tube('copper',[(0,0,0),(0,0,1.55)],.010,10);M.lathe('copper',[(.02,1.60),(.20,1.53),(.21,1.52),(.19,1.525),(.02,1.58)],(0,0,0),32);M.ball('bulb',(0,0,1.51),.028)
    M.bx('art',15.0,16.15,10.915,10.945,1.35,2.5,r=.003,off=(-15.0,-1.35))
def formal_dining(M):
    rug(M,'rug_grey',13.6,17.4,13.3,16.4);cx,cy=15.5,14.85;foot(M,'formal dining table',.014);M.rbox('calacatta',(cx,cy,.75),(2.8,1.1,.04),r=.012,k=2);[M.bx('dark_wood',cx+a-.05,cx+a+.05,cy-.4,cy+.4,.014,.73) for a in (-.95,.95)]
    for i in range(4):
        x=cx-1.02+i*.68;dining_chair(M,x,cy+.78,180);dining_chair(M,x,cy-.78,0)
    flowers(M,cx,cy,.77,.2,.34,n=20,vase='ceramic');halo(M,cx,cy,2.0,1.8,.5,0,0)
def office(M):
    with M.at(0,0,FF):
        rug(M,'rug_navy',14.0,17.3,12.95,15.0)
        with M.at(17.95,15.9,0,180):sofa_run(M,'linen_white',0,0,0,3.45,n=3,arm=(1,1),d=.95,extra=((.6,'linen_white',8),(2.9,'linen_white',-9),(1.8,'linen_cream',4)))
        M.bx('linen_white',17.0,17.92,13.65,15.0,.10,.42,r=.06,k=4,puff=.05)
        foot(M,'coffee table',.014);M.bx('screen',14.95,16.35,13.75,14.45,.34,.375,r=.006);[leg(M,'silver',x,y,.014,.34,.014) for x in (15.05,16.25) for y in (13.85,14.35)]
        flowers(M,15.5,14.1,.375,.10,.2,n=9,vase='ceramic');books(M,15.95,14.15,.375,2,10)
        # tub chair on slim legs
        with M.at(13.35,13.75,0,-80):
            foot(M,'lounge chair',0);[leg(M,'dark_wood',a*.22,b*.2,0,.34,.016,a*.03,b*.03) for a in(-1,1) for b in(-1,1)]
        with M.at(0,0,.0):barrel(M,'linen_cream',13.35,13.75,-80,'dark_wood',.98)
        # white marble TV wall: panel, floating bench, shelves
        Y=12.35;M.bx('calacatta',14.2,16.9,Y,Y+.05,.30,1.95,r=.003,off=(.5,.1));M.bx('calacatta',14.0,17.1,Y,Y+.40,.30,.42,r=.003);M.bx('screen',14.5,15.9,Y+.052,Y+.085,.82,1.62,r=.003)
        for z in (.95,1.35):M.bx('calacatta',16.05,16.85,Y+.05,Y+.27,z,z+.03,r=.002)
        books(M,16.3,Y+.16,.98,3,5);shrub_pot(M,16.55,Y+.17,1.38);M.lathe('ceramic',[(0,0),(.05,0),(.08,.07),(.05,.15),(.055,.16)],(16.65,Y+.17,.98),20);books(M,14.4,Y+.2,.42,3,0)
        M.bx('art',14.75,15.9,15.915,15.945,1.25,2.35,r=.003,off=(-14.75,-1.25))
        M.cyl('white',(13.75,15.45,0),.13,.03);M.tube('copper',[(13.75,15.45,.03),(13.75,15.45,1.75),(14.25,15.45,1.78)],.009,8);M.lathe('copper',[(.03,1.74),(.075,1.60),(.07,1.60),(.02,1.73)],(14.25,15.45,0),20);M.ball('bulb',(14.25,15.45,1.63),.022);foot(M,'arc lamp',0)
        # smoked-globe chandelier
        c=np.array([14.6,14.1,2.62]);M.cyl('black',(c[0],c[1],3.17),.065,.03);M.tube('black',[(c[0],c[1],3.17),tuple(c)],.010,8);M.cyl('black',(c[0],c[1],c[2]-.10),.035,.16)
        for i in range(10):
            a=i*2*np.pi/10;r=.52 if i%2 else .40;z=c[2]-(.02 if i%2 else .14);e=(c[0]+r*np.cos(a),c[1]+r*np.sin(a),z);M.tube('black',[(c[0],c[1],c[2]-.03),((c[0]+e[0])/2,(c[1]+e[1])/2,c[2]+.0),e],.006,6);M.ball('glass_globe',(e[0],e[1],e[2]-.075),.075,18);M.cyl('black',(e[0],e[1],e[2]-.02),.02,.03,12);M.ball('bulb',(e[0],e[1],e[2]-.06),.016,8)
        # retreat bench on the landing side
        M.bx('taupe',10.55,11.15,16.3,17.9,.12,.42,r=.06,k=4);M.bx('taupe',11.0,11.3,16.3,17.9,.12,.78,r=.07,k=4);foot(M,'bench',0);M.bx('frame',10.6,11.2,16.4,17.8,0,.12)
def shrub_pot(M,x,y,z):
    M.lathe('dark_wood',[(0,0),(.05,0),(.065,.09),(.06,.09),(0,.08)],(x,y,z),20);g=M.rng;k=260;u=g.normal(size=(k,3));u/=np.linalg.norm(u,axis=1,keepdims=True);u[:,2]=np.abs(u[:,2]);M.leaves('leaf',np.array([x,y,z+.09])+u*(.10,.10,.13)*g.random((k,1))**.4,u+g.normal(size=(k,3))*.4,u+(0,0,.6),.045,.025)
def master(M):
    with M.at(0,0,FF):
        rug(M,'rug_master',4.15,8.05,26.55,29.65)
        # upholstered bed on the south wall
        x0,x1,y0=4.35,6.35,25.93;foot(M,'bed',0);M.bx('linen_cream',2.9,7.2,25.905,25.97,0,1.25,r=.02,k=2);[M.bx('gap',2.9+i*.86-.003,2.9+i*.86+.003,25.969,25.972,.0,1.24,r=.0005) for i in range(1,5)]
        M.bx('taupe',x0,x1,y0+.04,y0+2.15,.10,.34,r=.03,k=3);M.bx('dark_wood',x0+.15,x1-.15,y0+.15,y0+2.0,0,.11);M.bx('white',x0+.02,x1-.02,y0+.05,y0+2.12,.32,.56,r=.09,k=4,puff=.05)
        M.rbox('linen_white',((x0+x1)/2,y0+1.42,.46),(2.08,1.46,.30),r=.085,k=4,step=.07,puff=.07,wob=.007);M.rbox('taupe',((x0+x1)/2,y0+1.72,.47),(2.11,.62,.315),r=.085,k=4,step=.07,puff=.07,wob=.006);M.rbox('navy',((x0+x1)/2,y0+1.28,.475),(2.105,.26,.315),r=.085,k=4,step=.07,puff=.07,wob=.006)
        for x in (4.87,5.83):cushion(M,'linen_white',x,y0+.20,.56,.78,.46,.20,rx=18);cushion(M,'linen_cream',x,y0+.38,.57,.62,.42,.18,rx=20)
        cushion(M,'navy',5.35,y0+.54,.58,.55,.32,.14,rx=22)
        M.bx('taupe',4.55,6.15,28.25,28.75,.36,.50,r=.05,k=3,puff=.05);[leg(M,'dark_wood',x,y,.014,.37,.016) for x in(4.7,6.0) for y in(28.33,28.67)];foot(M,'bench',.014)
        for x in (3.65,6.72):M.bx('oak',x,x+.55,25.98,26.42,.12,.50,r=.004);M.bx('oak',x+.05,x+.5,26.0,26.38,0,.12,r=.002);M.lathe('ceramic',[(0,0),(.06,0),(.075,.10),(.03,.19),(.012,.2),(.012,.24)],(x+.27,26.17,.50),24);M.lathe('drape',[(.11,.22),(.15,.44)],(x+.27,26.17,.50),32);M.ball('bulb',(x+.27,26.17,.82),.03)
        # floating veined-marble console, dark-glass screen, bronze mirror strip
        X=9.2;M.bx('calacatta',X-.48,X,26.05,29.62,.50,.54,r=.002,off=(.9,.0));M.bx('calacatta',X-.48,X-.46,26.05,29.62,.30,.501,r=.002,off=(.2,.4));M.bx('oak',X-.46,X,26.07,29.60,.30,.50,r=.002,swap=True)
        M.bx('screen',X-.05,X-.012,26.55,28.35,.92,1.96,r=.004);M.bx('bronze',X-.012,X-.001,28.75,29.72,.54,3.12,r=.002)
        for y,h in ((29.1,.10),(29.25,.14),(29.36,.08)):M.cyl('frame',(X-.25,y,.54),.035,h,20);M.ball('flame',(X-.25,y,.54+h+.008),.004,8,2)
        books(M,X-.25,28.72,.54,2,85);flowers(M,X-.24,26.5,.54,.11,.24,n=9,vase='ceramic')
        # houndstooth-tone armchair by the window
        with M.at(2.98,29.2,0,-125):
            foot(M,'armchair',0);M.rbox('navy',(0,.02,.36),(.66,.66,.16),r=.06,k=4,puff=.12)
            with M.at(0,-.30,.36,0,14):M.rbox('navy',(0,0,.27),(.70,.13,.58),r=.055,k=4,puff=.2)
            for a in (-1,1):
                M.bx('dark_wood',a*.37-.02,a*.37+.02,-.32,.32,.52,.55,r=.006);[leg(M,'dark_wood',a*.37,b*.28,0,.53,.015,0,b*.03) for b in(-1,1)]
            cushion(M,'pale_blue',0,-.14,.43,.42,.36,.13,rx=16)
        round_table(M,3.62,29.35,.2,.48)
def build(M):
    for f in (kitchen,dining,living,curtains,entrance,formal,formal_dining,office,master):f(M)
def qa_grounded():
    ok={0.,.014,round(FF,3),round(FF+.014,3)};bad=[f for f in FEET if round(f[1]+f[2],3) not in ok];assert not bad,bad;return len(FEET)
