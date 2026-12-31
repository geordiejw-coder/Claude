"""Rear garden, courtyard, pod, boundary wall and context. There is NO water anywhere:
qa_no_pool() asserts it on the finished model."""
import numpy as np, math
from plan import *
from build_shell import glazing, fins

def _unit(r,n):v=r.normal(size=(n,3));return v/np.linalg.norm(v,axis=1,keepdims=True)
def shrub(M,x,y,r=.4,h=.45,mat='leaf',n=700,l=.075,z=0,fl=None):
    g=M.rng;d=_unit(g,n);d[:,2]=np.abs(d[:,2])*1.05-.08;rad=.55+.5*g.random(n)**.4;rad*=1+.18*np.sin(d[:,0]*7+x*9)*np.cos(d[:,1]*6+y*7)
    C=np.stack([x+d[:,0]*r*rad,y+d[:,1]*r*rad,z+.03+np.maximum(d[:,2],0)*h*rad],1);D=d*.8+_unit(g,n)*.7;D[:,2]+=.3
    M.leaves(mat,C,D,d+_unit(g,n)*.5+(0,0,.5),l*(.7+.6*g.random(n)),l*.5)
    if fl:
        k=n//7;i=g.integers(0,n,k);i=i[d[i,2]>.15];M.leaves(fl,C[i]+d[i]*.05,_unit(g,len(i))+d[i],d[i],.05,.045)
def agave(M,x,y,s=.45,z=0,mat='leaf_grey',n=34):
    g=M.rng;a=np.arange(n)*2.399;e=np.linspace(.25,1.35,n)
    D=np.stack([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)],1);N=np.stack([-np.cos(a)*np.sin(e),-np.sin(a)*np.sin(e),np.cos(e)],1)
    M.leaves(mat,np.tile((x,y,z+.03),(n,1)),D,N,s*(.8+.3*g.random(n)),s*.13,bend=.1)
def lavender(M,x,y,z=0,s=.4,n=90):
    g=M.rng;a=g.random(n)*6.28;e=.7+.8*g.random(n);D=np.stack([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)],1);N=np.cross(D,(0,0,1.))
    C=np.stack([x+g.normal(size=n)*.07,y+g.normal(size=n)*.07,np.full(n,z)],1);L=s*(.7+.5*g.random(n));M.leaves('leaf_grey',C,D,N,L,.012)
    for j in range(3):M.leaves('flower_blue',C+D*(L*(.72+.1*j))[:,None],D+_unit(g,n)*.5,N,.05,.03)
def palm(M,x,y,h=4.5,s=1.,seed=0,z=0,nf=46):
    g=np.random.default_rng(seed);k=18;zz=np.linspace(0,h,k*4+1);lean=g.normal(size=2)*.03
    rr=(.17+.05*np.exp(-zz*2)+.018*((zz*9)%1))*s;P=[]
    t=np.linspace(0,2*math.pi,13);c=np.stack([x+lean[0]*zz**1.4,y+lean[1]*zz**1.4],1)
    V=np.stack([c[:,None,0]+np.cos(t)*rr[:,None],c[:,None,1]+np.sin(t)*rr[:,None],np.repeat(z+zz[:,None],13,1)],-1).reshape(-1,3)
    N=np.tile(np.stack([np.cos(t),np.sin(t),0*t+.25],1),(len(zz),1));i=np.arange(len(V)).reshape(-1,13)
    M.add('trunk',V,N,V[:,[0,2]],np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),eps=.02)
    top=np.array([c[-1,0],c[-1,1],z+h])
    C,D,NN,L=[],[],[],[]
    for f in range(nf):
        a=f*2.399+g.random()*.3;e0=1.35-1.75*(f/nf)+g.normal()*.06;Ln=(2.0+.5*g.random())*s;m=34
        u=np.linspace(0,1,m);e=e0-u**1.5*(1.15+.3*g.random());dx=np.cumsum(np.cos(e))/m*Ln;dz=np.cumsum(np.sin(e))/m*Ln
        ca,sa=math.cos(a),math.sin(a);pts=np.stack([top[0]+ca*dx,top[1]+sa*dx,top[2]+dz],1);T=np.stack([ca*np.cos(e),sa*np.cos(e),np.sin(e)],1);S=np.array([-sa,ca,0.]);U=np.cross(S,T)
        if f%1==0:M.sweep('palm',pts[::4],[(-.012,0),(.012,0),(0,.014)],caps=False)
        for sg in (-1,1):
            C.append(pts[3:]);D.append(T[3:]*.75+sg*S*.75+np.abs(U[3:])*.0+(-U[3:]*-.28)+g.normal(size=(m-3,3))*.06);NN.append(U[3:]*.8-sg*S*.35);L.append((.42*np.sin(np.pi*(.12+.85*u[3:]))**.7+.05)*s)
    L=np.concatenate(L);M.leaves('palm',np.concatenate(C),np.concatenate(D),np.concatenate(NN),L,.030*s,bend=.18)
