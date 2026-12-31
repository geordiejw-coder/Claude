"""Pre-calculated lighting for the interior takes.  The rooms are static, so sky + lamps + every bounce of sun light are
path-traced ONCE per surface point (irradiance/pi, plus its directional gradient so weave, grain and relief still read);
direct sun, slat shadows, reflections, glass, depth of field and motion blur stay live in every frame.
 python bake.py mesh  day|master      densify the visible surfaces, write probes      (blend/film.blend -> cache/dense_X.blend)
 python bake.py solve day|master SPP  path-trace the probes                           (-> cache/gi_X_*.npy, resumable per pass)
 python bake.py apply day|master      clean, store on the meshes, rewire materials    (-> blend/lit_X.blend)"""
from film import *
import time,bmesh
SH=sys.argv[2] if len(sys.argv)>2 else 'day';AZM=LY.SUN_AZIMUTH[SH];ROOM=LY.BAKE_REGION[SH];WORK=CACHE
LEAFY=('park_','searsia','didelta','wild','grass','tree_small_02_LOD1','island_tree','turf','palm','pachira','food','shrub')
CLOTH=('drape','sheer','shade_glow','paper_glow')          # thin, lit from both sides
def leafy(o):return o.name.startswith(LEAFY) and 'trunk' not in o.name
def static():
    """the finished villa at the hand-over frame, sun and set dressing of this take"""
    load('film.blend');prepare();build(400);door(420);bpy.context.view_layer.update()
    bpy.data.objects['bounce_master'].hide_render=SH!='master';sun(AZM);bpy.context.scene.render.film_transparent=False
def poses():
    return [pose(beat(n,q),q) for q in(('living','kitchen') if SH=='day' else('master',)) for n in range(SHOTS[q][0]-2,SHOTS[q][1]+3,6)]
def seen():
    """objects hit by camera rays along the take, looking through glass, cloth and foliage"""
    s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();hid=[o for o in bpy.data.objects if o.hide_render and not o.hide_viewport];S=set()
    for o in hid:o.hide_viewport=True
    dg.update()
    for p in poses()[::3]:
        o=mathutils.Vector(p[:3]);R=mathutils.Euler((math.pi/2+p[4],0,p[3]-math.pi/2)).to_matrix()
        for i in range(34):
            for j in range(60):
                d=R@mathutils.Vector(((i-16.5)/33*LY.SENSOR[0]/p[5],(j-29.5)/59*LY.SENSOR[1]/p[5],-1)).normalized();q=o.copy()
                for _ in range(9):
                    h,l,n,_i,b,_m=s.ray_cast(dg,q,d)
                    if not h:break
                    S.add(b.original.name if hasattr(b,'original') else b.name);m=b.name
                    if not(m.startswith(('glass','patio_glass','curtain','balcony_glass','clear','upper_glass','upper_shelf','guard')) or m.startswith(LEAFY)):break
                    q=l+d*.004
    for o in hid:o.hide_viewport=False
    print('seen',len(S),flush=True);json.dump(sorted(S),open(f'{WORK}/seen_{SH}.json','w'));return S
def densify(o,h,room=None):
    """conforming grid cut at spacing h, hard edges split so every face group carries its own light"""
    me=o.data.copy();M=o.matrix_world;bm=bmesh.new();bm.from_mesh(me);bb=[(min(v.co[i] for v in bm.verts),max(v.co[i] for v in bm.verts)) for i in range(3)];sc=M.to_scale()
    for ax in range(3):
        a,b=bb[ax];L=(b-a)*abs(sc[ax]);n=int(L/h)
        if L<h*1.6 or n<1:continue
        nn=[0,0,0];nn[ax]=1
        cuts=[a+(b-a)*i/(n+1) for i in range(1,n+1)]
        if room:                                                 # shell: fine grid only where the take can see it
            u,w=(room[2*ax]-M.translation[ax]),(room[2*ax+1]-M.translation[ax]);cuts=[c for i,c in enumerate(cuts) if u-h<c<w+h or i%12==0]
        if L>60:u,w=LY.BAKE_GROUND_CUTS[ax];cuts=[c for c in cuts if u<c+M.translation[ax]<w]
        for c in cuts:
            co=[0,0,0];co[ax]=c
            bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],dist=1e-5,plane_co=co,plane_no=nn)
    bm.normal_update();bmesh.ops.split_edges(bm,edges=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>math.radians(38)]);bm.to_mesh(me);bm.free();return me
