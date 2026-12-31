"""Global-illumination solve. The villa is static, so indirect sun + full sky + lamps are path-traced ONCE per
surface point by Cycles (stored as irradiance/pi in the 'GI' attribute); the sun's direct light, crisp slat shadows,
reflections, glass, DOF and motion blur are still path-traced live in every frame.
usage: python bake_light.py [samples]"""
import bpy, sys, os, time, numpy as np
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
LEAFY=('leaf','leaf_dark','leaf_grey','palm','blade','flower_white','flower_blue','flower_plum','trunk')
def clean(P,N,g,k=64,it=2,fill=False):
    """Monte-Carlo clean-up on co-planar neighbours: clamp outliers to the local median, then a joint
    bilateral average (space + brightness), so contact shadows and light gradients survive."""
    from scipy.spatial import cKDTree
    n=len(P);k=min(k,n)
    if k<8:return g
    F=np.concatenate([P,N*.6],1).astype(np.float32);D,I=cKDTree(F).query(F,k=k,workers=4,distance_upper_bound=.75);bad=I>=n;I=np.where(bad,np.arange(n)[:,None],I);D=np.where(bad,0,D)
    out=np.empty_like(g);step=100000;lum=lambda q:q.mean(-1)
    if fill:                                       # points buried in a wall/slab: refill from the visible neighbours
        g=g.copy();l=lum(g);ok=l>np.maximum(.012,.0)
        for a in range(0,n,step):
            i=I[a:a+step];ll=np.where(ok[i]&~bad[a:a+step],l[i],np.nan)
            with np.errstate(all='ignore'):
                import warnings;warnings.simplefilter('ignore');ok[a:a+step]&=~(l[a:a+step]<.45*np.nanmedian(ll,1))
        for _ in range(6):
            q=np.where(~ok)[0]
            if not len(q):break
            for a in range(0,len(q),step):
                j=q[a:a+step];w=(ok[I[j]]&~bad[j])*np.exp(-D[j]/.08);t=w.sum(1);h=t>1e-6;g[j[h]]=((g[I[j]]*w[...,None]).sum(1)/np.maximum(t,1e-9)[:,None])[h];ok[j[h]]=True
    for a in range(0,n,step):                      # outlier rejection
        i=I[a:a+step];med=np.median(lum(g[i[:,:33]]),1);l=lum(g[a:a+step]);r=np.minimum(l,med*1.12+1e-4)/np.maximum(l,1e-6);out[a:a+step]=g[a:a+step]*r[:,None]
    for t in range(it):
        src=out.copy();L=lum(src)
        for a in range(0,n,step):
            i=I[a:a+step];d=D[a:a+step];s2=np.maximum(np.median(d,1,keepdims=True),.02);pre=np.median(L[i[:,:13]],1)[:,None]
            w=np.exp(-.5*(d/(s2*.9))**2)*np.exp(-.5*((L[i]-pre)/(.13*pre+1e-4))**2);out[a:a+step]=(src[i]*w[...,None]).sum(1)/np.maximum(w.sum(1),1e-9)[:,None]
    return out
def finalize():
    """write the cleaned solution onto the display meshes"""
    bpy.ops.wm.open_mainfile(filepath=BLEND);d=np.load(os.path.join(WORK,'probes.npz'));g=np.load(os.path.join(WORK,'gi.npy'));P,N=d['P'],d['N']
    # narrow soffit under the void wall is coplanar with the kitchen ceiling: take its light from there
    from scipy.spatial import cKDTree
    st=np.where((N[:,2]<-.99)&(abs(P[:,2]-3.4)<.02)&(P[:,0]>9.19)&(P[:,0]<9.39)&(P[:,1]>25.2)&(P[:,1]<30.3))[0];ce=np.unique(d['a_ceiling']);ce=ce[(abs(P[ce,2]-3.4)<.02)&(P[ce,0]<9.12)&(P[ce,0]>8.6)&(g[ce].mean(1)>.02)]
    fix=(st,g[ce][cKDTree(P[ce]).query(P[st]+(-.35,0,0),k=14)[1]].mean(1))
    for k in map(str,d['names']):
        me=bpy.data.objects[k].data;a,b=d['a_'+k],d['b_'+k]
        if k not in LEAFY:
            for q in ([a] if (a==b).all() else [a,b]):
                u=np.unique(q);g[u]=clean(P[u],N[u],g[u],96 if k in ('marble_floor','ceiling','plaster','parquet') else 40,fill=k in ('plaster','ceiling','marble','calacatta','oak','skirting'))
        g[fix[0]]=fix[1]
        c=.5*(g[a]+g[b]);n=len(me.vertices);x=np.ones((n,4),np.float32);x[:,:3]=c;at=me.attributes.new('GI','FLOAT_COLOR','POINT');at.data.foreach_set('color',x.ravel())
    s=bpy.context.scene
    for o in list(bpy.data.objects):
        if o.name.startswith('down'):bpy.data.objects.remove(o)
    for m in bpy.data.materials:m.cycles.emission_sampling='NONE'
    v=s.world.cycles_visibility;v.diffuse=False;s.world.cycles.sampling_method='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=FINAL,compress=False)
if __name__=='__main__':
    if sys.argv[1:]!=['finalize']:run(int(sys.argv[1]) if len(sys.argv)>1 else 192)
    finalize()