def tree(M,x,y,h=3.6,r=1.2,seed=0,n=5200,mat='leaf',z=0):
    g=np.random.default_rng(seed);B=[]
    for i in range(3):
        a=i*2.1+seed;p=np.array([[x,y,z],[x+.05*math.cos(a),y+.05*math.sin(a),z+h*.3],[x+.25*r*math.cos(a),y+.25*r*math.sin(a),z+h*.55],[x+.5*r*math.cos(a),y+.5*r*math.sin(a),z+h*.8]]);M.tube('trunk',p,.035,8)
    cl=np.stack([g.normal(size=16)*r*.42,g.normal(size=16)*r*.42,h*(.62+.34*g.random(16))],1)
    k=g.integers(0,16,n);d=_unit(g,n);C=cl[k]+d*(r*.40*g.random(n)**.45)[:,None]*(1,1,.75)+(x,y,z)
    M.leaves(mat,C,d*.6+_unit(g,n)*.7+(0,0,-.2),d+_unit(g,n)*.5+(0,0,.6),.085*(.7+.6*g.random(n)),.042)
def lawn(M,x0,x1,y0,y1,dens=2600,z=0):
    g=M.rng;n=int((x1-x0)*(y1-y0)*dens);C=np.stack([x0+(x1-x0)*g.random(n),y0+(y1-y0)*g.random(n),np.full(n,z)],1);D=g.normal(size=(n,3))*.38;D[:,2]=1
    a=g.random(n)*6.28;M.leaves('blade',C,D,np.stack([np.cos(a),np.sin(a),0*a+.3],1),.045+.03*g.random(n),.007,bend=.25)
def rock(M,x,y,s,z=0):M.rbox('stone',(x,y,z+s*.25),(s*1.3,s,s*.6),r=s*.28,k=3,step=.2,wob=s*.04)

