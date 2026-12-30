"""Materials, golden-hour light, portals, cameras and render settings.
 python lookdev.py  (WORK/villa.blend -> WORK/look.blend)"""
from common import *
import mathutils, glob, sys
TX=os.path.join(ASSETS,'textures')
SUN=dict(elev=19.,az=61.)                       # sun low over the rear-left of the garden, raking into the rear rooms
def img(p,srgb):
    n=os.path.basename(os.path.dirname(p))+'_'+os.path.basename(p);i=bpy.data.images.get(n)
    if i is None:i=bpy.data.images.load(p);i.name=n
    i.colorspace_settings.name='sRGB' if srgb else 'Non-Color';return i
def tex(s,k):
    f=glob.glob(os.path.join(TX,s,k+'.*'));return f[0] if f else None
class N:
    """tiny node-graph helper"""
    def __init__(q,name):
        q.m=mat(name);q.m.use_nodes=True;q.t=q.m.node_tree;q.t.nodes.clear();q.o=q.t.nodes.new('ShaderNodeOutputMaterial')
    def n(q,k,**p):
        x=q.t.nodes.new('ShaderNode'+k)
        for a,b in p.items():
            if a=='i':
                for u,v in b.items():
                    if hasattr(v,'links') and hasattr(v,'node'):q.t.links.new(v,x.inputs[u])
                    else:x.inputs[u].default_value=v
            else:setattr(x,a,b)
        return x
    def mix(q,a,b,f=1.,mode='MULTIPLY'):
        x=q.n('Mix',data_type='RGBA',blend_type=mode);x.inputs[0].default_value=f if not hasattr(f,'node') else 0
        if hasattr(f,'node'):q.t.links.new(f,x.inputs[0])
        for i,v in((6,a),(7,b)):
            if hasattr(v,'node'):q.t.links.new(v,x.inputs[i])
            else:x.inputs[i].default_value=(*v,1)
        return x.outputs[2]
    def math(q,op,a,b=0.,c=None):
        x=q.n('Math',operation=op)
        for i,v in enumerate((a,b,c)):
            if v is None:continue
            if hasattr(v,'node'):q.t.links.new(v,x.inputs[i])
            else:x.inputs[i].default_value=v
        return x.outputs[0]
    def vmath(q,op,a,b):
        x=q.n('VectorMath',operation=op)
        for i,v in enumerate((a,b)):
            if hasattr(v,'node'):q.t.links.new(v,x.inputs[i])
            else:x.inputs[i].default_value=v
        return x.outputs[0]
    def rng(q,v,a,b,c,d,smooth=False):return q.n('MapRange',interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR',i={0:v,1:a,2:b,3:c,4:d}).outputs[0]
    def noise(q,vec,sc,det=4,ro=.55):return q.n('TexNoise',i={'Vector':vec,'Scale':sc,'Detail':det,'Roughness':ro}).outputs['Fac']
    def end(q,s):q.t.links.new(s,q.o.inputs[0]);return q
def pbr(name,s=None,size=1.,tint=(1,1,1),sat=1.,val=1.,rough=(.4,.6),nrm=.6,ao=.7,metal=0.,sheen=0.,coat=0.,rot=0.,tile=None,island=0.,cloud=None,flat=0.,trans=None,bump=None,crease=None,spec=.5,rset=None,post=None,aniso=0,wave=None):
    """Color(sRGB) x AO x tint, Roughness(Non-Color)->Map Range, NormalGL(Non-Color)->Normal Map; metric UVs"""
    q=N(name);uv=q.n('UVMap',uv_map='UVMap').outputs[0];base=uv
    if island:
        r=q.n('NewGeometry').outputs['Random Per Island'];w=q.n('TexWhiteNoise',noise_dimensions='1D',i={'W':r}).outputs['Color'];uv=q.vmath('ADD',uv,q.vmath('SCALE',w,(0,0,0)));uv.node.inputs[1].links[0].from_node.inputs['Scale'].default_value=9.
    if tile:
        c=q.vmath('DIVIDE',base,(tile,tile,1));fl=q.vmath('FLOOR',c,(0,0,0));w=q.n('TexWhiteNoise',noise_dimensions='3D',i={'Vector':fl});sc=q.vmath('SCALE',w.outputs['Color'],(0,0,0));sc.node.inputs['Scale'].default_value=11.;uv=q.vmath('ADD',base,sc);tr=w.outputs['Value']
        fr=q.vmath('FRACTION',c,(0,0,0));sx=q.n('SeparateXYZ',i={0:fr});e=[q.math('MINIMUM',sx.outputs[i],q.math('SUBTRACT',1.,sx.outputs[i])) for i in(0,1)];edge=q.math('MINIMUM',*e);g=q.math('LESS_THAN',edge,.0011/tile)
    v=q.n('Mapping',i={0:uv,'Scale':(1/size,1/size,1/size),'Rotation':(0,0,math.radians(rot))}).outputs[0];P=q.n('BsdfPrincipled');L=q.t.links.new
    if s:
        c=q.n('TexImage',image=img(tex(s,'color'),True),i={0:v}).outputs[0]
        if sat!=1 or val!=1:c=q.n('HueSaturation',i={'Saturation':sat,'Value':val,'Color':c}).outputs[0]
        if flat:
            bw=q.n('RGBToBW',i={0:c}).outputs[0];c=q.mix(c,(1,1,1),flat,'MIX')
        c=q.mix(c,tint)
        if tex(s,'ao') and ao:c=q.mix(c,q.n('TexImage',image=img(tex(s,'ao'),False),i={0:v}).outputs[0],ao)
    else:c=q.mix(tint,(1,1,1))
    if cloud:                                       # low-frequency tonal movement so large surfaces never read flat
        f=q.noise(base if not tile else uv,cloud[0],5,.6);c=q.mix(c,cloud[1],q.rng(f,.42,.72,0,cloud[2],True))
    if wave:c=wave(q,base,c)
    if island:c=q.mix(c,(1-island,)*3,q.math('POWER',r,1.),'MULTIPLY')
    if tile:c=q.mix(c,(.93,.92,.90),tr);c=q.mix(c,(.60,.55,.49),g)
    if post:c=post(q,c,base,v)
    L(c,P.inputs['Base Color']);rs=rset or s
    if rs and tex(rs,'rough'):
        r_=q.n('TexImage',image=img(tex(rs,'rough'),False),i={0:v}).outputs[0];R=q.rng(r_,.15,.85,*rough)
    else:R=q.rng(q.noise(base,6.,5),.3,.7,*rough)
    if tile:R=q.math('ADD',R,q.math('MULTIPLY',g,.4))
    L(R,P.inputs['Roughness']);n=None
    if s and tex(s,'normal') and nrm:
        nm=q.n('NormalMap',uv_map='UVMap',i={'Strength':nrm,'Color':q.n('TexImage',image=img(tex(s,'normal'),False),i={0:v}).outputs[0]});n=nm.outputs[0]
    if bump:                                        # (scale, height m) fine relief on top of the scan
        b=q.n('Bump',i={'Strength':1.,'Distance':bump[1],'Height':q.noise(base,bump[0],6,.6)});n and L(n,b.inputs['Normal']);n=b.outputs[0]
    if crease:                                      # (scale, height m) stretched, folded wrinkles of washed linen
        w=q.vmath('MULTIPLY',base,(1.,.38,1));w=q.vmath('ADD',w,q.vmath('SCALE',q.n('TexNoise',i={'Vector':base,'Scale':1.7,'Detail':2.}).outputs['Color'],(0,0,0)));w.node.inputs[1].links[0].from_node.inputs['Scale'].default_value=.45
        r1=q.math('POWER',q.math('MAXIMUM',0.,q.math('SUBTRACT',1.,q.math('MULTIPLY',q.math('ABSOLUTE',q.math('SUBTRACT',q.noise(w,crease[0],2,.5),.5)),5.))),2.);b=q.n('Bump',i={'Strength':1.,'Distance':crease[1],'Height':q.n('Clamp',i={0:r1}).outputs[0]});n and L(n,b.inputs['Normal']);n=b.outputs[0]
    if tile:
        b=q.n('Bump',invert=True,i={'Strength':.6,'Distance':.0012,'Height':g});n and L(n,b.inputs['Normal']);n=b.outputs[0]
    if n:L(n,P.inputs['Normal'])
    P.inputs['Metallic'].default_value=metal;P.inputs['Specular IOR Level'].default_value=spec;P.inputs['Sheen Weight'].default_value=sheen;P.inputs['Sheen Roughness'].default_value=.45;P.inputs['Coat Weight'].default_value=coat;P.inputs['Coat Roughness'].default_value=.12
    out=P.outputs[0]
    if trans:                                       # thin cloth: (translucent share, open-weave share)
        t=q.n('BsdfTranslucent',i={0:c});out=q.n('MixShader',i={0:trans[0],1:out,2:t.outputs[0]}).outputs[0]
        if trans[1]:out=q.n('MixShader',i={0:trans[1],1:out,2:q.n('BsdfTransparent',i={0:(1,.985,.96,1)}).outputs[0]}).outputs[0]
    q.end(out);return q
def glass(name,tint=(.97,.985,.98),rough=0.,ior=1.45,clear=None):
    q=N(name);G=q.n('BsdfGlass',i={'Color':(*tint,1),'Roughness':rough,'IOR':ior});T=q.n('BsdfTransparent',i={0:(*(clear or tint),1)});lp=q.n('LightPath');f=q.math('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']);q.end(q.n('MixShader',i={0:f,1:G.outputs[0],2:T.outputs[0]}).outputs[0])
