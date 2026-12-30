"""The 50 s film: camera path, build-up animation, per-frame grade.  Everything is a pure function of the frame number,
so any frame can be rendered alone and an interrupted render resumes exactly.
 python film.py check            -> speeds + clearances
 python film.py anim OUT a b step scale spp   -> animatic frames"""
from lookdev import *
from scipy.interpolate import CubicSpline, PchipInterpolator
import fast
ENTRY=(424,434)                 # live build-up/exterior -> pre-lit interior hand-over, inside the doorway move
CUT=(1045,1055);END3D=1385      # living/kitchen -> master dissolve; 3-D runs on under the fade to the end card
def sm(u):u=min(max(u,0.),1.);return u*u*u*(u*(6*u-15)+10)
def out(u):u=min(max(u,0.),1.);return 1-(1-u)**3
def seg(f,a,b):return (f-a)/(b-a)
# ---------------------------------------------------------------- camera
#        frame  target x   y     z    azimuth elev  dist  lens
ORBIT=[(0,     9.9,26.2, 0.,  -90., 90.,  77., 48.),
       (34,    9.9,25.9, 0.,  -88., 89.,  76.5,48.),
       (130,  10.6,18.0, 0.,   -8., 61.,  77., 48.),
       (222,  10.1,17.6, 0.,   70., 48.,  70., 48.),
       (252,  10.0,19.5, .4,   88., 44.,  62., 45.),
       (290,   9.4,26.8, 1.8, 117., 31.,  30., 31.),
       (322,   8.75,31., 2.8, 134., 21.9, 15.4,24.),
       (372,   9.0,31.0, 2.6, 139., 20.,  13.6,24.)]
_o=np.array(ORBIT);_O=PchipInterpolator(_o[:,0],np.column_stack([_o[:,1:6],np.log(_o[:,6:8])]));_OS=None
def orbit(f):
    """shape-preserving keys, then a 21-frame Gaussian so speed never kinks"""
    w=np.exp(-.5*(np.arange(-14,15)/6.)**2);w/=w.sum();q=(_O(np.clip(f+np.arange(-14,15),0,372))*w[:,None]).sum(0);a,e=math.radians(q[3]),math.radians(q[4]);R,l=np.exp(q[5:7])
    return np.array([q[0]+R*math.cos(e)*math.cos(a),q[1]+R*math.cos(e)*math.sin(a),q[2]+R*math.sin(e),a+math.pi,-e]),l
U=FF
WALK=[(322,(-1.95,41.2,8.55),(8.75,31.,2.8)),(356,(-.6,40.4,7.75),(9.6,30.6,2.5)),(396,(5.6,37.6,4.75),(11.0,29.9,1.85)),(426,(10.55,33.7,2.15),(11.75,28.4,1.45)),(452,(11.72,30.35,1.56),(11.65,26.2,1.32)),
      (492,(10.95,29.30,1.55),(11.85,25.9,1.34)),(560,(9.45,28.75,1.55),(12.3,26.75,1.40)),(636,(8.40,27.25,1.53),(12.25,27.85,1.48)),(705,(7.98,25.75,1.50),(12.05,28.75,1.55)),(748,(8.12,25.62,1.50),(11.5,29.7,1.52)),
      (802,(8.80,25.85,1.52),(8.0,30.0,1.42)),(862,(9.18,26.75,1.55),(4.9,28.6,1.28)),(945,(9.32,28.35,1.57),(4.3,27.6,1.18)),(1060,(9.30,29.72,1.58),(3.9,26.95,1.12))]
MASTER=[(1040,(2.62,29.74,U+1.60),(4.62,26.7,U+.92)),(1125,(2.46,28.95,U+1.62),(5.1,26.6,U+.90)),(1205,(2.42,27.65,U+1.70),(6.3,27.45,U+.88)),(1280,(2.50,27.10,U+1.72),(6.8,28.55,U+.95)),(1395,(3.05,27.85,U+1.66),(6.75,30.6,U+1.28))]
def _walk(K):
    f=np.array([k[0] for k in K],float);p=np.array([k[1] for k in K],float);t=np.array([k[2] for k in K],float);d=t-p;return CubicSpline(f,np.column_stack([p,np.unwrap(np.arctan2(d[:,1],d[:,0])),np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1]))]),bc_type='natural')