def pod(M):
    x0,x1,y0,y1=POD;h=3.15;S='pod_stone'      # 34.57 m2 garden pod
    M.box({'Z':'marble_floor','*':S},x0,x1,y0,y1,-.1,.06,.12);M.box(S,x0-.12,x1+.1,y0-.1,y1+.1,h-.35,h,.14)
    M.box(S,x1-.2,x1,y0,y1,.06,h-.35,.14);M.box(S,x0,x1,y0,y0+.2,.06,h-.35,.14);M.box(S,x0,x1,y1-.2,y1,.06,h-.35,.14)
    M.box({'z':'ceiling','*':S},x0+.02,x1-.02,y0+.02,y1-.02,h-.42,h-.352,.2)
    g0,g1=30.1,34.7                              # west face: deep stone portal, bronze sliders, dark slats
    M.box(S,x0-.12,x0+.25,y0-.1,y0+.45,.0,h-.35,.14);M.box(S,x0-.12,x0+.25,g1,y1+.1,0,h-.35,.14);M.box(S,x0-.12,x0+.25,g0-.4,g0,0,h-.35,.14);M.box(S,x0-.12,x0+.25,g0,g1,2.55,h-.35,.14)
    for r in range(int(h/.045)):                 # ribbed stone texture as real relief
        z=r*.045
        for a,b in ((y0-.1,y0+.45),(g1,y1+.1),(g0-.4,g0)):M.box(S,x0-.128,x0-.119,a,b,z,z+.028,.3,faces='xzZ')
        if z>2.55:M.box(S,x0-.128,x0-.119,g0,g1,z,z+.028,.5,faces='xzZ')
    M.box('pod_slat',x0+.05,x0+.1,y0+.45,g0-.4,0,h-.35,.4)
    n=int((g0-.4-y0-.45)/.085)
    for i in range(n):y=y0+.47+i*.085;M.box('pod_slat',x0-.05,x0+.05,y,y+.04,0,h-.35,.6)
    n=4
    for i in range(n+1):
        y=g0+(g1-g0-.06)*i/n;M.box('bronze_frame',x0+.10,x0+.2,y,y+.06,.05,2.55,.4)
    M.box('bronze_frame',x0+.1,x0+.2,g0,g1,2.49,2.55,.4);M.box('bronze_frame',x0+.1,x0+.2,g0,g1,.03,.08,.4);M.grid('glass',(x0+.15,g1,.05),(0,g0-g1,0),(0,0,2.5),9)
    # simple lounge inside
    M.bx('rug_dark',18.4,20.9,30.6,34.2,.06,.075);M.bx('taupe',20.4,21.35,30.9,33.9,.1,.48,r=.05);M.bx('taupe',21.1,21.4,30.9,33.9,.4,.9,r=.06);M.bx('dark_wood',19.2,19.8,31.8,33.,.33,.38)
    M.curtain('drape',(x0+.35,g0+.05),(x0+.35,g0+.7),.07,2.5,seed=4)

def villa(M,x0,x1,y0,y1,h=8.2,dark=True):
    """anonymous neighbouring volumes for context only"""
    M.box('ext_white',x0,x1,y0,y1,0,h*.48,.8);M.box('ext_grey',x0-.1,x1+.1,y0-.4,y1,h*.48,h*.52,.8);w=x1-x0
    M.box('terracotta',x0,x0+w*.36,y0-.5,y1,h*.52,h,.6);M.box('ext_white',x0+w*.36,x1,y0,y1,h*.52,h,.6)
    for a,b in ((.05,.31),(.45,.62),(.70,.93)):
        o=.52 if a<.3 else .02
        M.box('screen',x0+w*a,x0+w*b,y0-o,y0-o+.01,h*.56,h*.93,.8)
        for k in range(3):q=x0+w*(a+(b-a)*k/2);M.box('frame',q-.04,q+.04,y0-o-.05,y0-o,h*.55,h*.94,.8)
    for i in range(int(w*.22/.16)):q=x0+w*.70+i*.16;M.box('slat',q,q+.05,y0-.14,y0-.06,h*.54,h*.95,1.)