def world(o):
    me=o.data;n=len(me.vertices);v=np.empty(n*3,np.float32);me.vertices.foreach_get('co',v);k=np.empty(n*3,np.float32);me.vertex_normals.foreach_get('vector',k);M=np.array(o.matrix_world);R=np.linalg.inv(M[:3,:3]).T;k=k.reshape(-1,3)@R.T;return v.reshape(-1,3)@M[:3,:3].T+M[:3,3],k/np.maximum(np.linalg.norm(k,axis=1,keepdims=True),1e-9)
def mesh():
    t=time.time();static();S=set(json.load(open(f'{WORK}/seen_{SH}.json'))) if os.path.exists(f'{WORK}/seen_{SH}.json') else seen();P,N,J,K=[],[],{},{};n=0;G=LY.BAKE_LAWN_VIEW;(gx,gy),gc,U_=G['centre'],G['court'],LY.BAKE_LEAFY_UNSEEN;x0,x1,y0,y1,z0,z1=ROOM;r=np.random.default_rng(1);drop=0
    for o in list(bpy.data.objects):
        if o.type!='MESH' or o.hide_render:continue
        b=[o.matrix_world@mathutils.Vector(q) for q in o.bound_box];lo=[min(q[i] for q in b) for i in range(3)];hi=[max(q[i] for q in b) for i in range(3)]
        inr=lo[0]<x1 and hi[0]>x0 and lo[1]<y1 and hi[1]>y0 and lo[2]<z1 and hi[2]>z0;name=o.data.materials[0].name if o.data.materials and o.data.materials[0] else ''
        if name.startswith(('glass','clear_glass')):continue
        if inr and SH=='day' and lo[2]>FF-.2 and hi[0]<LY.BAKE_KITCHEN_X:inr=False      # first-floor bedroom sits over the kitchen
        far=not inr and len(o.data.vertices)>4000 and o.users_collection[0].name in('COL_FURNITURE','COL_EXTERIOR_POD') and not o.name.startswith(('bed_soil','terrace','court'))
        cx,cy=(lo[0]+hi[0])/2,(lo[1]+hi[1])/2;view=SH=='day' and (o.name.startswith('turf') and (cy>G['rear_y'] and math.hypot(cx-gx,cy-gy)<G['r'] or gc[2]<cy<gc[3] and gc[0]<cx<gc[1]) or o.name.startswith('park_') and cy>G['park_y'])
        if o.name not in S and not view and not(inr and not leafy(o)):o['unseen']=1 if ROLE.get(o.name,('',))[0] in('park','turf','line','bed') or (leafy(o) and SH=='day' and (o.matrix_world.translation.y<U_['y'] or o.matrix_world.translation.x>U_['x'])) or (leafy(o) and SH=='master') else 2;drop+=1;continue
        if leafy(o) or far:
            V,Q=world(o);kk=96 if not o.name.startswith(('park_','turf')) else 24;i=r.integers(0,len(V),kk);P+=[V[i],V[i]];N+=[Q[i],-Q[i] if leafy(o) else Q[i]];K[o.name]=(n,n+2*kk);n+=2*kk;continue
        t0=time.time();size=max(hi[i]-lo[i] for i in range(3));big=o.name.startswith(('walls_','slab_FF','floor_GF','roof_slab','void_band','parquet'))
        if inr and big:
            # finest where the camera lives: split off nothing, just use a fine grid on the shell
            h=.05
        elif inr:h=.05 if size<4 else .08
        else:h=.45
        if o.users_collection[0].name=='COL_EXTERIOR_POD':h=.22 if inr else .6
        if size>h*1.6 and len(o.data.vertices)<60000:o.data=densify(o,h,ROOM if big else None)
        else:o.data=o.data.copy()
        V,Q=world(o);m=len(V);c=any(q and q.name in CLOTH for q in o.data.materials);P.append(V);N.append(Q);a=n;n+=m
        if c:P.append(V);N.append(-Q);n+=m
        J[o.name]=(a,m,int(c))
        if time.time()-t0>8 or m>30000:print('  ',o.name,m,'%.0fs'%(time.time()-t),flush=True)
    P=np.concatenate(P).astype(np.float32);N=np.concatenate(N).astype(np.float32);np.savez(f'{WORK}/probes_{SH}.npz',P=P,N=N);json.dump(dict(dense=J,leafy=K),open(f'{WORK}/probes_{SH}.json','w'));print('probes',len(P),'dense',len(J),'plants',len(K),'unseen',drop,'%.0fs'%(time.time()-t));save(f'../cache/dense_{SH}.blend')
