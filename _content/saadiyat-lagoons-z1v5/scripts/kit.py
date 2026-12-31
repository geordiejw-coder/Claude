"""Shape kit + asset library for furnish.py"""
from common import *
import sys, mathutils, glob
Mx=mathutils.Matrix
def T(x=0,y=0,z=0,rz=0,rx=0,ry=0,s=1):return Mx.Translation((x,y,z))@Mx.Rotation(math.radians(rz),4,'Z')@Mx.Rotation(math.radians(ry),4,'Y')@Mx.Rotation(math.radians(rx),4,'X')@Mx.Scale(s,4)
def put(obs,*a,**k):
    m=T(*a,**k)
    for o in obs:o.matrix_basis=m@o.matrix_basis
    return obs
def clone(obs,*a,**k):
    """instance: shared mesh data, own transform"""
    out=[]
    for o in obs:
        c=o.copy()
        for u in o.users_collection:u.objects.link(c)
        out.append(c)
    return put(out,*a,**k)
C='COL_FURNITURE'
def rrect(w,d,r,n=8):
    P=[]
    for cx,cy,a0 in ((w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)):
        for i in range(n+1):a=math.radians(a0+90*i/n);P.append((cx+r*math.cos(a),cy+r*math.sin(a)))
    return P
def blob(w,d,p=2.6,n=72,wob=0,seed=0):
    g=np.random.default_rng(seed);ph=g.random(3)*6.28;P=[]
    for i in range(n):
        a=2*math.pi*i/n;c,s=math.cos(a),math.sin(a);k=1+wob*(math.sin(2*a+ph[0])+.6*math.sin(3*a+ph[1]));P.append((w/2*k*math.copysign(abs(c)**(2/p),c),d/2*k*math.copysign(abs(s)**(2/p),s)))
    return P
def poly(name,m,P,z0,z1,bev=.005,seg=3,col=C,grain=None,taper=1.):
    n=len(P);V=[(x*taper,y*taper,z0) for x,y in P]+[(x,y,z1) for x,y in P];F=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return mesh_obj(name,col,V,F,m,bev=bev,seg=seg,grain=grain)
def lathe(name,m,prof,seg=48,col=C,sub=1,sx=1,sy=1):
    P=np.array(prof,float);n=len(P);V=[];F=[];UV=[];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in P:V.append((max(r,1e-4)*math.cos(a)*sx,max(r,1e-4)*math.sin(a)*sy,z))
    R=P[:,0].max()
    for i in range(seg):
        for j in range(n-1):
            q=(i+1)%seg;F.append((i*n+j,q*n+j,q*n+j+1,i*n+j+1));u0,u1=2*math.pi*R*i/seg,2*math.pi*R*(i+1)/seg;UV+=[(u0,s[j]),(u1,s[j]),(u1,s[j+1]),(u0,s[j+1])]
    o=mesh_obj(name,col,V,F,m,bev=0,uv=UV);o.data.shade_smooth()
    if sub:q=o.modifiers.new('s','SUBSURF');q.levels=q.render_levels=sub
    return o
def tube(name,m,P,r,col=C,closed=False,res=6,smooth=True):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=res;cu.use_fill_caps=True;sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
    for q,p in zip(sp.points,P):q.co=(*p,1)
    sp.use_cyclic_u=closed;sp.use_smooth=smooth;cu.materials.append(mat(m));o=bpy.data.objects.new(name,cu);link(o,col);return o
def sweep(name,m,P,prof,col=C,closed=True,bev=0):
    """rectangular/any (side,up) profile swept along a path"""
    P=np.array(P,float);n=len(P);Tn=np.roll(P,-1,0)-np.roll(P,1,0)
    if not closed:Tn[0]=P[1]-P[0];Tn[-1]=P[-1]-P[-2]
    Tn/=np.linalg.norm(Tn,axis=1,keepdims=True);S=np.cross(Tn,(0,0,1.));S/=np.linalg.norm(S,axis=1,keepdims=True);U=np.cross(S,Tn);k=len(prof);V=[]
    for i in range(n):
        for a,b in prof:V.append(tuple(P[i]+S[i]*a+U[i]*b))
    F=[(i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j) for i in range(n if closed else n-1) for j in range(k)]
    if not closed:F+=[tuple(range(k-1,-1,-1)),tuple((n-1)*k+j for j in range(k))]
    o=mesh_obj(name,col,V,F,m,bev=0);o.data.shade_smooth_by_angle(math.radians(35)) if hasattr(o.data,'shade_smooth_by_angle') else o.data.shade_flat();return o
