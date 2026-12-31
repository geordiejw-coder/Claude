"""The 50 s film (24 fps, 1200 frames): camera path, build-up animation, per-frame grade, dusk.  Everything is a pure function
of the frame number, so any frame can be rendered alone and an interrupted render resumes exactly.
 python film.py check | scene | anim OUT SHOT a b step scale spp"""
from lookdev import *
from scipy.interpolate import CubicSpline, PchipInterpolator
import fast
from core.layout import FPS,TOTAL,SHOTS,CUTS,BED
_T=PchipInterpolator(*LY.BEAT_KEYS)
def beat(n,shot):
    """film frame -> position on the camera/animation keys (30ths of a second of the original storyboard)"""
    if shot in('live','living'):return float(_T(min(max(n,0),582))+(max(n-582,0)*1.32 if n>582 else 0))+(min(n,0)*1.25)
    if shot=='kitchen':b,s,r=LY.BEAT_KITCHEN;return b+(n-s)*r
    if shot=='master':b,s,r=LY.BEAT_MASTER;return b+(n-s)*r
    return float(n)
def sm(u):u=min(max(u,0.),1.);return u*u*u*(u*(6*u-15)+10)
def out(u):u=min(max(u,0.),1.);return 1-(1-u)**3
def seg(f,a,b):return (f-a)/(b-a)
# ---------------------------------------------------------------- camera
_o=np.array(LY.CAM_ORBIT);_O=PchipInterpolator(_o[:,0],np.column_stack([_o[:,1:6],np.log(_o[:,6:8])]));_OS=None
def orbit(f):
    """shape-preserving keys, then a 21-frame Gaussian so speed never kinks"""
    w=np.exp(-.5*(np.arange(-14,15)/6.)**2);w/=w.sum();q=(_O(np.clip(f+np.arange(-14,15),0,_o[-1,0]))*w[:,None]).sum(0);a,e=math.radians(q[3]),math.radians(q[4]);R,l=np.exp(q[5:7])
    return np.array([q[0]+R*math.cos(e)*math.cos(a),q[1]+R*math.cos(e)*math.sin(a),q[2]+R*math.sin(e),a+math.pi,-e]),l
def _walk(K):
    f=np.array([k[0] for k in K],float);p=np.array([k[1] for k in K],float);t=np.array([k[2] for k in K],float);d=t-p;return CubicSpline(f,np.column_stack([p,np.unwrap(np.arctan2(d[:,1],d[:,0])),np.arctan2(d[:,2],np.hypot(d[:,0],d[:,1]))]),bc_type='natural')
_W=_walk(LY.CAM_WALK);_M=_walk(LY.CAM_MASTER)
def pose(f,shot):
    if shot=='dusk':return dusk_pose(f)
    if shot!='master':shot='main'
    if shot=='master':return (*_M(f),LY.LENS_MASTER)
    f0,f1=LY.CAM_BLEND;lw=LY.LENS_WALK
    if f>=f1:
        b=_W(f);b[3]+=2*math.pi;return (*b,lw)
    a,l=orbit(f)
    if f<=f0:return (*a,l)
    b=_W(f);b[3]+=2*math.pi;u=sm(seg(f,f0,f1));return (*(a+(b-a)*u),l+(lw-l)*u)
def dusk_pose(n):
    """back at the exterior hero angle, one slow continuous pull-back"""
    K=LY.CAM_DUSK;u=(n-K['start'])/K['frames'];u=u+.06*math.sin(math.pi*u);v=lambda k:K[k][0]+K[k][1]*u;D=v('dist');a,e=math.radians(v('azimuth')),math.radians(v('elev'));T_=[p+q*u for p,q in zip(*K['target'])]
    return np.array([T_[0]+D*math.cos(e)*math.cos(a),T_[1]+D*math.cos(e)*math.sin(a),T_[2]+D*math.sin(e),a+math.pi,-e,K['lens']])
def camera(f,shot):
    c=bpy.data.objects.get('film_cam')
    if c is None:
        d=bpy.data.cameras.new('film_cam');d.sensor_fit='VERTICAL';d.sensor_width,d.sensor_height=LY.SENSOR;d.clip_start=.05;d.clip_end=900;d.dof.use_dof=True;c=bpy.data.objects.new('film_cam',d);bpy.context.scene.collection.objects.link(c);bpy.context.scene.camera=c
    x,y,z,yaw,pit,l=pose(f,shot);c.location=(x,y,z);c.rotation_euler=(math.pi/2+pit,0,yaw-math.pi/2);c.data.lens=l
    if shot=='dusk':fd=LY.CAM_DUSK['focus']
    elif shot=='master':fd=np.interp(f,*LY.FOCUS_MASTER)
    elif f<LY.CAM_BLEND[1]:fd=max(8,math.exp(_O(min(f,_o[-1,0]))[5]))
    else:fd=np.interp(f,*LY.FOCUS_WALK)
    c.data.dof.focus_distance=float(fd);c.data.dof.aperture_fstop=4.5 if shot!='dusk' and (f>426 or shot=='master') else 8.
