"""Mesh accumulator: every primitive is written into one mesh per material, with metric
UVs, analytic normals and a 'probe' (position+normal) at which light is later baked."""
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
    # -- flat grid
    def grid(s,mat,o,du,dv,step=.1,uv=None,inset=.022,nu=None,nv=None):
        o,du,dv=(np.asarray(k,float) for k in (o,du,dv))
        Lu,Lv=np.linalg.norm(du),np.linalg.norm(dv)
        if Lu<1e-6 or Lv<1e-6: return
        nu=nu or max(1,int(math.ceil(Lu/step)));nv=nv or max(1,int(math.ceil(Lv/step)))
        a,b=np.linspace(0,1,nu+1),np.linspace(0,1,nv+1)
        A,B=(k.ravel() for k in np.meshgrid(a,b,indexing='ij'))
        V=o+A[:,None]*du+B[:,None]*dv
        iu,iv=min(inset/Lu,.3),min(inset/Lv,.3)
        P=o+np.clip(A,iu,1-iu)[:,None]*du+np.clip(B,iv,1-iv)[:,None]*dv
        n=np.cross(du,dv);n/=np.linalg.norm(n)
        UV=uv(V) if uv else np.stack([A*Lu,B*Lv],1)
        i=np.arange((nu+1)*(nv+1)).reshape(nu+1,nv+1)
        Q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
        s.add(mat,V,np.tile(n,(len(V),1)),UV,Q,P=P)
    # -- axis-aligned box; faces: subset of 'xXyYzZ' (lower = min side)
    def box(s,mat,x0,x1,y0,y1,z0,z1,step=.1,faces='xXyYzZ',swap=False,off=(0,0)):
        dx,dy,dz=x1-x0,y1-y0,z1-z0
        if min(dx,dy,dz)<=1e-5: return
        off=np.asarray(off)
        def U(i,j):
            if swap: i,j=j,i
            return lambda V:V[:,[i,j]]+off
        g=lambda m,o,a,b,u:s.grid(m,o,a,b,step,u)
        mm=(lambda f:mat[f] if f in mat else mat['*']) if isinstance(mat,dict) else (lambda f:mat)
        if 'x' in faces:g(mm('x'),(x0,y0,z0),(0,0,dz),(0,dy,0),U(1,2))
        if 'X' in faces:g(mm('X'),(x1,y0,z0),(0,dy,0),(0,0,dz),U(1,2))
        if 'y' in faces:g(mm('y'),(x0,y0,z0),(dx,0,0),(0,0,dz),U(0,2))
        if 'Y' in faces:g(mm('Y'),(x0,y1,z0),(0,0,dz),(dx,0,0),U(0,2))
        if 'z' in faces:g(mm('z'),(x0,y0,z0),(0,dy,0),(dx,0,0),U(0,1))
        if 'Z' in faces:g(mm('Z'),(x0,y0,z1),(dx,0,0),(0,dy,0),U(0,1))
    # -- rounded box (centre, size); puff bulges the +-axis faces for cushions
    def rbox(s,mat,c,sz,r=.006,k=2,step=.12,puff=0,swap=False,off=None,wob=0):
        h=np.asarray(sz,float)/2;r=min(r,h.min()*.999);c=np.asarray(c,float)
        off=s.rng.random(2)*3 if off is None else np.asarray(off)
        ax=[]
        for d in range(3):
            core=2*(h[d]-r);m=max(1,int(math.ceil(core/step)))
            ax.append(np.concatenate([np.linspace(-h[d],-h[d]+r,k+1)[:-1],np.linspace(-h[d]+r,h[d]-r,m+1),np.linspace(h[d]-r,h[d],k+1)[1:]]))
        for d in range(3):
            u,v=(d+1)%3,(d+2)%3
            A,B=(q.ravel() for q in np.meshgrid(ax[u],ax[v],indexing='ij'))
            nu,nv=len(ax[u]),len(ax[v]);i=np.arange(nu*nv).reshape(nu,nv)
            Q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
            for sg in (-1,1):
                p=np.zeros((len(A),3));p[:,u]=A;p[:,v]=B;p[:,d]=sg*h[d]
                inn=np.clip(p,-(h-r),h-r);n=p-inn;n/=np.linalg.norm(n,axis=1,keepdims=True)
                q=inn+r*n
                if puff:
                    dm=int(np.argmin(h));o1,o2=(dm+1)%3,(dm+2)%3
                    f=(1-(q[:,o1]/h[o1])**2).clip(0)*(1-(q[:,o2]/h[o2])**2).clip(0)
                    q[:,dm]*=1+puff*f**.6
                    e=(1-np.abs(q[:,dm])/h[dm]*.0)
                if wob: q+=wob*np.sin(q[:,[1,2,0]]*9+c*5)*n
                uv=q[:,[1,2]] if d==0 else q[:,[0,2]] if d==1 else q[:,[0,1]]
                if swap: uv=uv[:,::-1]
                s.add(mat,q+c,n,uv+off,Q if sg>0 else Q[:,::-1],eps=.006)
    def bx(s,mat,x0,x1,y0,y1,z0,z1,r=.004,**k):
        s.rbox(mat,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),r=r,**k)
    # -- lathe / tubes / sweeps
    def lathe(s,mat,prof,c=(0,0,0),seg=24,sx=1,sy=1,flip=False):
        q=[np.asarray(prof[0],float)]                       # refine long profile spans so baked light has samples
        for p in np.asarray(prof,float)[1:]:
            k=max(1,int(math.ceil(np.linalg.norm(p-q[-1])/.045)));a=q[-1];q+=[a+(p-a)*(j+1)/k for j in range(k)]
        prof=np.array(q);n=len(prof);t=np.linspace(0,2*math.pi,seg+1)
        d=np.gradient(prof,axis=0);nr,nz=d[:,1],-d[:,0]
        V=np.stack([np.outer(np.cos(t),prof[:,0])*sx,np.outer(np.sin(t),prof[:,0])*sy,np.tile(prof[:,1],(seg+1,1))],-1).reshape(-1,3)
        N=np.stack([np.outer(np.cos(t),nr)/sx,np.outer(np.sin(t),nr)/sy,np.tile(nz,(seg+1,1))],-1).reshape(-1,3)
        i=np.arange((seg+1)*n).reshape(seg+1,n)
        Q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
        if flip:N=-N;Q=Q[:,::-1]
        L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))])
        UV=np.stack([np.repeat(t*prof[:,0].max(),n),np.tile(L,seg+1)],1)
        s.add(mat,V+np.asarray(c),N,UV,Q)
    def ball(s,mat,c,r,seg=12,sz=1):
        a=np.linspace(-math.pi/2,math.pi/2,seg//2+2);s.lathe(mat,np.stack([np.cos(a)*r,np.sin(a)*r*sz],1),c,seg)
    def cyl(s,mat,c,r,h,seg=24,b=.003):
        s.lathe(mat,[(0,0),(r-b,0),(r,b),(r,h-b),(r-b,h),(0,h)],c,seg)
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
    def tube(s,mat,path,r,seg=10,closed=False):
        t=np.linspace(0,2*math.pi,seg,endpoint=False)
        path=np.asarray(path,float);d=path[-1]-path[0]
        up=(0,1,0) if abs(d[2])>.95*np.linalg.norm(d) and not closed else (0,0,1)
        s.sweep(mat,path,np.stack([np.cos(t),np.sin(t)],1)*r,up=up,closed=closed)
    # -- hanging curtain running from a to b (xy), folds as a soft sine
    def curtain(s,mat,a,b,z0,z1,amp=.045,wave=.13,seed=0):
        a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);t=(b-a)/L;nn=np.array([-t[1],t[0]])
        rg=np.random.default_rng(seed);nu=int(L/.012);u=np.linspace(0,L,nu+1);nz=14;z=np.linspace(z0,z1,nz+1)
        ph=2*math.pi*u/wave+1.1*np.sin(u*7+rg.random()*6)+.7*np.sin(u*17+rg.random()*6)
        U,Z=np.meshgrid(u,z,indexing='ij');k=(z1-Z)/(z1-z0)
        off=amp*(.55+.45*k)*(np.sin(ph)[:,None]+.25*np.sin(2*ph+1)[:,None]*k)
        V=np.stack([a[0]+t[0]*U+nn[0]*off,a[1]+t[1]*U+nn[1]*off,Z],-1)
        dU=np.gradient(V,axis=0);dZ=np.gradient(V,axis=1);N=np.cross(dU,dZ)
        i=np.arange((nu+1)*(nz+1)).reshape(nu+1,nz+1)
        Q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)
        s.add(mat,V.reshape(-1,3),N.reshape(-1,3),np.stack([U,Z],-1).reshape(-1,2),Q,eps=.02,two=True)
    # -- loose leaves: arrays of centre, direction, normal, length, width; one probe per leaf
    def leaves(s,mat,C,D,N,L,W,bend=0.,cup=True):
        C,D,N=(np.asarray(k,float) for k in (C,D,N));n=len(C);L=np.broadcast_to(L,(n,))[:,None];W=np.broadcast_to(W,(n,))[:,None]
        D=D/np.linalg.norm(D,axis=1,keepdims=True);S=np.cross(D,N);S/=np.linalg.norm(S,axis=1,keepdims=True)+1e-9;N=np.cross(S,D)
        tip=C+D*L-N*L*bend;mid=C+D*L*.45-N*L*bend*.15
        V=np.stack([C,mid+S*W/2,tip,mid-S*W/2],1).reshape(-1,3)
        NN=np.stack([N,N+S*.35,N,N-S*.35],1).reshape(-1,3)
        i=np.arange(n)[:,None]*4;r=s.rng.random(n)
        UV=np.stack([np.repeat(r,4),np.tile([0,.5,1,.5],n)],1)
        s.add(mat,V,NN,UV,i+np.array([[0,1,2,3]]),P=mid,PN=N,pid=np.repeat(np.arange(n),4),eps=.01,two=True)

def wall(M,mat,axis,a0,a1,c0,c1,z0,z1,op=(),step=.11,reveal=None):
    """Wall along `axis` from a0..a1, thickness c0..c1, with openings (s0,s1,zb,zt)."""
    def b(s0,s1,zb,zt):
        if s1-s0<1e-4 or zt-zb<1e-4:return
        if axis=='x':M.box(mat,s0,s1,c0,c1,zb,zt,step)
        else:M.box(mat,c0,c1,s0,s1,zb,zt,step)
    cuts=sorted({a0,a1,*[o[0] for o in op],*[o[1] for o in op]})
    for s0,s1 in zip(cuts,cuts[1:]):
        hs=sorted([o for o in op if o[0]<=s0+1e-6 and o[1]>=s1-1e-6],key=lambda o:o[2])
        z=z0
        for o in hs: b(s0,s1,z,o[2]);z=o[3]
        b(s0,s1,z,z1)