_W=_walk(WALK);_M=_walk(MASTER)
def pose(f,shot):
    """x,y,z,yaw,pitch,lens"""
    if shot=='master':return (*_M(f),24.)
    if f>=366:
        b=_W(f);b[3]+=2*math.pi;return (*b,24.)
    a,l=orbit(f)
    if f<=326:return (*a,l)
    b=_W(f);b[3]+=2*math.pi;u=sm(seg(f,326,366));return (*(a+(b-a)*u),l+(24-l)*u)
def camera(f,shot):
    c=bpy.data.objects.get('film_cam')
    if c is None:
        d=bpy.data.cameras.new('film_cam');d.sensor_fit='VERTICAL';d.sensor_height=36;d.sensor_width=20.25;d.clip_start=.05;d.clip_end=900;d.dof.use_dof=True;c=bpy.data.objects.new('film_cam',d);bpy.context.scene.collection.objects.link(c);bpy.context.scene.camera=c
    x,y,z,yaw,pit,l=pose(f,shot);c.location=(x,y,z);c.rotation_euler=(math.pi/2+pit,0,yaw-math.pi/2);c.data.lens=l
    if shot=='master':fd=np.interp(f,(1040,1280,1395),(3.8,4.2,4.6))
    elif f<366:fd=max(8,math.exp(_O(min(f,372))[5]))
    else:fd=np.interp(f,(366,426,452,560,705,802,862,1060),(13,6,4.2,3.6,4.8,4.6,4.8,4.8))
    c.data.dof.focus_distance=float(fd);c.data.dof.aperture_fstop=4.5 if f>426 or shot=='master' else 8.
# ---------------------------------------------------------------- grade (exposure, white point, tint) riding between the approved stills
GR=[(0,.28,5900,10),(120,-.1,5700,10),(250,-.1,5700,10),(322,.22,5900,10),(410,.38,5800,10),(470,.70,4200,-2),(560,.75,4000,-4),(740,.75,4000,-4),(860,1.05,3650,-1),(1060,1.05,3650,-1)]
def grade_at(f,shot):
    if shot=='master':return 1.15,4450.,4.
    k=np.array(GR,float);return tuple(float(PchipInterpolator(k[:,0],k[:,i])(min(f,1060))) for i in(1,2,3))
def look(f,shot):
    v=bpy.context.scene.view_settings;v.exposure,v.white_balance_temperature,v.white_balance_tint=grade_at(f,shot)
# ---------------------------------------------------------------- build-up
def zscale(o,k,z0,dz=0.):
    B=BASE[o.name]
    o.matrix_basis=mathutils.Matrix.Translation((0,0,z0+dz))@mathutils.Matrix.Diagonal((1,1,max(k,.001),1))@mathutils.Matrix.Translation((0,0,-z0))@B
BASE={};ROLE={};LAMPS={};LAST={}
OUTER=('nb','nb2','nbw','nbf','road')
def prepare():
    """classify every object once: what it is and when it rises"""
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type not in('MESH','CURVE') or not o.users_collection or o.parent or o.hide_render:continue
        c=o.users_collection[0].name;n=o.name.split('.')[0];b=[o.matrix_world@mathutils.Vector(q) for q in o.bound_box];z0,z1=min(q.z for q in b),max(q.z for q in b);x,y=sum(q.x for q in b)/8,sum(q.y for q in b)/8;L=o.matrix_basis.translation;r=None
        if c=='COL_SHELL_GF':
            if n in('floor_GF',):r=('static',)
            else:
                g='annex' if x<3.3 and y<7.8 else 'east' if x>11.2 and y<21.8 else 'rear' if y>21.8 else 'west';r=('gf',{'annex':0,'west':5,'east':11,'rear':16}[g])
        elif c=='COL_SHELL_FF':r=('slab',) if z1<=FF+.03 and z0>=GC-.02 else ('ff',{True:0,False:8}[y<21.8])
        elif c=='COL_ROOF_CEILINGS':r=('roof',)
        elif c=='COL_FURNITURE':
            if n.startswith(('cord','spot','down','bp_cord','halo_wire')) or z0>FF+2.3:r=('hung',)
            else:r=('furn',FF if (z0+z1)/2>3.3 else 0.,y)
        elif c=='COL_EXTERIOR_POD':
            ins=-.3<L.x<22.3 and -.3<L.y<36.3
            if n=='ground_far':r=('ground',)
            elif n in OUTER or not ins:
                r=('never',) if n.startswith('palm') and any(math.hypot(L.x-a,L.y-b)<.6 for a,b in VERGE) else ('outer',x,y)
            elif z1<.03 or n=='turf':r=('flat',)
            else:r=('garden',y,x)
        if r:BASE[o.name]=o.matrix_basis.copy();ROLE[o.name]=r
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.name!='sun' and not o.data.cycles.is_portal and o.name!='bounce_master':LAMPS[o.data.name]=o.data.energy
    print({k:sum(v[0]==k for v in ROLE.values()) for k in sorted({v[0] for v in ROLE.values()})},flush=True)
    d=bpy.data.objects['patio_slide'];BASE['patio_slide']=d.matrix_basis.copy();glows()
