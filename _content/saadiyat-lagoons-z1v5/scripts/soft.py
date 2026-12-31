"""Cloth-simulated soft goods (Blender cloth solver): inflated cushions, draped duvet and throws. Results are baked to
plain meshes so nothing is simulated at render time.  python scripts/soft.py seats|pillows|duvet|throws -> blend/soft_NAME.blend"""
from common import *
import sys, time, mathutils
def grid(name,w,d,nx,ny,z=0):
    bm=bmesh.new();bmesh.ops.create_grid(bm,x_segments=nx,y_segments=ny,size=.5);bmesh.ops.scale(bm,vec=(w,d,1),verts=bm.verts);bmesh.ops.translate(bm,vec=(0,0,z),verts=bm.verts)
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);uv(o);return o
def uv(o):
    if not o.data.uv_layers:box_uv(o.data)
def pillowbox(name,w,d,h,s,inset=.0):
    """closed box with even quads; rest shape for an inflated cushion"""
    bm=bmesh.new();nx,ny,nz=max(2,round(w/s)),max(2,round(d/s)),max(1,round(h/s));vd={}
    def v(i,j,k):
        if (i,j,k) not in vd:vd[i,j,k]=bm.verts.new((w*(i/nx-.5),d*(j/ny-.5),h*(k/nz-.5)))
        return vd[i,j,k]
    for i in range(nx):
        for j in range(ny):bm.faces.new([v(i,j,nz),v(i+1,j,nz),v(i+1,j+1,nz),v(i,j+1,nz)]);bm.faces.new([v(i,j,0),v(i,j+1,0),v(i+1,j+1,0),v(i+1,j,0)])
    for k in range(nz):
        for i in range(nx):bm.faces.new([v(i,0,k),v(i+1,0,k),v(i+1,0,k+1),v(i,0,k+1)]);bm.faces.new([v(i+1,ny,k),v(i,ny,k),v(i,ny,k+1),v(i+1,ny,k+1)])
        for j in range(ny):bm.faces.new([v(0,j+1,k),v(0,j,k),v(0,j,k+1),v(0,j+1,k+1)]);bm.faces.new([v(nx,j,k),v(nx,j+1,k),v(nx,j+1,k+1),v(nx,j,k+1)])
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);uv(o);return o
def collider(name,x0,x1,y0,y1,z0,z1,r=.05):
    v,f=_b(x0,x1,y0,y1,z0,z1);me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    m=o.modifiers.new('b','BEVEL');m.width=r;m.segments=4;c=o.modifiers.new('c','COLLISION');o.collision.thickness_outer=.008;o.collision.cloth_friction=18;return o
def _b(x0,x1,y0,y1,z0,z1):
    import common;return common._box(x0,x1,y0,y1,z0,z1)
def sim(o,frames,quality=6,mass=.35,bend=2.,tension=18,pressure=None,grav=1.,shrink=0,selfc=False,pin=None,air=1.):
    m=o.modifiers.new('cloth','CLOTH');s=m.settings;s.quality=quality;s.mass=mass;s.tension_stiffness=s.compression_stiffness=tension;s.shear_stiffness=tension*.4;s.bending_stiffness=bend;s.air_damping=air
    s.effector_weights.gravity=grav;s.shrink_min=shrink;m.collision_settings.use_collision=True;m.collision_settings.distance_min=.006;m.collision_settings.use_self_collision=selfc
    if selfc:m.collision_settings.self_distance_min=.006
    if pressure is not None:s.use_pressure=True;s.uniform_pressure_force=pressure
    if pin:s.vertex_group_mass=pin
    m.point_cache.frame_start=1;m.point_cache.frame_end=frames;sc=bpy.context.scene
    for f in range(1,frames+1):sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.name=o.name;o.modifiers.clear();o.data=me;return o