# ---------------------------------------------------------------- grade (exposure, white point, tint) riding between the approved stills
GR=[(0,.28,5900,10),(120,-.1,5700,10),(250,-.1,5700,10),(322,.22,5900,10),(410,.38,5800,10),(470,.70,4200,-2),(560,.75,4000,-4),(740,.75,4000,-4),(860,1.05,3650,-1),(1060,1.05,3650,-1)]
def grade_at(f,shot):
    if shot=='master':return 1.15,4450.,4.
    if shot=='dusk':return DUSK['exp'],DUSK['wb'],DUSK['tint']
    k=np.array(GR,float);return tuple(float(PchipInterpolator(k[:,0],k[:,i])(min(f,1060))) for i in(1,2,3))
def look(f,shot):
    v=bpy.context.scene.view_settings;v.exposure,v.white_balance_temperature,v.white_balance_tint=grade_at(f,shot)
# ---------------------------------------------------------------- build-up
def zscale(o,k,z0,dz=0.):
    B=BASE[o.name]
    o.matrix_basis=mathutils.Matrix.Translation((0,0,z0+dz))@mathutils.Matrix.Diagonal((1,1,max(k,.001),1))@mathutils.Matrix.Translation((0,0,-z0))@B
BASE={};ROLE={};LAMPS={};LAST={}
DUSK=dict(exp=1.9,wb=5200.,tint=0.)
def trim_plants():
    """outdoor plants stand close to the house: drop every leaf face that would poke through a wall or window into a room (vertex order untouched)"""
    import numpy as np,bmesh
    Z=LY.REAR_ROOMS;(px0,px1),(py0,py1),(x0,x1),(y0,y1)=Z['plant_x'],Z['plant_y'],Z['x'],Z['y']
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.name.startswith(('palm','tree_small_02')) or px0<o.matrix_world.translation.x<px1 and py0<o.matrix_world.translation.y<py1:continue
        me=o.data;v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);M=np.array(o.matrix_world);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];k=(v[:,0]>x0)&(v[:,0]<x1)&(v[:,1]>y0)&(v[:,1]<np.where(v[:,2]>Z['upper_z'],Z['y_upper'],y1))&(v[:,2]<Z['top'])
        if not k.any():continue
        if me.users>1:me=o.data=me.copy()
        bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();f=[q for q in bm.faces if any(k[w.index] for w in q.verts)];bmesh.ops.delete(bm,geom=f,context='FACES_ONLY');bm.to_mesh(me);bm.free();assert len(me.vertices)==len(v);print('TRIM',o.name,len(f),flush=True)
def prepare():
    """classify every object once: what it is and when it rises"""
    bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type not in('MESH','CURVE') or not o.users_collection or o.parent or o.hide_render:continue
        c=o.users_collection[0].name;n=o.name.split('.')[0];b=[o.matrix_world@mathutils.Vector(q) for q in o.bound_box];z0,z1=min(q.z for q in b),max(q.z for q in b);x,y=sum(q.x for q in b)/8,sum(q.y for q in b)/8;L=o.matrix_basis.translation;r=None
        if c=='COL_SHELL_GF':
            if n in('floor_GF',):r=('static',)
            else:
                g=LY.wing(x,y);r=('gf',{'annex':0,'west':5,'east':11,'rear':16}[g])
        elif c=='COL_SHELL_FF':r=('slab',) if z1<=FF+.03 and z0>=GC-.02 else ('ff',{True:0,False:8}[y<LY.WING_SPLIT_Y])
        elif c=='COL_ROOF_CEILINGS':r=('roof',)
        elif c=='COL_FURNITURE':
            if n.startswith(('cord','spot','down','bp_cord','halo_wire')) or z0>FF+2.3:r=('hung',)
            else:r=('furn',FF if (z0+z1)/2>3.3 else 0.,y)
        elif c=='COL_EXTERIOR_POD':
            r=('ground',) if n=='ground_far' else ('turf',) if n=='turf' else ('line',) if n=='plot_line' else ('bed',y,x) if n=='bed_mulch' else ('park',) if n.startswith('park_') else ('flat',) if z1<.03 else ('garden',y,x)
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
    d.matrix_basis=mathutils.Matrix.Translation((LY.PATIO_SLIDE*sm(seg(f,362,408)),0,0))@mathutils.Matrix.Diagonal((1,1,max(k,.001),1))@BASE['patio_slide']