GLOW={}
def glows():
    for m in('led','halo_glow','opal_glow','spot_glow'):
        for n in bpy.data.materials[m].node_tree.nodes:
            if n.type=='EMISSION':GLOW[m]=(n.name,n.inputs[1].default_value)
def door(f):
    d=bpy.data.objects['patio_slide'];k=out(seg(f,58,108));h=k<=.002
    for o in(d,*d.children):o.hide_render=h
    d.matrix_basis=mathutils.Matrix.Translation((-1.5*sm(seg(f,362,408)),0,0))@mathutils.Matrix.Diagonal((1,1,max(k,.001),1))@BASE['patio_slide']
def build(f):
    """state of the villa at frame f (only animated before frame 292; static afterwards)"""
    q=min(f,300);g=sm(seg(q,206,242))
    for n,e in LAMPS.items():
        if LAST.get(n)!=g:bpy.data.lights[n].energy=e*g
        LAST[n]=g
    for n,s0 in GLOW.items():
        bpy.data.materials[n].node_tree.nodes[s0[0]].inputs[1].default_value=s0[1]*max(g,.12)
    for n,r in ROLE.items():
        o=bpy.data.objects[n];k=1.;z0=0.;h=False;dz=0.;t=r[0]
        if n=='patio_slide':continue
        if t=='gf':k=out(seg(q,42+r[1],92+r[1]))
        elif t=='slab':k=out(seg(q,98,114));z0=GC
        elif t=='ff':k=.55*out(seg(q,110+r[1],152+r[1]))+.45*sm(seg(q,232,268));z0=FF
        elif t=='roof':dz=24*(1-min(max(seg(q,262,290),0),1))**2.4;h=q<262
        elif t=='furn':k=out(seg(q,146+(31-r[2])*1.5,170+(31-r[2])*1.5)) if r[1]>1 else out(seg(q,96,130));z0=r[1]
        elif t=='hung':h=q<276
        elif t=='flat':h=q<136
        elif t=='garden':k=out(seg(q,150+(36-r[1])*1.15+r[2]*.5,186+(36-r[1])*1.15+r[2]*.5));z0=-.1
        elif t=='outer':k=out(seg(q,238+.25*abs(r[1]-10),268+.25*abs(r[1]-10)));z0=-.33
        elif t=='never':h=True
        if k<=.002:h=True
        if o.hide_render!=h:o.hide_render=h
        if t in('static','ground') or LAST.get(n)==(k,dz):continue
        LAST[n]=(k,dz);zscale(o,k,z0,dz)
    p=bpy.data.objects['plan_plate'];p.hide_render=q>=178;bpy.data.materials['plan'].node_tree.nodes['fade'].inputs[0].default_value=sm(seg(q,136,178));bpy.data.materials['ground_mix'].node_tree.nodes['fade'].inputs[0].default_value=sm(seg(q,238,284))
def mix_material(name,a,b):
    """a -> b controlled by the node called 'fade'"""
    import itertools;m=bpy.data.materials[a].copy();m.name=name;t=m.node_tree;src=bpy.data.materials[b].node_tree;M={}
    for n in src.nodes:
        if n.type=='OUTPUT_MATERIAL':continue
        c=t.nodes.new(n.bl_idname);M[n]=c
        for p in n.bl_rna.properties:
            if not p.is_readonly and p.identifier not in('name','parent','select','location'):
                try:setattr(c,p.identifier,getattr(n,p.identifier))
                except Exception:pass
        for i,j in zip(n.inputs,c.inputs):
            if hasattr(i,'default_value'):
                try:j.default_value=i.default_value
                except Exception:pass
    so=None
    for l in src.links:
        if l.to_node.type=='OUTPUT_MATERIAL':so=(M[l.from_node],list(l.from_node.outputs).index(l.from_socket));continue
        t.links.new(M[l.from_node].outputs[list(l.from_node.outputs).index(l.from_socket)],M[l.to_node].inputs[list(l.to_node.inputs).index(l.to_socket)])
    o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');s0=o.inputs[0].links[0].from_socket;x=t.nodes.new('ShaderNodeMixShader');x.name='fade';x.inputs[0].default_value=0;t.links.new(s0,x.inputs[1]);t.links.new(so[0].outputs[so[1]],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0]);return m