def pane(name,tint,refl=1.):
    """architectural glazing: Fresnel reflection over a straight-through tint; shadow + diffuse rays pass freely (no caustics)"""
    q=N(name);G=q.n('BsdfGlossy' if 'BsdfGlossy' in dir(bpy.types) else 'BsdfAnisotropic',i={0:(1,1,1,1),'Roughness':0.});T=q.n('BsdfTransparent',i={0:(*tint,1)});F=q.math('MULTIPLY',q.n('Fresnel',i={0:1.5}).outputs[0],q.math('SUBTRACT',1.,q.n('NewGeometry').outputs['Backfacing']));lp=q.n('LightPath');cam=q.math('SUBTRACT',1.,q.math('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']));q.end(q.n('MixShader',i={0:q.math('MULTIPLY',q.math('MULTIPLY',F,refl),cam),1:T.outputs[0],2:G.outputs[0]}).outputs[0])
def glow(name,col,cam,light=None):
    """visible luminaire: camera sees `cam` strength, scene is lit by the paired lamp objects"""
    q=N(name);E=q.n('Emission',i={0:(*col,1),1:cam});q.end(E.outputs[0]);q.m.cycles.emission_sampling='NONE'
def materials():
    iv=(.86,.795,.70)
    pbr('marble_floor','Marble021',2.4,iv,rough=(.13,.36),nrm=.25,tile=1.2,cloud=(1.1,(.80,.73,.64),.75),spec=.5,wave=vein)
    pbr('marble_slab','Marble021',2.4,iv,rough=(.18,.38),nrm=.25,island=.05,cloud=(1.1,(.84,.78,.70),.6))
    for n,t,k in(('calacatta',(.90,.89,.87),1),('grey_marble',(.40,.375,.35),0)):stone(n,t,k)
    pbr('travertine','Travertine009',1.15,(.80,.76,.71),.62,1.05,(.32,.62),.8,cloud=(2.,(.88,.84,.79),.5))
    pbr('oak','oak_veneer_01',1.25,(1.,.965,.91),.60,1.62,(.36,.56),.5,island=.10,cloud=(.8,(.90,.86,.80),.6));pbr('oak_dark','oak_veneer_01',1.25,(.25,.23,.21),.7,1.,(.5,.7),.4)
    pbr('teak','oak_veneer_01',1.0,(1.,.80,.60),.75,1.25,(.45,.68),.6,island=.14);pbr('smoked_oak','Wood051',1.1,(1.25,1.02,.86),1.,1.35,(.34,.58),.6,island=.12);pbr('parquet','laminate_floor_02',2.3,(1.,.93,.83),.82,1.65,(.26,.50),.55,cloud=(.9,(.88,.84,.78),.6));pbr('wood_bowl','oak_veneer_05',.8,(.8,.62,.46),1.,1.,(.4,.6),.5)
    pbr('plaster','painted_plaster_wall',2.6,(.93,.875,.785),.15,1.45,(.62,.92),.30,ao=.4,flat=.45,cloud=(.55,(.93,.905,.87),.8),bump=(38,.0006),spec=.3);pbr('plaster_art','Plaster001',1.,(.88,.83,.75),.3,1.05,(.7,.95),.6,bump=(90,.0009),spec=.2)
    pbr('ceiling',None,tint=(.86,.845,.81),rough=(.8,.95),bump=(60,.0003),spec=.2);pbr('skirting',None,tint=(.82,.785,.72),rough=(.35,.5),spec=.4);pbr('gap',None,tint=(.02,.018,.016),rough=(.9,1.),spec=0)
    pbr('render_white','Plaster003',2.2,(.90,.855,.78),.3,1.12,(.75,.95),.55,cloud=(.5,(.93,.91,.88),.8),spec=.2);pbr('pod_stone','Plaster003',.9,(.90,.86,.79),.3,1.08,(.75,.95),.9,island=.09,spec=.2)
    pbr('terracotta','clay_plaster',1.4,(1.22,.66,.40),.55,1.10,(.45,.72),.5,island=.08,cloud=(3.2,(.72,.62,.55),.8),post=speckle);pbr('concrete','brushed_concrete',1.8,(1.,.97,.92),.6,2.1,(.55,.8),.6)
    for n,c,m,r in(('alu_dark',(.028,.031,.036),.55,(.30,.46)),('slat',(.042,.044,.048),.5,(.36,.52)),('panel_grey',(.105,.113,.124),.4,(.36,.5)),('bronze',(.14,.095,.06),.85,(.28,.42)),('window_dark',(.03,.04,.05),.3,(.04,.08))):pbr(n,None,tint=c,rough=r,metal=m,cloud=(2.,(.82,.82,.82),.6))
    pbr('brass','Metal009',.4,(1.28,.86,.42),0,1.6,(.20,.38),.25,metal=1.);pbr('brass_dark','Metal009',.4,(.42,.28,.16),0,1.6,(.25,.42),.25,metal=1.);pbr('brushed','Metal009',.5,(1.1,1.08,1.04),0,1.7,(.22,.36),.3,metal=1.);pbr('corten','clay_plaster',.8,(.8,.36,.2),.8,.8,(.7,.9))
    pbr('paving','Travertine009',1.6,(.66,.605,.54),.45,.92,(.48,.78),.9,island=.12,cloud=(.7,(.90,.88,.85),.7));pbr('paver_warm','brushed_concrete',1.2,(1.25,.98,.72),.5,2.2,(.65,.9),.8,island=.28);pbr('raw_stone','brushed_concrete',.8,(1.15,1.06,.94),.35,2.6,(.65,.92),1.,cloud=(6.,(.75,.72,.68),.9),bump=(70,.003))
    pbr('asphalt','Gravel022',1.2,(.35,.35,.36),.3,.7,(.7,.95));pbr('roof_gravel','Gravel022',1.2,(.95,.90,.82),.4,1.6,(.7,.95),1.);pbr('soil','gravelly_sand',1.6,(1.1,1.02,.90),.55,1.5,(.8,.98),1.);pbr('backdrop',None,tint=(.62,.555,.47),rough=(.85,.95),bump=(7,.002),spec=.1);pbr('sand','Ground054',3.,(1.,.94,.84),.7,1.25,(.8,.98),1.);pbr('lawn','Grass004',1.6,(.60,.72,.42),.85,.74,(.8,.98),.5,wave=mottle)
    bs=dict(sheen=.25,spec=.2)
    pbr('boucle','curly_teddy_natural',.20,(.90,.875,.84),.55,1.02,(.8,1.),.9,ao=1.,bump=(260,.0022),**bs);pbr('boucle_dark','curly_teddy_natural',.42,(.20,.165,.135),.6,1.,(.8,1.),1.3,ao=1.,**bs);pbr('wool_throw','poly_wool_herringbone',.35,(2.5,2.08,1.62),0,1.,(.85,1.),1.2,bump=(300,.0015),**bs)
    for n,c,v in(('linen_oat',(.80,.71,.59),1.),('linen_sand',(.66,.54,.41),1.),('linen_cream',(.90,.84,.75),1.),('rust_linen',(.40,.155,.07),1.),('duvet_linen',(.93,.90,.85),1.),('cotton_white',(.95,.93,.90),1.),('outdoor_linen',(.84,.78,.69),1.),('cloth_ivory',(.85,.79,.69),1.),('cloth_sand',(.56,.45,.33),1.),('cloth_rust',(.36,.15,.08),1.)):
        pbr(n,'rough_linen',.38,c,0.,1.42,(.78,.98),1.1,ao=.9,cloud=(5.,(.90,.89,.87),.7),bump=(420,.0006),crease={'duvet_linen':(5.,.011),'cotton_white':(6.,.006),'outdoor_linen':(5.,.004)}.get(n),**bs)
    pbr('rug_wool','Carpet014',.30,(.92,.87,.79),.4,1.2,(.88,1.),1.6,ao=1.,bump=(170,.004),sheen=.2,spec=.1,wave=weave);pbr('rug_flat','Carpet014',.28,(.66,.57,.46),.4,1.1,(.88,1.),1.6,ao=1.,bump=(170,.003),sheen=.2,spec=.1,wave=weave)
    pbr('drape','rough_linen',.38,(.86,.79,.69),0.,1.42,(.85,1.),.9,spec=.1,trans=(.35,0.));pbr('sheer','rough_linen',.38,(.97,.95,.92),0.,1.42,(.9,1.),.5,ao=0,spec=.05,trans=(.55,.42))
    pbr('cognac','brown_leather',.75,(1.10,.74,.52),.92,1.75,(.30,.52),.9,cloud=(7.,(.72,.66,.60),.8),coat=.06)
    pbr('stoneware',None,tint=(.66,.585,.49),rough=(.42,.78),cloud=(9.,(.80,.74,.66),.9),bump=(45,.0016),post=speckle);pbr('stoneware_dark',None,tint=(.075,.062,.052),rough=(.42,.75),cloud=(9.,(1.8,1.6,1.4),.7),bump=(45,.0016),post=speckle);pbr('ceramic_white',None,tint=(.84,.82,.78),rough=(.16,.34),bump=(30,.0006))
    pbr('paper',None,tint=(.82,.77,.68),rough=(.9,1.),bump=(900,.0006));pbr('candle',None,tint=(.90,.84,.72),rough=(.4,.5));pbr('black_glass',None,tint=(.01,.01,.011),rough=(.05,.09),spec=.6)
    pane('glass',(.955,.97,.965));pane('glass_guard',(.90,.95,.935));pane('glass_shelf',(.85,.93,.91));pane('glass_bronze',(.56,.43,.31),1.3);glass('clear_glass')
    glow('led',(1.,.72,.42),14.);glow('halo_glow',(1.,.80,.56),4.5);glow('opal_glow',(1.,.76,.50),2.6);glow('spot_glow',(1.,.78,.54),12.)
    for n,k in(('shade_glow',.9),('paper_glow',.75)):
        q=pbr(n,'rough_linen',.38,(.93,.85,.72),0.,1.42,(.9,1.),.6,trans=(.5,0.));o=q.o.inputs[0].links[0].from_socket;tc=q.n('TexCoord').outputs['Generated'];z=q.n('SeparateXYZ',i={0:tc}).outputs[2];e=q.n('Emission',i={0:(1.,.70,.42,1),1:q.math('MULTIPLY',q.rng(z,0,1.,1.35,.55,True),k)});q.end(q.n('AddShader',i={0:o,1:e.outputs[0]}).outputs[0]);q.m.cycles.emission_sampling='NONE'
    leaf('turf',(.120,.188,.050),(.250,.325,.112));pbr('mulch','Ground054',.9,(.30,.22,.16),.8,.62,(.85,1.),1.,cloud=(3.,(.6,.6,.6),.8));leaf('palm_leaf',(.050,.085,.022),(.15,.185,.065));pbr('palm_bark','palm_bark',.9,(1.55,1.3,1.05),.7,2.2,(.8,1.),1.3)
    bpy.data.materials['backdrop'].use_fake_user=True
    q=N('plan');u=q.n('UVMap').outputs[0];i=q.n('TexImage',image=img(os.path.join(WORK,'plan.png'),False),i={0:u});a=q.rng(i.outputs[0],.03,.97,1.,0.);x=q.n('Math',operation='MULTIPLY',i={0:a,1:1.});x.name='fade';q.end(q.n('MixShader',i={0:x.outputs[0],1:q.n('BsdfTransparent').outputs[0],2:q.n('BsdfDiffuse',i={0:(.022,.024,.030,1)}).outputs[0]}).outputs[0])
    q=N('plot_line');x=q.n('Math',operation='MULTIPLY',i={0:.40,1:1.});x.name='fade';q.end(q.n('MixShader',i={0:x.outputs[0],1:q.n('BsdfTransparent').outputs[0],2:q.n('BsdfDiffuse',i={0:(.88,.87,.84,1)}).outputs[0]}).outputs[0])
