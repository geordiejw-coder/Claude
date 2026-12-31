"""Procedural date palm (from the first version of the film), used by furnish.py."""
import math, numpy as np
from mathutils import Matrix

class Acc:
    def __init__(s): s.V=[];s.N=[];s.UV=[];s.Q=[];s.T=[];s.pid=[];s.pid2=[];s.n=0

class Model:
    def __init__(s):
        s.m={}; s.PP=[]; s.PN=[]; s.np=0; s.T=np.eye(4); s.rng=np.random.default_rng(7)
    # -- transform stack
    class _X:
        def __init__(s,M,m): s.M=M; s.m=m
        def __enter__(s): s.o=s.M.T; s.M.T=s.o@s.m
        def __exit__(s,*a): s.M.T=s.o
    def at(s,x=0,y=0,z=0,rz=0,rx=0,ry=0,sc=1):
        m=Matrix.Translation((x,y,z))@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Rotation(math.radians(ry),4,'Y')@Matrix.Rotation(math.radians(rx),4,'X')@Matrix.Scale(sc,4)
        return Model._X(s,np.array(m))
    def add(s,mat,V,N,UV,Q=None,T=None,P=None,pid=None,PN=None,eps=.004,two=False):
        V=np.asarray(V,float);N=np.asarray(N,float)
        R=s.T[:3,:3];t=s.T[:3,3]
        P=V if P is None else np.asarray(P,float)
        PN=N if PN is None else np.asarray(PN,float)
        V=V@R.T+t;P=P@R.T+t;N=N@R.T;PN=PN@R.T
        N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;PN/=np.linalg.norm(PN,axis=1,keepdims=True)+1e-12
        a=s.m.setdefault(mat,Acc())
        a.V.append(V);a.N.append(N);a.UV.append(np.asarray(UV,float))
        if Q is not None and len(Q): a.Q.append(np.asarray(Q)+a.n)
        if T is not None and len(T): a.T.append(np.asarray(T)+a.n)
        a.n+=len(V)
        pid=np.arange(len(V)) if pid is None else np.asarray(pid)
        a.pid.append(pid+s.np)
        s.PP.append(P+PN*eps);s.PN.append(PN);s.np+=len(P)
        if two:  # thin, light-passing surface: average the light on both sides
            a.pid2.append(pid+s.np);s.PP.append(P-PN*eps);s.PN.append(-PN);s.np+=len(P)
        else:a.pid2.append(a.pid[-1])
    def sweep(s,mat,path,prof,up=(0,0,1),closed=False,smooth=True,caps=True):
        """profile = closed (a,b) polygon: a = sideways, b = up"""
        path=np.asarray(path,float);prof=np.asarray(prof,float)
        if closed:path=np.vstack([path,path[:1]])
        n,m=len(path),len(prof)
        if closed:
            d=np.zeros_like(path);p=path[:-1];dd=np.roll(p,-1,0)-np.roll(p,1,0);d[:-1]=dd;d[-1]=dd[0]
        else:d=np.gradient(path,axis=0)
        d/=np.linalg.norm(d,axis=1,keepdims=True)
        up=np.broadcast_to(np.asarray(up,float),(n,3))
        side=np.cross(d,up);L=np.linalg.norm(side,axis=1,keepdims=True)
        side=np.where(L<1e-3,np.array([[1.,0,0]]),side/np.maximum(L,1e-9));u2=np.cross(side,d)
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))])
        cen=prof.mean(0)
        if smooth:
            pr=np.vstack([prof,prof[:1]]);e=np.roll(prof,-1,0)-np.roll(prof,1,0);pn=np.stack([e[:,1],-e[:,0]],1);pn/=np.linalg.norm(pn,axis=1,keepdims=True)+1e-12
            if ((prof-cen)*pn).sum()<0:pn=-pn
            segs=[(pr,np.vstack([pn,pn[:1]]))]
        else:
            segs=[]
            for j in range(m):
                a,b=prof[j],prof[(j+1)%m];e=b-a;q=np.array([e[1],-e[0]]);q/=np.linalg.norm(q)+1e-12
                if ((a+b)/2-cen)@q<0:q=-q
                segs.append((np.array([a,b]),np.array([q,q])))
        for pr,pn in segs:
            k=len(pr)
            V=(path[:,None]+side[:,None]*pr[None,:,:1]+u2[:,None]*pr[None,:,1:]).reshape(-1,3)
            N=(side[:,None]*pn[None,:,:1]+u2[:,None]*pn[None,:,1:]).reshape(-1,3)
            i=np.arange(n*k).reshape(n,k);Q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
            pl=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))])
            s.add(mat,V,N,np.stack([np.repeat(L,k),np.tile(pl,n)],1),Q,eps=.006)
        if caps and not closed:
            for e,sg in ((0,-1),(-1,1)):
                V=np.vstack([path[e]+side[e]*cen[0]+u2[e]*cen[1],path[e]+side[e]*prof[:,:1]+u2[e]*prof[:,1:]])
                j=np.arange(m);T=np.stack([np.zeros(m,int),j+1,(j+1)%m+1],1)
                s.add(mat,V,np.tile(sg*d[e],(m+1,1)),np.vstack([cen,prof]),T=T,eps=.006)
    def leaves(s,mat,C,D,N,L,W,bend=0.,cup=True):
        C,D,N=(np.asarray(k,float) for k in (C,D,N));n=len(C);L=np.broadcast_to(L,(n,))[:,None];W=np.broadcast_to(W,(n,))[:,None]
        D=D/np.linalg.norm(D,axis=1,keepdims=True);S=np.cross(D,N);S/=np.linalg.norm(S,axis=1,keepdims=True)+1e-9;N=np.cross(S,D)
        tip=C+D*L-N*L*bend;mid=C+D*L*.45-N*L*bend*.15
        V=np.stack([C,mid+S*W/2,tip,mid-S*W/2],1).reshape(-1,3)
        NN=np.stack([N,N+S*.35,N,N-S*.35],1).reshape(-1,3)
        i=np.arange(n)[:,None]*4;r=s.rng.random(n)
        UV=np.stack([np.repeat(r,4),np.tile([0,.5,1,.5],n)],1)
        s.add(mat,V,NN,UV,i+np.array([[0,1,2,3]]),P=mid,PN=N,pid=np.repeat(np.arange(n),4),eps=.01,two=True)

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