def probe_mesh(P,N,tilt=None):
    n=len(P);u=np.cross(N,np.where(np.abs(N[:,2:])<.9,[[0,0,1.]],[[1.,0,0]]));u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-9);v=np.cross(N,u);r=.0015;P=P+N*.003;A=[(1,0),(-.5,.866),(-.5,-.866)]
    V=np.stack([P+(u*a+v*b)*r for a,b in A],1).reshape(-1,3).astype(np.float32);me=bpy.data.meshes.new('probe');me.vertices.add(3*n);me.vertices.foreach_set('co',V.ravel());me.loops.add(3*n);me.loops.foreach_set('vertex_index',np.arange(3*n,dtype=np.int32));me.polygons.add(n);me.polygons.foreach_set('loop_start',np.arange(n,dtype=np.int32)*3);me.update(calc_edges=True)
    if tilt:
        me.shade_smooth();T_=np.stack([N*math.cos(tilt)+(u*a+v*b)*math.sin(tilt) for a,b in A],1).reshape(-1,3).astype(np.float32);me.normals_split_custom_set_from_vertices(T_)
    m=bpy.data.materials.new('probe');m.use_nodes=True;t=m.node_tree;t.nodes.clear();d=t.nodes.new('ShaderNodeBsdfDiffuse');d.inputs[0].default_value=(1,1,1,1);o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(d.outputs[0],o.inputs[0]);me.materials.append(m);ob=bpy.data.objects.new('probe',me);bpy.context.scene.collection.objects.link(ob)
    for k in('camera','diffuse','glossy','transmission','volume_scatter','shadow'):setattr(ob,'visible_'+k,False)
    return ob,u,v