def finish(o,sub=1,thick=0,ground=True):
    me=o.data;V=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',V);V=V.reshape(-1,3)
    if not np.isfinite(V).all():raise SystemExit('sim blew up '+o.name)
    if ground:V[:,2]-=V[:,2].min();me.vertices.foreach_set('co',V.ravel());me.update()
    if thick:t=o.modifiers.new('t','SOLIDIFY');t.thickness=thick;t.offset=1
    if sub:m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=sub
    me.shade_smooth();print('%-14s %s verts %d'%(o.name,np.round(V.max(0)-V.min(0),2),len(V)),flush=True);return o
def wipe_colliders():
    for o in [o for o in bpy.data.objects if o.name.startswith('_')]:bpy.data.objects.remove(o)
def cushion(name,w,d,h,p=3.,s=.045,frames=24,shrink=-.02):
    o=pillowbox(name,w,d,h,s);sim(o,frames,mass=.2,bend=.6,tension=22,pressure=p,grav=0,shrink=shrink);return finish(o,1)
def pillow(name,w,d,p=5.,seed=0,frames=26):
    o=pillowbox(name,w,d,.03,.03);g=np.random.default_rng(seed)
    for v in o.data.vertices:v.co.z+=g.normal()*.002
    sim(o,frames,mass=.15,bend=.15,tension=14,pressure=p,grav=0,shrink=-.05);return finish(o,1,ground=False)
def duvet():
    """2.35 m wide duvet over a 1.9 x 2.05 m mattress, folded back toward the pillows"""
    collider('_m',-.95,.95,-1.03,1.03,0,.62,.09);collider('_f',-3,3,-3,3,-.05,0,.0)
    o=grid('duvet',2.48,1.90,100,76,.70);g=np.random.default_rng(3)
    ph=g.random(6)*6.28
    for v in o.data.vertices:
        x,y=v.co.x,v.co.y;v.co.y-=.22;v.co.z+=.018*math.sin(9*x+3*y+ph[0])+.014*math.sin(5*x-11*y+ph[1])+.012*math.sin(17*x+7*y+ph[2])
    sim(o,48,mass=.4,bend=2.2,tension=10,shrink=-.085,selfc=True,quality=6);wipe_colliders();finish(o,1,.045,ground=False)
def throw(name,w,d,box_,shift,rot=0,z=.8,seed=1,frames=45):
    collider('_a',*box_,.07);collider('_f',-3,3,-3,3,-.05,0,0.);o=grid(name,w,d,round(w/.026),round(d/.026),z);g=np.random.default_rng(seed);ph=g.random(4)*6.28
    for v in o.data.vertices:
        x,y=v.co.x,v.co.y;c,s=math.cos(rot),math.sin(rot);v.co.x,v.co.y=c*x-s*y+shift[0],s*x+c*y+shift[1];v.co.z+=.025*math.sin(14*x+ph[0])+.015*math.sin(9*y+6*x+ph[1])
    sim(o,frames,mass=.3,bend=.8,tension=10,shrink=-.03,selfc=True);wipe_colliders();finish(o,1,.008,ground=False)
JOBS=dict(
 seats=lambda:(cushion('seat_a',.98,.98,.20,.9,shrink=-.06),cushion('seat_b',1.35,.98,.20,.8,shrink=-.06),cushion('back_a',.96,.20,.46,1.1,shrink=-.06),cushion('back_b',1.33,.20,.46,1.0,shrink=-.06),cushion('ottoman',.9,.9,.34,.3)),
 pillows=lambda:(pillow('pillow_50',.54,.54,1.),pillow('pillow_60',.64,.42,1.,1),pillow('pillow_bed',.78,.50,1.3,2),pillow('pillow_euro',.68,.68,1.,3),pillow('bolster',.98,.34,2.,4),cushion('chairpad',.46,.46,.05,.25,.03)),
 duvet=duvet,
 throws=lambda:(throw('throw_bed',2.5,.95,(-.98,.98,-.55,.55,0,.66),(0,0),.04),throw('throw_arm',.75,1.7,(-.6,.6,-.14,.14,0,.62),(0,.1),.1,.75,5)))
if __name__=='__main__':
    n=sys.argv[1];t=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.frame_end=80;JOBS[n]();print(n,'%.0fs'%(time.time()-t));save(f'soft_{n}.blend')