def build(f):
    """state of the villa at frame f (only animated before frame 292; static afterwards)"""
    yg,yf=LY.RISE_FROM_Y['garden'],LY.RISE_FROM_Y['furniture'];q=min(f,300);g=sm(seg(q,206,242))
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
        elif t=='furn':k=out(seg(q,146+(yf-r[2])*1.5,170+(yf-r[2])*1.5)) if r[1]>1 else out(seg(q,96,130));z0=r[1]
        elif t=='hung':h=q<276
        elif t=='flat':k0=out(seg(q,126,150));dz=-.05*(1-k0);h=k0<=0
        elif t=='bed':a0=138+(yg-r[1])*.7+r[2]*.35;k0=out(seg(q,a0,a0+16));dz=-.05*(1-k0);h=k0<=0
        elif t=='turf':k=out(seg(q,130,160));z0=LY.TURF_Z
        elif t=='fill':k=out(seg(q,130,160))*(1-sm(seg(q,r[1]+2,r[1]+12)));z0=LY.TURF_Z
        elif t in('line','park'):h=q<(108 if t=='line' else 150) or (t=='line' and q>=296)
        elif t=='garden':k=out(seg(q,150+(yg-r[1])*1.15+r[2]*.5,184+(yg-r[1])*1.15+r[2]*.5));z0=-.1
        if k<=.002:h=True
        if o.hide_render!=h:o.hide_render=h
        if t in('static','ground','line','park') or LAST.get(n)==(k,dz):continue
        LAST[n]=(k,dz);zscale(o,k,z0,dz)
    fade=lambda m,v:setattr(bpy.data.materials[m].node_tree.nodes['fade'].inputs[0 if m=='ground_mix' else 1],'default_value',v)
    bpy.data.objects['plan_plate'].hide_render=q>=148;fade('plan',1-sm(seg(q,104,148)));fade('ground_mix',sm(seg(q,92,146)));fade('plot_line',sm(seg(q,108,150))*(1-sm(seg(q,262,296))))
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
        if n.name=='haze':c.name='haze'
        for i,j in zip(n.inputs,c.inputs):
            if hasattr(i,'default_value'):
                try:j.default_value=i.default_value
                except Exception:pass
    so=None
    for l in src.links:
        if l.to_node.type=='OUTPUT_MATERIAL':so=(M[l.from_node],list(l.from_node.outputs).index(l.from_socket));continue
        t.links.new(M[l.from_node].outputs[list(l.from_node.outputs).index(l.from_socket)],M[l.to_node].inputs[list(l.to_node.inputs).index(l.to_socket)])
    o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');s0=o.inputs[0].links[0].from_socket;x=t.nodes.new('ShaderNodeMixShader');x.name='fade';x.inputs[0].default_value=0;t.links.new(s0,x.inputs[1]);t.links.new(so[0].outputs[so[1]],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0]);return m
def film_scene():
    """film.blend: look.blend + everything the animation needs"""
    load('look.blend')
    bpy.data.objects['plan_plate'].location.z+=.008;bpy.data.collections['COL_PLAN_2D'].hide_render=False
    bpy.data.objects['ground_far'].material_slots[0].material=mix_material('ground_mix','backdrop','lawn')
    fast.tile_noise();fast.apply_modifiers();trim_plants();bpy.data.objects['bounce_master'].hide_render=True;sun(LY.SUN_AZIMUTH['day']);save('film.blend')
def uplight(x,y,z,tx,ty,tz,w,ang=46,soft=.04,name='up'):
    l=bpy.data.lights.new(name,'SPOT');l.energy=w;l.spot_size=math.radians(ang);l.spot_blend=.8;l.shadow_soft_size=soft;l.use_temperature=True;l.temperature=2700;o=bpy.data.objects.new('U_'+name,l);p=mathutils.Vector((x,y,z));o.location=p;o.rotation_euler=(mathutils.Vector((tx,ty,tz))-p).to_track_quat('-Z','Y').to_euler();bpy.context.scene.collection.objects.link(o)