def build(M):
    g=M.rng
    M.box('sand',-600,640,-600,640,-.45,-.32,40.,faces='Z');M.box('ext_grey',-40,60,36.2,42.6,-.4,-.29,1.5,faces='Z');context(M)
    # terrace in stone, lawn, planted beds; plot closed by a plain white wall
    pv=lambda *r:M.box('paving',*r,-.2,-.02,.12)
    pv(1.7,17.36,30.52,32.55);pv(14.01,17.36,24.95,30.52);pv(9.28,17.5,24.0,24.95);pv(11.6,17.5,22.,24.);pv(1.0,2.3,8.,30.52)
    M.box('grass',2.2,16.2,32.55,34.75,-.2,-.03,.15);lawn(M,2.2,16.2,32.57,34.73,z=-.03)
    M.box('sand',0,17.5,34.75,36.,-.2,-.02,.15);M.box('sand',0,2.2,30.5,34.75,-.2,-.02,.15);M.box('sand',0,1.,8.,30.5,-.2,-.02,.2);M.box('sand',16.2,17.4,32.55,34.75,-.2,-.02,.15)
    M.box('sand',9.28,11.35,17.17,24.,-.2,-.02,.08);M.box('sand',17.5,22.,17.,27.3,-.2,-.02,.3);M.box('paving',18.6,22.,5.,17.,-.2,-.02,.3);M.box('grass',11.4,18.3,1.2,5.65,-.2,-.03,.15);lawn(M,11.6,16.,2.5,5.6,1800,-.03);M.box('paving',0,11.4,0,12.,-.2,-.02,.2)
    M.box('sand',11.4,22,0,1.2,-.2,-.02,.4)
    for i in range(5):M.bx('paving',16.35,17.25,32.7+i*.42,33.02+i*.42,-.05,.005,r=.006)
    hw=2.2
    for r in ((-.2,0,-.2,36.2),(0,22.,36.,36.2),(22.,22.2,-.2,36.2),(11.4,22.,-.2,0)):M.box('ext_white',*r,-.3,hw,.14);M.box('ext_white',r[0]-.02,r[1]+.02,r[2]-.02,r[3]+.02,hw,hw+.05,.3)
    pod(M)
    # rear bed: coastal shrubs, agave, lavender, boulders
    x=.5
    while x<17.2:
        k=g.random();yb=35.45+g.normal()*.12
        if k<.42:shrub(M,x,yb,.30+.18*g.random(),.42+.3*g.random(),'leaf' if g.random()<.6 else 'leaf_dark',fl='flower_white' if g.random()<.3 else None)
        elif k<.62:agave(M,x,yb-.15,.42+.2*g.random())
        elif k<.86:
            for j in range(3):lavender(M,x+g.normal()*.18,yb-.2+g.normal()*.15,s=.38+.12*g.random())
        else:shrub(M,x,yb,.34,.5,'leaf_grey')
        if g.random()<.35:rock(M,x+.25,34.98+.1*g.random(),.16+.16*g.random(),-.04)
        x+=.34+.2*g.random()
    for i in range(16):shrub(M,.55+g.normal()*.15,19.+i*.98,.36,.5+.3*g.random(),('leaf','leaf_dark','leaf_grey')[i%3])
    for i in range(6):(agave if i%2 else lavender)(M,16.7+g.normal()*.15,33.1+i*.3)
    for i,(px,py,ph) in enumerate(((3.1,35.2,4.3),(8.9,35.3,5.0),(12.6,35.35,4.6),(1.0,31.6,3.9),(19.6,24.6,4.6))):palm(M,px,py,ph,1.,i+1)
    # palms and neutral volumes beyond the wall
    for i,(px,py,ph) in enumerate(((5.6,40.,6.4),(11.6,41.,7.),(17.,39.6,6.),(23.5,40.,6.8),(26.,33.,6.2),(-2.6,17.6,6.4),(24.6,17.6,5.6),(29.,44,7.),(2.,44.,7.4),(20.6,8.5,5.))):palm(M,px,py,ph,1.25,i+20,z=-.3)
    villa(M,7.,17.5,47,57);villa(M,21.,33.,46,56,8.6);villa(M,-9.,2.5,53,62,7.8);
    # internal courtyard: small trees + planting
    tree(M,10.3,22.4,3.3,1.0,1);tree(M,10.35,18.9,3.0,.85,2,mat='leaf_dark')
    for i in range(20):
        a,b=9.62+1.45*g.random(),17.5+6.1*g.random();k=i%5
        (lambda:shrub(M,a,b,.25,.38,'leaf_dark',500) if k in(0,3) else agave(M,a,b,.36) if k==1 else lavender(M,a,b) if k==2 else shrub(M,a,b,.24,.35,'leaf',500,fl='flower_blue'))()
    for i in range(7):rock(M,9.6+1.4*g.random(),17.4+5.5*g.random(),.12+.12*g.random(),-.04)
    # side bed seen through the formal-living glazing, and office outlook
    for i in range(16):shrub(M,11.9+i*.42,1.7+g.normal()*.15,.3,.5,('leaf','leaf_grey','leaf_dark')[i%3],600,fl='flower_blue' if i%3==0 else None)
    tree(M,21.2,12.4,5.4,1.5,5,8000,'leaf')

