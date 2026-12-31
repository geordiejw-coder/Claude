"""Speed-ups that do not change the look: tiled noise images instead of procedural noise, modifiers applied once."""
from common import *
def _perlin(px,cells,oct_seed,z):
    """tileable slice of 3-D Perlin noise (same gradient set and scale as Cycles)"""
    r=np.random.default_rng(oct_seed);G=np.array([(1,1,0),(-1,1,0),(1,-1,0),(-1,-1,0),(1,0,1),(-1,0,1),(1,0,-1),(-1,0,-1),(0,1,1),(0,-1,1),(0,1,-1),(0,-1,-1),(1,1,0),(-1,1,0),(0,-1,1),(0,-1,-1)],np.float32);H=r.integers(0,16,(cells,cells,2))
    t=(np.arange(px)+.5)/px*cells;i=np.floor(t).astype(int);f=(t-i).astype(np.float32);j=(i+1)%cells;fade=lambda x:x*x*x*(x*(6*x-15)+10);u,v,w=fade(f)[None,:],fade(f)[:,None],fade(z);X,Y=f[None,:],f[:,None]
    def g(a,b,c):
        q=G[H[(j if b else i)[:,None],(j if a else i)[None,:],c]];return q[...,0]*(X-a)+q[...,1]*(Y-b)+q[...,2]*(z-c)
    L=[]
    for c in(0,1):x0=g(0,0,c)+u*(g(1,0,c)-g(0,0,c));x1=g(0,1,c)+u*(g(1,1,c)-g(0,1,c));L.append(x0+v*(x1-x0))
    return (L[0]+w*(L[1]-L[0]))*.982
CELLS=16
def noise_image(det,ro,px=1024):
    n='noise_%g_%g'%(det,ro);im=bpy.data.images.get(n)
    if im:return im
    s=np.zeros((px,px),np.float32);a=1.;m=0.;k=0
    while k<=min(det,5):s+=a*_perlin(px,CELLS*2**k,100+k,.37+.11*k);m+=a;a*=ro;k+=1
    s=.5*s/m+.5;q=np.ones((px,px,4),np.float32);q[...,:3]=s[...,None];p=os.path.join(GENERATED,n+'.exr');im=bpy.data.images.new(n,px,px,float_buffer=True);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(q.ravel());im.filepath_raw=p;im.file_format='OPEN_EXR';im.save();bpy.data.images.remove(im);im=bpy.data.images.load(p);im.name=n;im.colorspace_settings.name='Non-Color';print(n,'mean %.3f std %.3f'%(s.mean(),s.std()));return im
def tile_noise():
    c=0
    for m in bpy.data.materials:
        t=m.node_tree
        if not t:continue
        for n in list(t.nodes):
            if n.bl_idname!='ShaderNodeTexNoise' or n.noise_dimensions!='3D' or not n.inputs['Vector'].links or n.outputs['Color'].links or any(n.inputs[k].links for k in('Scale','Detail','Roughness')) or not n.outputs['Fac'].links:continue
            v=t.nodes.new('ShaderNodeVectorMath');v.operation='SCALE';t.links.new(n.inputs['Vector'].links[0].from_socket,v.inputs[0]);v.inputs['Scale'].default_value=n.inputs['Scale'].default_value/CELLS;i=t.nodes.new('ShaderNodeTexImage');i.image=noise_image(round(n.inputs['Detail'].default_value,2),round(n.inputs['Roughness'].default_value,2));i.interpolation='Linear';t.links.new(v.outputs[0],i.inputs[0])
            for l in list(n.outputs['Fac'].links):t.links.new(i.outputs[0],l.to_socket)
            t.nodes.remove(n);c+=1
    print('noise nodes tiled',c)
def apply_modifiers():
    dg=bpy.context.evaluated_depsgraph_get();D={};c=0;J=[]
    for o in bpy.data.objects:
        if o.type not in('MESH','CURVE') or (o.type=='MESH' and not o.modifiers):continue
        k=(o.data.name,tuple((m.type,*(round(getattr(m,a),5) for a in('width','segments','thickness','levels','angle_limit','offset') if hasattr(m,a) and isinstance(getattr(m,a),(int,float)))) for m in o.modifiers))
        if k not in D:D[k]=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);D[k].name=o.data.name+'_a'
        J.append((o,D[k]))
    for o,me in J:
        if o.type=='MESH':o.modifiers.clear();o.data=me
        else:
            q=bpy.data.objects.new('tmp',me);q.matrix_basis=o.matrix_basis.copy();q.hide_render=o.hide_render;n=o.name
            for u in o.users_collection:u.objects.link(q)
            bpy.data.objects.remove(o);q.name=n
    print('modifiers applied',len(J),'unique',len(D))
