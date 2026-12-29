"""Global-illumination solve. The villa is static, so indirect sun + full sky + lamps are path-traced ONCE per
surface point by Cycles (stored as irradiance/pi in the 'GI' attribute); the sun's direct light, crisp slat shadows,
reflections, glass, DOF and motion blur are still path-traced live in every frame.
usage: python bake_light.py [samples]"""
import bpy, sys, os, time, numpy as np, scipy.sparse as sp
from plan import *
from scene import BLEND, FINAL
def probe_mesh(P,N):
    n=len(P);u=np.cross(N,np.where(np.abs(N[:,2:])<.9,[[0,0,1.]],[[1.,0,0]]));u/=np.linalg.norm(u,axis=1,keepdims=True);v=np.cross(N,u);r=.0015
    V=np.stack([P+u*r,P+(-.5*u+.866*v)*r,P+(-.5*u-.866*v)*r],1).reshape(-1,3).astype(np.float32)
    me=bpy.data.meshes.new('probe');me.vertices.add(3*n);me.vertices.foreach_set('co',V.ravel());me.loops.add(3*n);me.loops.foreach_set('vertex_index',np.arange(3*n,dtype=np.int32));me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(n,dtype=np.int32)*3);me.update(calc_edges=True)
    m=bpy.data.materials.new('probe');m.use_nodes=True;t=m.node_tree;t.nodes.clear();d=t.nodes.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(1,1,1,1);o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(d.outputs[0],o.inputs[0]);me.materials.append(m)
    ob=bpy.data.objects.new('probe',me);bpy.context.scene.collection.objects.link(ob)
    for k in ('camera','diffuse','glossy','transmission','volume_scatter','shadow'):setattr(ob,'visible_'+k,False)
    return ob
def run(spp=192):
    bpy.ops.wm.open_mainfile(filepath=BLEND);s=bpy.context.scene;c=s.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=False;c.max_bounces=10;c.diffuse_bounces=7;c.glossy_bounces=3;c.transmission_bounces=4;c.transparent_max_bounces=24;c.sample_clamp_indirect=6.;c.caustics_reflective=False;c.caustics_refractive=False;c.blur_glossy=1.
    d=np.load(os.path.join(WORK,'probes.npz'));P,N=d['P'],d['N'];ob=probe_mesh(P,N);me=ob.data
    for o in bpy.data.objects:o.select_set(False)
    ob.select_set(True);bpy.context.view_layer.objects.active=ob;out=[]
    def bake(name,filt):
        t=time.time();a=me.color_attributes.new(name=name,type='FLOAT_COLOR',domain='POINT');me.color_attributes.active_color=a;s.render.bake.target='VERTEX_COLORS'
        bpy.ops.object.bake(type='DIFFUSE',pass_filter=filt,target='VERTEX_COLORS',use_clear=True);x=np.empty(len(me.vertices)*4,np.float32);me.color_attributes[name].data.foreach_get('color',x);x=x.reshape(-1,3,4)[...,:3];print(name,'%.0fs'%(time.time()-t),x.mean((0,1)),flush=True)
        return x.mean(1),x
    i,xi=bake('ind',{'INDIRECT'});bpy.data.objects['sun'].hide_render=True;j,xj=bake('dir',{'DIRECT'});bpy.data.objects['sun'].hide_render=False
    g=i+j;print('noise est',float(np.median((xi+xj).std(1).mean(1)/np.maximum(g.mean(1),1e-3))/3**.5));np.save(os.path.join(WORK,'gi.npy'),g.astype(np.float32))
def finalize():
    """write the solution onto the display meshes (edge-aware smoothing along each surface only)"""
    bpy.ops.wm.open_mainfile(filepath=BLEND);d=np.load(os.path.join(WORK,'probes.npz'));g=np.load(os.path.join(WORK,'gi.npy'))
    for k in d['names']:
        me=bpy.data.objects[str(k)].data;a,b=d['a_'+str(k)],d['b_'+str(k)];c=.5*(g[a]+g[b]);n=len(me.vertices)
        if len(me.edges) and (a==b).all():
            e=np.empty(len(me.edges)*2,np.int32);me.edges.foreach_get('vertices',e);e=e.reshape(-1,2);A=sp.coo_matrix((np.ones(len(e)*2,np.float32),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();deg=np.maximum(np.asarray(A.sum(1)).ravel(),1)[:,None]
            for _ in range(int(os.environ.get('GI_SMOOTH','5'))):
                m=(A@c)/deg;w=np.exp(-((m-c).mean(1,keepdims=True)/(.18*c.mean(1,keepdims=True)+1e-3))**2);c=c*(1-.6*w)+m*.6*w
        x=np.ones((n,4),np.float32);x[:,:3]=c;at=me.attributes.new('GI','FLOAT_COLOR','POINT');at.data.foreach_set('color',x.ravel())
    s=bpy.context.scene
    for o in list(bpy.data.objects):
        if o.name.startswith('down'):bpy.data.objects.remove(o)
    for m in bpy.data.materials:m.cycles.emission_sampling='NONE'
    v=s.world.cycles_visibility;v.diffuse=False;s.world.cycles.sampling_method='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=FINAL,compress=False)
if __name__=='__main__':
    if sys.argv[1:]!=['finalize']:run(int(sys.argv[1]) if len(sys.argv)>1 else 192)
    finalize()