def context(M):
    """street, plain neighbouring walls, hedges and distant roofs: closes every horizon with land, never sea"""
    g=M.rng
    M.box('ext_white',-30,55,42.8,43.0,-.4,2.2,1.);n=0
    for x in np.arange(-6,30,1.05):shrub(M,x+g.normal()*.1,42.2+g.normal()*.1,.55,1.0+.4*g.random(),('leaf','leaf_dark')[int(g.random()*2)],420,.12,-.3)
    for x in np.arange(1,21,1.25):shrub(M,x,36.7,.45,.9,'leaf_dark',300,.11,-.3)
    # driveway gate and the houses opposite
    M.box('slat',2.9,11.3,-.14,-.10,0,2.2,.6)
    for i in range(56):M.box('slat',2.95+i*.149,3.03+i*.149,-.10,-.05,.05,2.15,1.)
    M.box('ext_white',-30,55,-9.2,-9.,-.4,2.2,1.);M.box('ext_white',3.,16.,-24,-13,0,7.6,1.);M.box('ext_grey',2.9,16.1,-24,-12.7,3.6,4.0,1.)
    for a in (4.2,8.2,12.4):M.box('screen',a,a+2.4,-12.99,-12.98,4.5,7.,1.)
    for i,(x,y) in enumerate(((2.,-10.8),(7.4,-10.6),(13.,-11.))):palm(M,x,y,5.4+.5*i,1.15,60+i,z=-.3)
    # west: hedge trees and a house kept clear of the low sun's path into the stair window
    for i in range(15):shrub(M,-2.9+g.normal()*.3,8.5+i*1.5,1.0,3.2+.7*g.random(),('leaf','leaf_dark')[i%2],1500,.13,-.3)
    M.box('ext_white',-19,-8.,-1.,12.5,-.3,8.,1.);M.box('terracotta',-7.99,-7.9,7.,12.5,4.2,8.1,1.);M.box('screen',-7.99,-7.97,2.,5.6,4.6,7.4,1.)
    # side neighbour (east), kept plain
    M.box('ext_white',25.5,37.,6.,19.,-.3,8.,1.);M.box('ext_grey',25.4,37.,5.9,19.1,3.7,4.1,1.)
    for a in (7.2,11.0,15.2):M.box('screen',25.48,25.49,a,a+2.2,4.7,7.2,1.)
    for r in range(3):
        for i in range(16):
            x=-85+i*13.5+g.normal()*1.5;y=74+r*26+g.normal()*2;h=7.4+g.random()*1.6;m=('ext_white','terracotta','ext_grey')[int(g.random()*2.3)];M.box('ext_white',x,x+9.5,y,y+10,-.3,h,3.);M.box(m,x-.2,x+4.,y-.4,y+10,3.8,h+.2,3.);M.box('screen',x+5.,x+8.5,y-.02,y-.01,4.4,h-.8,3.)
        for i in range(34):shrub(M,-80+i*6.2+g.normal()*2,70+r*26+g.normal()*1.5,1.7,3.4+2*g.random(),'leaf_dark',260,.5,-.3)

def qa_no_pool(M):
    bad=[k for k in M.m if any(w in k.lower() for w in ('water','pool','sea'))]
    assert not bad,bad
    return True