def haze():
    """distance haze on the far lawn, so the ground dissolves into the horizon instead of ending in a line"""
    m=bpy.data.materials['lawn'];t=m.node_tree;o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');s=o.inputs[0].links[0].from_socket;d=t.nodes.new('ShaderNodeCameraData');k=t.nodes.new('ShaderNodeMapRange');k.interpolation_type='SMOOTHSTEP';t.links.new(d.outputs['View Distance'],k.inputs[0])
    for i,v in((1,120.),(2,520.),(3,0.),(4,.97)):k.inputs[i].default_value=v
    e=t.nodes.new('ShaderNodeEmission');e.name='haze';e.inputs[0].default_value=(.80,.70,.60,1);e.inputs[1].default_value=1.;x=t.nodes.new('ShaderNodeMixShader');t.links.new(k.outputs[0],x.inputs[0]);t.links.new(s,x.inputs[1]);t.links.new(e.outputs[0],x.inputs[2]);t.links.new(x.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE'
def vein(q,uv,c):
    """soft warm veining of the brochure's ivory marble, broken per tile"""
    u=c.node;return c
def mottle(q,uv,c):
    """slow tonal drift in world space, shared by blades and ground so the lawn reads as one surface"""
    c=q.mix(c,(.80,.86,.66),q.rng(q.noise(uv,.16,4,.6),.40,.66,0,.85,True));return q.mix(c,(1.16,1.10,.92),q.rng(q.noise(uv,.9,4,.6),.46,.70,0,.55,True))
def weave(q,uv,c):
    """hand-loomed bands: irregular tonal stripes plus ribs"""
    s=q.n('SeparateXYZ',i={0:uv});y=q.math('ADD',s.outputs[1],q.math('MULTIPLY',q.noise(uv,2.2,3),.05));a=q.n('TexNoise',noise_dimensions='1D',i={'W':q.math('MULTIPLY',y,1.),'Scale':7.,'Detail':3.}).outputs['Fac'];c=q.mix(c,(.70,.62,.52),q.rng(a,.50,.62,0,.75,True));b=q.math('SINE',q.math('MULTIPLY',y,420.));return q.mix(c,(.72,.70,.67),q.rng(b,-1,1,0,.55))
def speckle(q,c,uv,v):
    f=q.noise(uv,260.,2,.6);return q.mix(c,(.42,.36,.30),q.rng(f,.62,.72,0,.75))
def stone(name,tint,light):
    """Calacatta / honed grey: scanned marble movement + long drawn veins"""
    q=N(name);uv=q.n('UVMap',uv_map='UVMap').outputs[0];w=q.n('TexNoise',i={'Vector':uv,'Scale':.9,'Detail':4}).outputs['Color'];uv2=q.vmath('ADD',uv,q.vmath('MULTIPLY',w,(.18,.18,0)))
    a=q.n('TexImage',image=img(tex('Marble012','color'),True),i={0:q.n('Mapping',i={0:uv2,'Scale':(.55,.55,1),'Rotation':(0,0,.6)}).outputs[0]}).outputs[0];g=q.n('RGBToBW',i={0:a}).outputs[0]
    b=q.n('TexImage',image=bpy.data.images.load(os.path.join(HERE,'calacatta_veins.jpg'),check_existing=True),i={0:q.n('Mapping',i={0:uv2,'Scale':(.40,.40,1),'Rotation':(0,0,.35)}).outputs[0]}).outputs[0];h=q.n('RGBToBW',i={0:b}).outputs[0]
    P=q.n('BsdfPrincipled')
    if light:c=q.mix((.60,.575,.54),tint,q.rng(g,.16,.46,.45,1.,True),'MIX');c=q.mix((.23,.215,.20),c,q.rng(h,.22,.74,0,1.,True),'MIX')
    else:c=q.mix((.13,.12,.11),tint,q.rng(g,.10,.50,.15,1.,True),'MIX');c=q.mix((.80,.76,.70),c,q.rng(h,.15,.60,0.15,1.,True),'MIX')
    q.t.links.new(c,P.inputs['Base Color']);q.t.links.new(q.rng(q.noise(uv,5.,5),.3,.7,.12 if light else .20,.30 if light else .40),P.inputs['Roughness']);q.end(P.outputs[0])
def leaf(name,a,b):
    q=N(name);u=q.n('SeparateXYZ',i={0:q.n('UVMap').outputs[0]});c=q.mix(a,b,u.outputs[0],'MIX');oi=q.n('ObjectInfo').outputs['Random'];c=q.mix(c,(.86,.92,.74),oi) if name!='turf' else mottle(q,q.n('NewGeometry').outputs['Position'],c);k=q.mix((.45,.45,.4),(1,1,1),q.rng(u.outputs[1],0,.8,0,1),'MIX');c=q.mix(c,k) if name=='turf' else c;P=q.n('BsdfPrincipled',i={'Base Color':c,'Roughness':.48,'Specular IOR Level':.35});T=q.n('BsdfTranslucent',i={0:q.mix(c,(1.5,1.6,.8))});q.end(q.n('MixShader',i={0:.38,1:P.outputs[0],2:T.outputs[0]}).outputs[0])
def grade():
    """pull the scanned plants toward a silvery coastal palette, relight upholstery scans"""
    G={'didelta_spinosa':(.5,.42,.50,(.84,.96,.86)),'tree_small_02_leaves':(.50,.55,1.25,(.90,.96,.80)),'island_tree_02_leaves':(.5,.62,1.2,(.92,.97,.80)),'searsia_lucida_leaves':(.5,.75,1.15,(.93,.98,.82)),'searsia_burchellii_leaves':(.53,.75,1.0,(.80,.96,.78)),'namaqualand_boulder_02':(.5,.45,1.5,(1,.97,.9)),'modern_arm_chair_01_legs':(.5,.85,1.25,(1,.96,.9))}
    for m in bpy.data.materials:
        k=m.name.split('.00')[0]
        if k in G and m.node_tree:
            t=m.node_tree;P=next((x for x in t.nodes if x.type=='BSDF_PRINCIPLED'),None)
            if not P or not P.inputs['Base Color'].links:continue
            l=P.inputs['Base Color'].links[0];src=l.from_socket;h=t.nodes.new('ShaderNodeHueSaturation');H,S,V,T_=G[k];h.inputs['Hue'].default_value=H;h.inputs['Saturation'].default_value=S;h.inputs['Value'].default_value=V;t.links.new(src,h.inputs['Color']);x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(*T_,1);t.links.new(h.outputs[0],x.inputs[6]);t.links.new(x.outputs[2],P.inputs['Base Color'])
def sky():
    """Poly Haven HDRI with its sun disk clipped (the SUN lamp carries it, so shadows are crisp and noise-free), rotated to match"""
    src=os.path.join(ASSETS,'hdris','qwantani_late_afternoon_puresky.hdr');im=bpy.data.images.load(src);w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(h,w,4);L=a[...,:3].mean(-1)
    j,i=np.unravel_index(L.argmax(),L.shape);el=(j+.5)/h*180-90;u=(i+.5)/w;print('HDRI sun elevation %.1f u %.3f peak %.0f median sky %.3f'%(el,u,L.max(),np.median(L[h//2:])))
    cap=np.percentile(L[h//2:],99.2);k=np.minimum(1,cap/np.maximum(L,1e-6));a[...,:3]*=k[...,None];o=bpy.data.images.new('sky_clipped',w,h,float_buffer=True);o.colorspace_settings.name=im.colorspace_settings.name;o.pixels.foreach_set(a.ravel());p=os.path.join(WORK,'sky_clipped.hdr');o.filepath_raw=p;o.file_format='HDR';o.save();o=bpy.data.images.load(p)
    # Blender equirect: u=0.5 looks along -Y..; direction = (sin(2pi(u-.5))*-1 ...) solved numerically below
    ang=2*math.pi*(u-.5);hd=mathutils.Vector((-math.cos(ang),math.sin(ang)*1.,0)) ;hd=mathutils.Vector((math.cos(math.pi*(1-2*u)),math.sin(math.pi*(1-2*u)),0));want=math.radians(180-SUN['az']);have=math.atan2(hd.y,hd.x)
    sc=bpy.context.scene;W_=bpy.data.worlds.new('golden');sc.world=W_;W_.use_nodes=True;t=W_.node_tree;t.nodes.clear();E=t.nodes.new('ShaderNodeTexEnvironment');E.image=o;M=t.nodes.new('ShaderNodeMapping');M.inputs['Rotation'].default_value=(0,0,have-want);C_=t.nodes.new('ShaderNodeTexCoord');t.links.new(C_.outputs['Generated'],M.inputs[0]);t.links.new(M.outputs[0],E.inputs[0]);B=t.nodes.new('ShaderNodeBackground');B.inputs[1].default_value=.75
    z=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(C_.outputs['Generated'],z.inputs[0]);k=t.nodes.new('ShaderNodeMapRange');k.interpolation_type='SMOOTHSTEP';t.links.new(z.outputs[2],k.inputs[0]);k.inputs[1].default_value=-.02;k.inputs[2].default_value=.42
    c=t.nodes.new('ShaderNodeMix');c.data_type='RGBA';c.inputs[6].default_value=(1.22,.98,.76,1);c.inputs[7].default_value=(.70,.90,1.16,1);t.links.new(k.outputs[0],c.inputs[0]);x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[7].default_value=(1,1,1,1);t.links.new(E.outputs[0],x.inputs[6]);t.links.new(c.outputs[2],x.inputs[7]);lp=t.nodes.new('ShaderNodeLightPath');t.links.new(lp.outputs['Is Camera Ray'],x.inputs[0]);t.links.new(x.outputs[2],B.inputs[0]);M.name='sky_rot';M['have']=have;O=t.nodes.new('ShaderNodeOutputWorld');t.links.new(B.outputs[0],O.inputs[0]);W_.cycles.sampling_method='MANUAL';W_.cycles.sample_map_resolution=1024
    l=bpy.data.lights.new('sun','SUN');l.energy=6.2;l.angle=math.radians(.7);l.use_temperature=True;l.temperature=4300;q=bpy.data.objects.new('sun',l);e,z=math.radians(SUN['elev']),math.radians(SUN['az']);d=mathutils.Vector((math.cos(z)*math.cos(e),-math.sin(z)*math.cos(e),-math.sin(e)));q.rotation_euler=d.to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(q)
def portals():
    n=0
    for lst in(PARTS['gf_openings'],PARTS['ff_openings']):
        for ax,a,b,c0,c1,s,h,k in lst:
            if k in('door','opening','lift','extdoor'):continue
            x,y=((a+b)/2,(c0+c1)/2) if ax=='x' else ((c0+c1)/2,(a+b)/2);l=bpy.data.lights.new('portal','AREA');l.shape='RECTANGLE';l.size=b-a;l.size_y=h-s;l.cycles.is_portal=True;o=bpy.data.objects.new('portal_%02d'%n,l);n+=1
            outer=1 if (ax=='x' and y>13 or ax=='y' and x>13) else -1
            if ax=='x' and abs(y-25.05)<.3:outer=-1
            if ax=='x' and abs(y-17.1)<.3:outer=1
            if ax=='y' and abs(x-9.27)<.3:outer=1
            inward=mathutils.Vector((0,-outer,0) if ax=='x' else (-outer,0,0));o.location=(x,y,(s+h)/2);o.rotation_euler=inward.to_track_quat('-Z','Z' if 0 else 'Y').to_euler()
            R=inward.to_track_quat('-Z','Y').to_matrix();ux=R.col[0]
            if abs(ux.z)>.5:l.size,l.size_y=l.size_y,l.size
            bpy.data.collections['COL_FURNITURE'].objects.link(o)
    print('portals',n)
CAMS={'qa_01_dollhouse':((24.5,62.,52.),(10.05,17.5,.0),48,0,60),'qa_02_exterior_hero':((-1.1,41.2,8.5),(8.75,31.,2.8),24,0,15),
 'qa_03_family_living':((7.95,25.50,1.5),(12.05,28.75,1.55),24,0,4.8),'qa_04_kitchen_dining':((9.32,29.80,1.58),(3.9,26.95,1.12),24,0,4.8),'qa_05_master_suite':((2.40,26.95,FF+1.80),(6.7,28.12,FF+.82),24,0,3.6)}
EXPO={'qa_01_dollhouse':-.1,'qa_02_exterior_hero':.55,'qa_03_family_living':.75,'qa_04_kitchen_dining':1.05,'qa_05_master_suite':1.15}
WB={'qa_01_dollhouse':5700,'qa_02_exterior_hero':5900,'qa_03_family_living':4000,'qa_04_kitchen_dining':3650,'qa_05_master_suite':4450}
TINT={'qa_03_family_living':-4,'qa_04_kitchen_dining':-1,'qa_05_master_suite':4}      # neutralises the peach cast of the 2700 K lamps
def cameras():
    for n,(p,t,f,r,fd) in CAMS.items():
        c=bpy.data.cameras.new(n);c.sensor_fit='VERTICAL';c.sensor_height=36;c.sensor_width=20.25;c.lens=f;c.clip_start=.05;c.clip_end=900;c.dof.use_dof=True;c.dof.aperture_fstop=4.5;c.dof.focus_distance=fd if 'doll' not in n else 45
        o=bpy.data.objects.new(n,c);o.location=p;o.rotation_euler=(mathutils.Vector(t)-mathutils.Vector(p)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.collection.objects.link(o)
def gpu():
    """Mac: Metal. Otherwise best available, falling back to CPU."""
    s=bpy.context.scene;p=bpy.context.preferences.addons.get('cycles')
    if p:
        for k in('METAL','OPTIX','CUDA','HIP'):
            try:p.preferences.compute_device_type=k
            except TypeError:continue
            p.preferences.get_devices();d=[x for x in p.preferences.devices if x.type==k]
            if d:
                for x in p.preferences.devices:x.use=x.type==k
                s.cycles.device='GPU';return k
    s.cycles.device='CPU';return 'CPU'
def settings(spp=128,thr=.02):
    s=bpy.context.scene;r=s.render;c=s.cycles;r.engine='CYCLES';print('device',gpu());r.resolution_x,r.resolution_y=1080,1920;r.fps=30;c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=thr;c.adaptive_min_samples=24
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='ACCURATE';c.max_bounces=9;c.diffuse_bounces=5;c.glossy_bounces=4;c.transmission_bounces=6;c.transparent_max_bounces=20;c.sample_clamp_indirect=5.;c.sample_clamp_direct=0;c.caustics_reflective=False;c.caustics_refractive=False;c.blur_glossy=.6;c.use_light_tree=True
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.use_white_balance=True;r.image_settings.file_format='PNG';r.image_settings.compression=30;r.use_persistent_data=True;r.compositor_device='GPU' if c.device=='GPU' else 'CPU';c.denoising_use_gpu=c.device=='GPU'
AZ={'qa_01_dollhouse':40,'qa_02_exterior_hero':30,'qa_05_master_suite':74}          # afternoon sun direction per shot (elevation stays 19 deg)
def sun(az):
    e,z=math.radians(SUN['elev']),math.radians(az);bpy.data.objects['sun'].rotation_euler=mathutils.Vector((math.cos(z)*math.cos(e),-math.sin(z)*math.cos(e),-math.sin(e))).to_track_quat('-Z','Y').to_euler();M=bpy.context.scene.world.node_tree.nodes['sky_rot'];M.inputs['Rotation'].default_value[2]=M['have']-math.radians(180-az)
VERGE=((3.7,37.9),(8.6,37.9),(7.0,40.2),(13.9,37.7),(13.6,41.5))      # street-side palms standing between the exterior camera and the villa
def bounce():
    """photographer's reflector: large soft source just inside the balcony, invisible to camera and reflections"""
    l=bpy.data.lights.new('bounce_master','AREA');l.shape='RECTANGLE';l.size=3.2;l.size_y=1.6;l.energy=28;l.use_temperature=True;l.temperature=4700;o=bpy.data.objects.new('bounce_master',l);p=mathutils.Vector((4.2,29.6,FF+2.75));o.location=p;o.rotation_euler=(mathutils.Vector((4.7,27.0,FF+.6))-p).to_track_quat('-Z','Y').to_euler();o.visible_camera=o.visible_glossy=o.visible_transmission=False;bpy.context.scene.collection.objects.link(o)
def clip_plants(x0=.02,x1=21.98,y0=.02,y1=35.98,inside=False):
    """dollhouse only: planting is trimmed at the boundary wall so nothing floats outside the plot"""
    c=0
    for o in list(bpy.data.collections['COL_EXTERIOR_POD'].objects):
        if o.type!='MESH' or o.hide_render or not o.name.startswith(('searsia','didelta','wild','grass','shrub','island')):continue
        if inside and not(x0<o.matrix_basis.translation.x<x1 and y0<o.matrix_basis.translation.y<y1):continue
        M=np.array(o.matrix_basis);me=o.data;v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];b=(v[:,0]<x0)|(v[:,0]>x1)|(v[:,1]<y0)|(v[:,1]>y1)
        if not b.any():continue
        import bmesh as B;o.data=me.copy();q=B.new();q.from_mesh(o.data);q.verts.ensure_lookup_table();B.ops.delete(q,geom=[q.verts[i] for i in np.nonzero(b)[0]],context='VERTS');q.to_mesh(o.data);q.free();c+=1
    print('plants trimmed at the wall',c)
def dress(n,k=.55):
    """per-shot visibility + white balance; dollhouse = cutaway with the first-floor walls mid-rise"""
    s=bpy.context.scene;s.camera=bpy.data.objects[n];s.view_settings.exposure=EXPO[n];s.view_settings.white_balance_temperature=WB[n];s.view_settings.white_balance_tint=TINT.get(n,10);sun(AZ.get(n,SUN['az']));doll=n=='qa_01_dollhouse';bpy.data.collections['COL_PLAN_2D'].hide_render=True;bpy.data.collections['COL_ROOF_CEILINGS'].hide_render=doll
    for o in bpy.data.objects:
        if o.name.startswith('palm'):o.hide_render=n=='qa_02_exterior_hero' and any(math.hypot(o.matrix_basis.translation.x-x,o.matrix_basis.translation.y-y)<.6 for x,y in VERGE)
    bpy.data.objects['bounce_master'].hide_render=n!='qa_05_master_suite'
    if not doll:return
    bpy.data.objects['ground_far'].material_slots[0].material=bpy.data.materials['backdrop']
    for o in bpy.data.objects:
        if len(o.users_collection) and o.users_collection[0].name=='COL_EXTERIOR_POD' and not(-.3<o.matrix_basis.translation.x<22.3 and -.3<o.matrix_basis.translation.y<36.3):o.hide_render=True
        if o.name.split('.')[0] in('nb','nb2','nbw','nbf','road') or o.name.startswith('searsia_burchellii'):o.hide_render=True
        if o.name.startswith('palm') and not(0<o.location.x<22 and 0<o.location.y<36):o.hide_render=True
    clip_plants();F=[o for o in bpy.data.collections['COL_SHELL_FF'].objects if o.type=='MESH'];Z=3.6
    for o in F:
        z=[(o.matrix_basis@mathutils.Vector(c)).z for c in o.bound_box]
        if max(z)>Z+.3:o.matrix_basis=mathutils.Matrix.Translation((0,0,Z))@mathutils.Matrix.Diagonal((1,1,k,1))@mathutils.Matrix.Translation((0,0,-Z))@o.matrix_basis
def glare(st=.12):
    """compositor FOG_GLOW, subtle"""
    s=bpy.context.scene;t=bpy.data.node_groups.new('post','CompositorNodeTree');s.compositing_node_group=t;t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor');a=t.nodes.new('CompositorNodeRLayers');g=t.nodes.new('CompositorNodeGlare');o=t.nodes.new('NodeGroupOutput')
    def st_(k,v):
        if k in g.inputs:g.inputs[k].default_value=v
    st_('Type','Fog Glow');st_('Quality','High');st_('Threshold',1.4);st_('Strength',st);st_('Size',.45);t.links.new(a.outputs['Image'],g.inputs['Image']);t.links.new(g.outputs['Image'],o.inputs[0]);s.render.use_compositing=True;print('glare',[(i.name,getattr(i,'default_value',None)) for i in g.inputs][1:7])
if __name__=='__main__':
    print('blender',bpy.app.version_string);load('villa.blend');materials();haze();grade();sky();portals();bounce();cameras();settings();glare()
    miss=[m.name for m in bpy.data.materials if m.users and (not m.node_tree or not any(n.type=='OUTPUT_MATERIAL' and n.inputs[0].links for n in m.node_tree.nodes))];print('unbuilt materials',miss);save('look.blend')