def sun_blockers(az=61.):
    """one afternoon sun for the whole continuous take. The 2.2 m boundary wall, the hedge on it and off-plot context do not shade the terrace"""
    sun(az);bpy.context.view_layer.update();c=bpy.data.collections.new('sun_blockers');n=0
    for o in bpy.data.objects:
        if o.type not in('MESH','CURVE') or not o.users_collection:continue
        k=o.name.split('.')[0];L=o.matrix_world.translation
        if k in('boundary','boundary_cap','ground_far',*OUTER):continue
        if o.users_collection[0].name=='COL_EXTERIOR_POD' and (34.55<L.y<38.4 or -1.7<L.x<.2) and k not in('bed_soil',):continue
        c.objects.link(o);n+=1
    bpy.data.objects['sun'].light_linking.blocker_collection=c;print('sun blockers',n)
def film_scene():
    """film.blend: look.blend + everything the animation needs"""
    load('look.blend')
    for o in bpy.data.objects:
        if o.name.startswith(('pachira',)):o.hide_render=True;bpy.data.objects[o.name].location.z-=50
    for o in [o for o in bpy.data.objects if o.name.startswith('planter') and abs(o.location.x-2.85)<.05 and abs(o.location.y-29.45)<.05]+[o for o in bpy.data.objects if o.name.startswith('soil') and abs(o.location.x-2.85)<.05 and abs(o.location.y-29.45)<.05]:bpy.data.objects.remove(o)
    pl=bpy.data.objects['plan_plate'];pl.location.z+=.006;bpy.data.collections['COL_PLAN_2D'].hide_render=False;t=bpy.data.materials['plan'].node_tree;o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');s=o.inputs[0].links[0].from_socket;x=t.nodes.new('ShaderNodeMixShader');x.name='fade';x.inputs[0].default_value=0;t.links.new(s,x.inputs[1]);t.links.new(t.nodes.new('ShaderNodeBsdfTransparent').outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0])
    m=mix_material('ground_mix','backdrop','sand');bpy.data.objects['ground_far'].material_slots[0].material=m
    fast.tile_noise();fast.apply_modifiers();clip_plants(inside=True);bpy.data.objects['bounce_master'].hide_render=True;sun_blockers();save('film.blend')
def key_camera(a,b,shot):
    """keyframes only so the renderer can motion-blur the camera"""
    c=bpy.data.objects.get('film_cam')
    if c:c.animation_data_clear()
    for f in range(a-1,b+2):camera(f,shot);c=bpy.data.objects['film_cam'];c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f)
    for fc in c.animation_data.action.layers[0].strips[0].channelbag(c.animation_data.action_slot).fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
def live(f):
    """apply frame f to the live scene"""
    build(f);door(f);camera(f,'main');look(f,'main')
def check():
    for n,s,a,b in(('main','main',0,1055),('master','master',1045,END3D)):
        P=np.array([pose(f,s) for f in range(a,b)]);v=np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1)*30;w=np.degrees(np.abs(np.diff(P[:,3:5],axis=0))).max(1)*30;ac=np.degrees(np.abs(np.diff(P[:,3],2)))*900
        for i in range(0,b-a-1,45):print(n,a+i,np.round(P[i],2),'%.1f m/s %.0f deg/s'%(v[i:i+45].max(),w[i:i+45].max()))
if __name__=='__main__':
    m=sys.argv[1]
    if m=='check':check()
    elif m=='scene':film_scene()
    elif m=='anim':
        o,a,b,st,sc,spp=sys.argv[2],*map(int,sys.argv[3:8]);os.makedirs(o,exist_ok=True);load('film.blend');settings(spp,.2);prepare();s=bpy.context.scene;s.render.resolution_percentage=sc;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.adaptive_min_samples=4;import time
        for f in range(a,b,st):
            sh='master' if f>=1050 else 'main';t=time.time();build(f);door(f);camera(f,sh);look(f,sh);bpy.data.objects['bounce_master'].hide_render=sh!='master';s.render.filepath=f'{o}/{f:04d}.png';bpy.ops.render.render(write_still=True);print('F',f,'%.1fs'%(time.time()-t),flush=True)