TILT=math.radians(48);CHUNK=400000
def solve(spp):
    d=np.load(f'{WORK}/probes_{SH}.npz');P,N=d['P'],d['N'];n=len(P);load(f'../cache/dense_{SH}.blend');s=bpy.context.scene;settings(spp,0.);c=s.cycles;c.use_adaptive_sampling=False;c.use_denoising=False;c.max_bounces=9;c.diffuse_bounces=6;c.glossy_bounces=2;c.transmission_bounces=4;c.transparent_max_bounces=20;c.sample_clamp_indirect=6.;c.blur_glossy=1.;s.render.use_persistent_data=True;s.render.bake.margin=0
    for name,filt,su,sp,ti in(('ind',{'INDIRECT'},True,spp,None),('dir',{'DIRECT'},False,max(4,spp//2),None),('tind',{'INDIRECT'},True,max(4,spp//4),TILT),('tdir',{'DIRECT'},False,max(4,spp//4),TILT)):
        for k,a in enumerate(range(0,n,CHUNK)):
            q=f'{WORK}/gi_{SH}_{name}_{k:02d}.npy'
            if os.path.exists(q):continue
            t=time.time();c.samples=sp;bpy.data.objects['sun'].hide_render=not su;ob,_,_=probe_mesh(P[a:a+CHUNK],N[a:a+CHUNK],ti);me=ob.data
            for o in bpy.context.selected_objects:o.select_set(False)
            ob.select_set(True);bpy.context.view_layer.objects.active=ob;w=me.color_attributes.new(name='b',type='FLOAT_COLOR',domain='POINT');me.color_attributes.active_color=w;s.render.bake.target='VERTEX_COLORS';bpy.ops.object.bake(type='DIFFUSE',pass_filter=filt,target='VERTEX_COLORS',use_clear=True);x=np.empty(len(me.vertices)*4,np.float32);me.color_attributes['b'].data.foreach_get('color',x);x=x.reshape(-1,3,4)[...,:3];np.save(q,x.mean(1) if ti is None else x.mean(-1));bpy.data.objects.remove(ob);print(f'SOLVE {SH} {name} {k+1}/{-(-n//CHUNK)} {time.time()-t:.0f}s mean {x.mean():.4f}',flush=True)
def flip(names):
    """re-light single-sided objects whose faces point into the wall behind them: turn their probes round, solve only those, splice back"""
    global SH
    f=f'{WORK}/probes_{SH}.npz';d=np.load(f);P,N=d['P'],d['N'].copy();J=json.load(open(f'{WORK}/probes_{SH}.json'))['dense'];real=SH;ix=np.concatenate([np.arange(J[k][0],J[k][0]+J[k][1]) for k in names]);N[ix]*=-1
    SH=real+'_flip';np.savez(f'{WORK}/probes_{SH}.npz',P=P[ix],N=N[ix])
    import shutil;shutil.copy(f'{WORK}/dense_{real}.blend',f'{WORK}/dense_{SH}.blend');solve(48)
    for k in('ind','dir','tind','tdir'):
        x=np.load(f'{WORK}/gi_{SH}_{k}_00.npy')
        for c in np.unique(ix//CHUNK):q=f'{WORK}/gi_{real}_{k}_{c:02d}.npy';g=np.load(q);m=ix//CHUNK==c;g[ix[m]-c*CHUNK]=x[m];np.save(q,g)
        print('FLIP',k,'mean',float(x.mean()),flush=True)
    np.savez(f,P=P,N=N);os.remove(f'{WORK}/dense_{SH}.blend')
def cat(name,n):return np.concatenate([np.load(f'{WORK}/gi_{SH}_{name}_{k:02d}.npy') for k in range(-(-n//CHUNK))])
def clean(P,N,g,G,k,it=2,fill=False):
    """remove Monte-Carlo speckle using neighbours on the same surface; contact shadows and gradients survive"""
    from scipy.spatial import cKDTree
    n=len(P);k=min(k,n)
    if k<8:return g,G
    F=np.concatenate([P,N*.6],1).astype(np.float32);D,I=cKDTree(F).query(F,k=k,workers=4,distance_upper_bound=.6);bad=I>=n;I=np.where(bad,np.arange(n)[:,None],I);D=np.where(bad,0,D);lum=lambda q:q.mean(-1);g=g.copy();st=100000
    if fill:                                                     # points buried behind a skirting, slab or cabinet: borrow the visible neighbours' light
        l=lum(g);ok=l>1e-4
        with np.errstate(all='ignore'):
            import warnings;warnings.simplefilter('ignore')
            for a in range(0,n,st):i=I[a:a+st];ll=np.where(ok[i]&~bad[a:a+st],l[i],np.nan);ok[a:a+st]&=~(l[a:a+st]<.22*np.nanmedian(ll,1))
        for _ in range(8):
            q=np.where(~ok)[0]
            if not len(q):break
            for a in range(0,len(q),st):
                j=q[a:a+st];w=(ok[I[j]]&~bad[j])*np.exp(-D[j]/.08);t=w.sum(1);h=t>1e-6;g[j[h]]=((g[I[j]]*w[...,None]).sum(1)/np.maximum(t,1e-9)[:,None])[h];G[j[h]]=0;ok[j[h]]=True
    o=np.empty_like(g)
    for a in range(0,n,st):i=I[a:a+st];med=np.median(lum(g[i[:,:25]]),1);l=lum(g[a:a+st]);o[a:a+st]=g[a:a+st]*(np.minimum(l,med*1.2+1e-4)/np.maximum(l,1e-6))[:,None]
    for t in range(it):
        s=o.copy();L=lum(s);G0=G.copy()
        for a in range(0,n,st):
            i=I[a:a+st];d=D[a:a+st];s2=np.maximum(np.median(d,1,keepdims=True),.01);pre=np.median(L[i[:,:13]],1)[:,None];w0=np.exp(-.5*(d/(s2*.9))**2)*(~bad[a:a+st]);w=w0*np.exp(-.5*((L[i]-pre)/(.14*pre+1e-4))**2)+1e-12*(np.arange(k)==0);o[a:a+st]=(s[i]*w[...,None]).sum(1)/w.sum(1)[:,None];w=np.exp(-.5*(d/(s2*1.4))**2)+1e-12;G[a:a+st]=(G0[i]*w[...,None]).sum(1)/w.sum(1)[:,None]
    return o,G
def rewire():
    """each Principled/Translucent BSDF emits albedo x baked light; relief modulates it through the stored gradient"""
    for m in bpy.data.materials:
        if m.node_tree and m.users:m.cycles.emission_sampling='NONE'
        if not m.node_tree or not m.users or m.name.startswith(('glass','clear')):continue
        t=m.node_tree;L=t.links.new;plant=m.name in PLANTM;cl=m.name in CLOTH
        def new(k,**p):
            x=t.nodes.new('ShaderNode'+k)
            for a,b in p.items():setattr(x,a,b)
            return x
        def attr(n):
            if plant:q=new('ObjectInfo');return q.outputs['Color']
            q=new('Attribute',attribute_name=n);return q.outputs['Color']
        def mul(a,b):x=new('Mix',data_type='RGBA',blend_type='MULTIPLY');x.inputs[0].default_value=1;x.clamp_result=False;L(a,x.inputs[6]);L(b,x.inputs[7]);return x.outputs[2]
        def side(a,b):
            if not cl:return attr(a)
            x=new('Mix',data_type='RGBA');L(new('NewGeometry').outputs['Backfacing'],x.inputs[0]);L(attr(a),x.inputs[6]);L(attr(b),x.inputs[7]);return x.outputs[2]
        for P in [n for n in t.nodes if n.type=='BSDF_PRINCIPLED']:
            c=P.inputs['Base Color']
            if c.links:c=c.links[0].from_socket
            else:x=new('RGB');x.outputs[0].default_value=c.default_value;c=x.outputs[0]
            g=side('GI','GIb')
            if P.inputs['Normal'].links and not plant:            # 1 + gradient . (bumped normal - surface normal)
                a=new('VectorMath',operation='SUBTRACT');L(P.inputs['Normal'].links[0].from_socket,a.inputs[0]);L(new('NewGeometry').outputs['Normal'],a.inputs[1]);b=new('VectorMath',operation='DOT_PRODUCT');L(a.outputs[0],b.inputs[0]);L(new('Attribute',attribute_name='GD').outputs['Vector'],b.inputs[1]);k=new('Math',operation='ADD');L(b.outputs['Value'],k.inputs[0]);k.inputs[1].default_value=1.;k2=new('Clamp');L(k.outputs[0],k2.inputs[0]);k2.inputs[1].default_value=.25;k2.inputs[2].default_value=2.2;x=new('VectorMath',operation='SCALE');L(g,x.inputs[0]);L(k2.outputs[0],x.inputs['Scale']);g=x.outputs[0]
            L(mul(c,g),P.inputs['Emission Color']);P.inputs['Emission Strength'].default_value=1-P.inputs['Metallic'].default_value
        for T_ in [n for n in t.nodes if n.type=='BSDF_TRANSLUCENT']:
            c=T_.inputs[0]
            if c.links:c=c.links[0].from_socket
            else:x=new('RGB');x.outputs[0].default_value=c.default_value;c=x.outputs[0]
            e=new('Emission');L(mul(c,side('GIb','GI') if cl else attr('GI')),e.inputs[0]);a=new('AddShader');tg=[l.to_socket for l in T_.outputs[0].links];L(T_.outputs[0],a.inputs[0]);L(e.outputs[0],a.inputs[1])
            for q in tg:L(a.outputs[0],q)
PLANTM=set()
def apply():
    t=time.time();d=np.load(f'{WORK}/probes_{SH}.npz');P,N=d['P'],d['N'];n=len(P);J=json.load(open(f'{WORK}/probes_{SH}.json'));g=cat('ind',n)+cat('dir',n);T3=cat('tind',n)+cat('tdir',n)
    u=np.cross(N,np.where(np.abs(N[:,2:])<.9,[[0,0,1.]],[[1.,0,0]]));u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-9);v=np.cross(N,u);A=[(1,0),(-.5,.866),(-.5,-.866)];G=sum((T3[:,i:i+1])*(u*a+v*b) for i,(a,b) in enumerate(A))*(2/3/math.sin(TILT))/np.maximum(T3.mean(1,keepdims=True),1e-3);G/=np.maximum(1,np.linalg.norm(G,axis=1,keepdims=True)/1.6)
    load(f'../cache/dense_{SH}.blend')
    for o in list(bpy.data.objects):
        if o.get('unseen')==1:bpy.data.objects.remove(o)      # unseen parts that still cast sun shadows (2) stay
    for k,(a,b) in J['leafy'].items():
        o=bpy.data.objects.get(k)
        if o:
            q=np.sort(g[a:b],0)[(b-a)//24:-((b-a)//24)].mean(0);o.color=(*map(float,q),1)
            for m in o.data.materials:PLANTM.add(m.name)
    shell=('walls_','slab_FF','floor_GF','roof_slab','void_band','parquet','skirting','bulkhead')
    for k,(a,m,c) in J['dense'].items():
        o=bpy.data.objects.get(k)
        if o is None:continue
        sides=[]
        for i in range(1+c):
            q=slice(a+i*m,a+(i+1)*m);big=k.startswith(shell);x,y=clean(P[q],N[q],g[q],G[q].copy(),64 if big else 28,2,fill=big or not k.startswith('curtain'));sides.append((x,y))
        for nm,val in(('GI',sides[0][0]),('GIb',sides[-1][0])) if c else (('GI',sides[0][0]),):
            z=np.ones((m,4),np.float32);z[:,:3]=val;o.data.attributes.new(nm,'FLOAT_COLOR','POINT').data.foreach_set('color',z.ravel())
        o.data.attributes.new('GD','FLOAT_VECTOR','POINT').data.foreach_set('vector',sides[0][1].astype(np.float32).ravel())
    # shared plant/trunk materials used by both kinds would need two versions: split them
    for o in bpy.data.objects:
        if o.type=='MESH' and o.name in J['dense']:
            for i,m in enumerate(o.data.materials):
                if m and m.name in PLANTM:
                    q=bpy.data.materials.get(m.name+'_solid')
                    if q is None:q=m.copy();q.name=m.name+'_solid'
                    o.data.materials[i]=q
    rewire()
    for o in list(bpy.data.objects):
        if o.type=='LIGHT' and o.name!='sun':bpy.data.objects.remove(o)
    w=bpy.context.scene.world;w.cycles_visibility.diffuse=False;w.cycles.sampling_method='NONE';print('applied %.0fs'%(time.time()-t));save(f'lit_{SH}.blend')
if __name__=='__main__':
    dict(mesh=mesh,flip=lambda:flip(sys.argv[3:]),solve=lambda:solve(int(sys.argv[3])),apply=apply)[sys.argv[1]]()