def dusk():
    """blue hour: deep blue sky, every interior lamp warm 2700 K, garden uplights on.  Call after prepare(); build(400)"""
    s=bpy.context.scene;bpy.data.objects['sun'].hide_render=True
    for o in [o for o in bpy.data.objects if o.type=='LIGHT' and o.data.cycles.is_portal]:bpy.data.objects.remove(o)
    for o in bpy.data.objects:
        if o.type=='LIGHT' and o.name!='sun':o.data.use_temperature=True;o.data.temperature=2700;o.data.energy*=1.0 if o.data.type=='SPOT' else 1.2
    W_=bpy.data.worlds.new('dusk');s.world=W_;W_.use_nodes=True;t=W_.node_tree;t.nodes.clear();L_=t.links.new;c=t.nodes.new('ShaderNodeTexCoord');z=t.nodes.new('ShaderNodeSeparateXYZ');L_(c.outputs['Generated'],z.inputs[0]);k=t.nodes.new('ShaderNodeValToRGB');k.color_ramp.interpolation='B_SPLINE';L_(z.outputs[2],k.inputs[0]);R=k.color_ramp
    for i,(p,q) in enumerate(((0.,(.155,.170,.235)),(.07,(.110,.155,.275)),(.22,(.047,.098,.245)),(.55,(.016,.045,.150)),(1.,(.008,.024,.090)))):
        e=R.elements[i] if i<2 else R.elements.new(p);e.position=p;e.color=(*q,1)
    b=t.nodes.new('ShaderNodeBackground');b.inputs[1].default_value=1.25;lp=t.nodes.new('ShaderNodeLightPath');x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[7].default_value=(.275,.275,.29,1);L_(lp.outputs['Is Camera Ray'],x.inputs[0]);L_(k.outputs[0],x.inputs[6]);L_(x.outputs[2],b.inputs[0]);o=t.nodes.new('ShaderNodeOutputWorld');L_(b.outputs[0],o.inputs[0]);W_.cycles.sampling_method='AUTOMATIC'
    # practicals the rooms need when seen from outside
    for n,x,y,z,w in LY.DUSK_ROOM_LAMPS:
        l=bpy.data.lights.new(n,'POINT');l.energy=w;l.shadow_soft_size=.22;l.use_temperature=True;l.temperature=2700;q=bpy.data.objects.new('U_'+n,l);q.location=(x,y,z);q.visible_camera=False;q.visible_glossy=False;q.visible_transmission=False;s.collection.objects.link(q)
    for a in LY.DUSK_UPLIGHTS:uplight(*a[:6],a[6]*2.7,ang=a[7])
    S=LY.DUSK_SOFFIT
    for x in S['x']:uplight(x,S['y'],S['z'],x,S['aim_y'],0,S['watt'],ang=105,name='soffit')          # recessed canopy downlights grazing terrace and lawn edge
    bpy.data.materials['ground_mix'].node_tree.nodes['haze'].inputs[0].default_value=(.030,.050,.105,1)
    # flat-roof gravel: warm and dark at dusk, so the sky's blue on it cannot be mistaken for water
    m=bpy.data.materials['roof_gravel'];t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');i=b.inputs['Base Color'];x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1.;x.inputs[7].default_value=(.30,.16,.075,1)
    if i.is_linked:q=i.links[0].from_socket;t.links.new(q,x.inputs[6])
    else:x.inputs[6].default_value=i.default_value
    t.links.new(x.outputs[2],i);b.inputs['Specular IOR Level'].default_value=.05
def key_camera(a,b,shot):
    """keyframes only so the renderer can motion-blur the camera"""
    c=bpy.data.objects.get('film_cam')
    if c:c.animation_data_clear()
    for f in range(a-1,b+2):camera(beat(f,shot),shot);c=bpy.data.objects['film_cam'];c.keyframe_insert('location',frame=f);c.keyframe_insert('rotation_euler',frame=f)
    for fc in c.animation_data.action.layers[0].strips[0].channelbag(c.animation_data.action_slot).fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