def curtain(name,m,x0,x1,y,z0,z1,ax='x',amp=.055,wave=.135,seed=0,col=C,thick=0,pool=.0):
    """pleated curtain: tight at the heading, folds open and wander toward the hem"""
    g=np.random.default_rng(seed);Lh=x1-x0;nu=int(Lh/.011);nv=34;ph=g.random(8)*6.28;V=[];UV=[]
    for j in range(nv+1):
        t=j/nv;z=z1-(z1-z0)*t
        for i in range(nu+1):
            s=Lh*i/nu;w=.020*t*math.sin(2.1*s+ph[0]+1.5*t)+.012*t*math.sin(5.3*s+ph[1]-2*t);k=2*math.pi*(s+w)/wave;A=amp*(.62+.38*t)*(1+.28*math.sin(1.7*s+ph[2])+.18*math.sin(4.1*s+ph[3]))
            o=A*(math.sin(k)+.22*math.sin(2*k+ph[4]+t))+.018*t*math.sin(3*s+ph[5]+2.2*t);u=x0+s+w*.6+.012*math.cos(k)
            V.append((u,y+o,z) if ax=='x' else (y+o,u,z));UV.append((s*2.0,z))
    q=nu+1;F=[(j*q+i,j*q+i+1,(j+1)*q+i+1,(j+1)*q+i) for j in range(nv) for i in range(nu)];o=mesh_obj(name,col,V,F,m,bev=0,uv=[UV[v] for f in F for v in f]);o.data.shade_smooth()
    if thick:k=o.modifiers.new('t','SOLIDIFY');k.thickness=thick
    return o
# ---- libraries
_S={}
def soft(name,m,*a,**k):
    if name not in _S:
        for n in('seats','pillows','duvet','throws'):
            with bpy.data.libraries.load(os.path.join(BLEND,f'soft_{n}.blend')) as (x,y):y.objects=[o for o in x.objects if o==name]
            if y.objects:_S[name]=y.objects[0];break
    o=_S[name].copy();o.data=_mm(o.data,m);link(o,k.pop('col',C));put([o],*a,**k);return o
_M={}
def _mm(me,m):
    if (me.name,m) not in _M:
        q=me.copy();q.materials.clear();q.materials.append(mat(m));_M[me.name,m]=q
    return _M[me.name,m]
_A={}
def ast(i,names,*a,remap=None,col=C,**k):
    """place Poly Haven object(s) by name; mesh data is shared between instances"""
    out=[]
    for n in ([names] if isinstance(names,str) else names):
        if n not in _A:
            with bpy.data.libraries.load(f'{ASSETS}/models/{i}/{i}.blend',link=False) as (x,y):y.objects=[o for o in x.objects if o==n]
            o=y.objects[0];o.parent=None;o.matrix_basis=Mx.Identity(4);_A[n]=o
            if remap:
                for q,s in enumerate(o.data.materials):
                    if s.name in remap:o.data.materials[q]=mat(remap[s.name])
        o=_A[n].copy();link(o,col);out.append(o)
    return put(out,*a,**k)
def books(x,y,z,rz,spec,col=C):
    """cloth-bound books, blank covers"""
    O=[];h=z;g=np.random.default_rng(int(x*100+y*10))
    for w,d,t,m in spec:
        r=rz+g.normal()*5;o=[boxes('book',col,m,[(-w/2,w/2,-d/2,d/2,0,.003),(-w/2,w/2,-d/2,d/2,t-.003,t),(-w/2,-w/2+.004,-d/2,d/2,.003,t-.003)],bev=.0012),box('pages',col,'paper',-w/2+.004,w/2-.004,-d/2+.004,d/2-.004,.003,t-.003,bev=0)];put(o,x,y,h,r);h+=t;O+=o
    return h
