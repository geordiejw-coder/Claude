"""Shared scene helpers (Blender 5.x). Every solid is a real object with metric UVs, a bevel and hardened normals."""
import bpy, bmesh, json, math, os, sys, numpy as np
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import layout as LY                    # every room, wall, opening, plot, planting, furniture and camera coordinate
from core.layout import GC,FF,FC,PARAPET as PAR
from core.paths import ASSETS,BLEND,CACHE,GENERATED,REFS,ROOT,ensure
ensure(BLEND,CACHE,GENERATED)
COLS=('COL_PLAN_2D','COL_SHELL_GF','COL_SHELL_FF','COL_ROOF_CEILINGS','COL_FURNITURE','COL_EXTERIOR_POD')
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in COLS:bpy.context.scene.collection.children.link(bpy.data.collections.new(c))
def mat(n):
    m=bpy.data.materials.get(n)
    if m is None:m=bpy.data.materials.new(n)
    return m
def link(o,col):bpy.data.collections[col].objects.link(o);return o
def bevel(o,w=.004,seg=2,ang=30):
    if w<=0:return o
    m=o.modifiers.new('Bevel','BEVEL');m.width=w;m.segments=seg;m.limit_method='ANGLE';m.angle_limit=math.radians(ang);m.harden_normals=True;m.use_clamp_overlap=True
    o.data.shade_smooth();return o
def box_uv(me,off=(0,0,0),grain=None):
    """metric box projection from world-space vertices; grain='z'/'x'/'y' runs texture V along that axis"""
    n=len(me.loops);vi=np.empty(n,np.int32);me.loops.foreach_get('vertex_index',vi);V=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',V);V=V.reshape(-1,3)+np.array(off,np.float32)
    N=np.empty(len(me.polygons)*3,np.float32);me.polygons.foreach_get('normal',N);N=np.abs(N.reshape(-1,3));lt=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',lt)
    ax=np.repeat(N.argmax(1),lt);p=V[vi];uv=np.empty((n,2),np.float32)
    T={0:(1,2),1:(0,2),2:(0,1)}
    for a,(i,j) in T.items():
        if grain is not None:
            g='xyz'.index(grain)
            if g in(i,j):
                i,j=(i if j==g else j),g
        k=ax==a;uv[k,0]=p[k,i];uv[k,1]=p[k,j]
    l=me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',uv.ravel())
def mesh_obj(name,col,V,F,mats,mi=None,origin=None,bev=.004,seg=2,grain=None,uvoff=(0,0,0),uv=None):
    me=bpy.data.meshes.new(name);V=np.asarray(V,float);me.from_pydata(V.tolist(),[],[list(f) for f in F])
    for m in (mats if isinstance(mats,(list,tuple)) else [mats]):me.materials.append(mat(m))
    if mi is not None:me.polygons.foreach_set('material_index',np.asarray(mi,np.int32))
    if uv is None:box_uv(me,uvoff,grain)
    else:me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    o=bpy.data.objects.new(name,me);origin=origin if origin is not None else (*(V[:,:2].min(0)+V[:,:2].max(0))/2,V[:,2].min())
    me.transform(__import__('mathutils').Matrix.Translation([-q for q in origin]));o.location=origin;me.update();link(o,col);return bevel(o,bev,seg)
def _box(x0,x1,y0,y1,z0,z1):
    V=[(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))];return V,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(name,col,m,*b,**k):
    x0,x1,y0,y1,z0,z1=b;V,F=_box(min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),min(z0,z1),max(z0,z1));return mesh_obj(name,col,V,F,m,**k)
def boxes(name,col,m,B,**k):
    V,F=[],[]
    for b in B:
        v,f=_box(*b);F+=[tuple(i+len(V) for i in q) for q in f];V+=v
    return mesh_obj(name,col,V,F,m,**k)
def solid(name,col,adds,subs,mats,pick=None,**k):
    """union of boxes minus openings as ONE clean skin (no inner faces), so bevels only land on true corners"""
    A=np.array(adds,float);S=np.array(subs,float).reshape(-1,6);al=np.vstack([A,S]) if len(S) else A
    X,Y,Z=(np.unique(np.round(al[:,[i,i+1]],4)) for i in (0,2,4));cx,cy,cz=((q[1:]+q[:-1])/2 for q in (X,Y,Z));O=np.zeros((len(cx)+2,len(cy)+2,len(cz)+2),bool)
    for lst,v in ((A,True),(S,False)):
        for b in lst:
            ix=np.where((cx>b[0])&(cx<b[1]))[0];iy=np.where((cy>b[2])&(cy<b[3]))[0];iz=np.where((cz>b[4])&(cz<b[5]))[0]
            if len(ix) and len(iy) and len(iz):O[ix[0]+1:ix[-1]+2,iy[0]+1:iy[-1]+2,iz[0]+1:iz[-1]+2]=v
    bm=bmesh.new();vd={}
    def v(i,j,k):
        q=vd.get((i,j,k))
        if q is None:q=vd[(i,j,k)]=bm.verts.new((X[i],Y[j],Z[k]))
        return q
    D=[((1,0,0),[(1,0,0),(1,1,0),(1,1,1),(1,0,1)]),((-1,0,0),[(0,0,0),(0,0,1),(0,1,1),(0,1,0)]),((0,1,0),[(0,1,0),(0,1,1),(1,1,1),(1,1,0)]),((0,-1,0),[(0,0,0),(1,0,0),(1,0,1),(0,0,1)]),((0,0,1),[(0,0,1),(1,0,1),(1,1,1),(0,1,1)]),((0,0,-1),[(0,0,0),(0,1,0),(1,1,0),(1,0,0)])]
    I=np.argwhere(O)
    for d,q in D:
        for i,j,kk in I:
            if not O[i+d[0],j+d[1],kk+d[2]]:
                f=bm.faces.new([v(i-1+a,j-1+b,kk-1+c) for a,b,c in q])
                if pick:f.material_index=pick(d,((X[i-1]+X[i])/2,(Y[j-1]+Y[j])/2,(Z[kk-1]+Z[kk])/2))
    bmesh.ops.dissolve_limit(bm,angle_limit=.01,verts=bm.verts,edges=bm.edges,delimit={'MATERIAL'});bm.normal_update()
    me=bpy.data.meshes.new('t');bm.to_mesh(me);bm.free();V=[tuple(q.co) for q in me.vertices];F=[tuple(p.vertices) for p in me.polygons];mi=[p.material_index for p in me.polygons];bpy.data.meshes.remove(me)
    k.setdefault('origin',(float(X[0]+X[-1])/2,float(Y[0]+Y[-1])/2,float(Z[0])));return mesh_obj(name,col,V,F,mats,mi,**k)
def save(n):
    """writes blend/NAME compressed, every external path relative to the .blend, so the project folder can be moved anywhere"""
    f=os.path.normpath(os.path.join(BLEND,n));bpy.context.preferences.filepaths.save_version=0;bpy.context.scene.render.filepath='//../renders/'
    if not bpy.data.filepath:bpy.ops.wm.save_as_mainfile(filepath=f,compress=True)
    bpy.ops.file.make_paths_relative();bpy.ops.wm.save_as_mainfile(filepath=f,compress=True,relative_remap=True)
def load(n):bpy.ops.wm.open_mainfile(filepath=os.path.normpath(os.path.join(BLEND,n)))