def fill_turf():
    """while the house builds, grow turf in the slots kept for beds and pod too, so the lawn is never seen with holes; it sinks as each one arrives"""
    import numpy as np
    from furnish import DRIFT,PAVED,HOUSE
    src=next(o.data for o in bpy.data.objects if o.name.startswith('turf') and len(o.data.vertices)==28000);n=5600;V=np.empty(n*15,np.float32);src.vertices.foreach_get('co',V);V=V.reshape(n,5,3);uv=np.empty(n*14,np.float32);src.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(n,7,2);c0=V[:,:2,:2].mean(1);pod=HOUSE[-1]
    holes=[(cx-w/2-.1,cx+w/2+.1,cy-d/2-.1,cy+d/2+.1,(cx,cy,(w+.06)/2,(d+.06)/2),138+(LY.RISE_FROM_Y['garden']-cy)*.7+cx*.35) for cx,cy,w,d,_ in DRIFT]+[(*pod,None,166.)]
    for x0,x1,y0,y1,e,a0 in holes:
        P,U=[],[];cx,cy=(x0+x1)/2,(y0+y1)/2
        for i in range(math.floor(x0),math.ceil(x1)):
            for j in range(math.floor(y0),math.ceil(y1)):
                x,y=c0[:,0]+i,c0[:,1]+j;k=(x>x0)&(x<x1)&(y>y0)&(y<y1)
                if e:k&=(np.abs((x-e[0])/e[2])**2.6+np.abs((y-e[1])/e[3])**2.6)<=1.02
                for a,b,c,d in PAVED+[h for h in HOUSE if h is not pod]:k&=~((x>a-.012)&(x<b+.012)&(y>c-.012)&(y<d+.012))
                P.append(V[k]+np.array([i-cx,j-cy,0],np.float32));U.append(uv[k])
        P=np.concatenate(P);U=np.concatenate(U);m=len(P)
        if not m:continue
        me=bpy.data.meshes.new('fill');q=np.arange(m)[:,None]*5;me.vertices.add(5*m);me.vertices.foreach_set('co',P.ravel().astype(np.float32));me.loops.add(7*m);me.loops.foreach_set('vertex_index',np.concatenate([q+np.array([0,1,3,2]),q+np.array([2,3,4])],1).ravel().astype(np.int32));me.polygons.add(2*m);me.polygons.foreach_set('loop_start',(np.arange(m)[:,None]*7+np.array([0,4])).ravel().astype(np.int32));me.update(calc_edges=True);me.uv_layers.new(name='UVMap').data.foreach_set('uv',U.ravel().astype(np.float32));me.shade_smooth();me.materials.append(src.materials[0])
        o=bpy.data.objects.new('fill',me);bpy.data.collections['COL_EXTERIOR_POD'].objects.link(o);o.matrix_basis=mathutils.Matrix.Translation((cx,cy,LY.TURF_Z));BASE[o.name]=o.matrix_basis.copy();ROLE[o.name]=('fill',a0)
    bpy.context.view_layer.update()
def state(shot):
    """one-off scene state for a live-lit shot"""
    prepare()
    if shot=='live':fill_turf()
    if shot=='dusk':build(400);door(320);dusk()
    if shot=='master':build(400);door(420);sun(LY.SUN_AZIMUTH['master']);bpy.data.objects['bounce_master'].hide_render=False
def tick(n,shot):
    """apply film frame n"""
    b=beat(n,shot)
    if shot in('live','living','kitchen'):build(b);door(b)
    camera(b,shot);look(b,shot)
def bed_view():
    """share of the bed inside the frame over the master shot"""
    P=[(x,y,FF+z) for x in(BED[0],BED[1]) for y in(BED[2],BED[3]) for z in(0.1,1.15)];o=[]
    for n in range(792,1009,18):
        x,y,z,yaw,pit,l=pose(beat(n,'master'),'master');R=np.array(mathutils.Euler((math.pi/2+pit,0,yaw-math.pi/2)).to_matrix());q=(np.array(P)-[x,y,z])@R;u=q[:,0]/-q[:,2]*l/(LY.SENSOR[0]/2);v=q[:,1]/-q[:,2]*l/(LY.SENSOR[1]/2);o.append((n,round(u.min(),2),round(u.max(),2),round(v.min(),2),round(v.max(),2)))
    return o
def check():
    for s,(a,b) in SHOTS.items():
        P=np.array([pose(beat(n,s),s) for n in range(a,b)]);v=np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1)*FPS;w=np.degrees(np.abs(np.diff(P[:,3:5],axis=0))).max(1)*FPS
        for i in range(0,b-a-1,36):print(s,a+i,np.round(P[i],2),'%.1f m/s %.0f deg/s'%(v[i:i+36].max(),w[i:i+36].max()))
    for q in bed_view():print('bed',q)
if __name__=='__main__':
    m=sys.argv[1]
    if m=='check':check()
    elif m=='scene':film_scene()
    elif m=='anim':
        import time;o,sh,a,b,st,sc,spp=sys.argv[2],sys.argv[3],*map(int,sys.argv[4:9]);os.makedirs(o,exist_ok=True);load('film.blend');settings(spp,.1);s=bpy.context.scene;s.render.resolution_percentage=sc;s.cycles.max_bounces=6;s.cycles.diffuse_bounces=3;s.cycles.adaptive_min_samples=6;state(sh)
        for n in range(a,b,st):
            t=time.time();tick(n,sh);s.render.filepath=f'{o}/{sh}_{n:04d}.png';bpy.ops.render.render(write_still=True);print('F',sh,n,'%.1fs'%(time.time()-t),flush=True)
