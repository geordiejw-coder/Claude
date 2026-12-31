"""Procedural textures (numpy, all original - no brochure pixels are used) and Cycles materials.
Colours are read off brochure/finishes_premium_warm_p41.png and rooms/*.png."""
import os, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
from plan import TEX

rg=np.random.default_rng(11)
def fbm(n,beta=2.,fx=1.,fy=1.,lo=0,seed=0,hi=1e9):
    """tileable 1/f noise, unit variance; fx/fy stretch the spectrum"""
    r=np.random.default_rng(seed);f=np.fft.fft2(r.standard_normal((n,n)).astype(np.float32))
    k=np.fft.fftfreq(n)*n;KY,KX=np.meshgrid(k*fy,k*fx,indexing='ij');K=np.hypot(KX,KY);K[0,0]=1
    a=K**(-beta/2);a[(K<lo)|(K>hi)]=0;a[0,0]=0
    o=np.fft.ifft2(f*a).real;return ((o-o.mean())/o.std()).astype(np.float32)
def warp(img,dx,dy):
    n=img.shape[0];y,x=np.mgrid[:n,:n].astype(np.float32);return map_coordinates(img,[y+dy,x+dx],order=1,mode='wrap')
def ridge(n,w):return np.exp(-(n/w)**2)
def mix(a,b,t):t=np.clip(t,0,1)[...,None];return a*(1-t)+b*t
H=lambda h:np.array([int(h[i:i+2],16) for i in (1,3,5)],np.float32)/255
def save(name,a):
    Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(os.path.join(TEX,name+'.png'),compress_level=1)


def tex_floor():
    # ivory marble, 4 x 4 tiles of 1.2 m
    n=4096;big=fbm(n,2.6,seed=1,lo=3);fine=fbm(n,1.5,seed=2,lo=20);w1,w2=fbm(n,3.6,seed=3,lo=2),fbm(n,3.6,seed=4,lo=2)
    v=warp(fbm(n,4.6,seed=5,lo=3),w1*70,w2*70);v2=warp(fbm(n,4.4,seed=6,lo=5),w2*50,w1*50)
    c=mix(H('#DDD3C3')[None,None],H('#EDE6DA')[None,None],.5+.28*big+.05*fine)
    c=mix(c,H('#C9B79F')[None,None],.34*ridge(v,.028)*np.clip(.6+.5*w1,0,1));c=mix(c,H('#F5F0E8')[None,None],.4*ridge(v2,.04))
    c=mix(c,H('#CDBEA8')[None,None],.14*np.clip(fbm(n,1.9,seed=7,lo=10)-.6,0,1))
    t=n//4;out=np.zeros_like(c)
    for i in range(4):
        for j in range(4):   # break continuity from tile to tile
            a,b=rg.integers(0,n,2);p=np.roll(c,(a,b),(0,1))[:t,:t]
            out[i*t:i*t+t,j*t:j*t+t]=np.rot90(p,rg.integers(0,4))*(1+rg.normal()*.012)
    g=np.minimum(np.arange(n)%t,t-np.arange(n)%t);G=np.minimum.outer(g,g);k=np.clip(1-(G-0.6)/1.1,0,1)
    save('marble_floor',mix(out,H('#B9AC98')[None,None],k*.8));save('marble_plain',c[:2048,:2048])

def tex_stone():
    # white/grey Calacatta (3 m)
    n=3072;w1,w2=fbm(n,4,seed=21,lo=1),fbm(n,4,seed=22,lo=1);d1,d2=fbm(n,3.2,seed=23,lo=8),fbm(n,3.2,seed=24,lo=8)
    a=warp(fbm(n,5,1.7,.8,seed=25,lo=1.5),w1*110+d1*9,w2*110+d2*9);b=warp(fbm(n,4.8,1.5,.8,seed=26,lo=3),w2*80+d2*12,w1*80+d1*12)
    th=np.clip(.5+.5*fbm(n,2.4,seed=27,lo=2),0.05,1.2)
    c=mix(H('#F1EFEB')[None,None],H('#DEDCD8')[None,None],.35+.3*fbm(n,2.8,seed=28,lo=2))
    c=mix(c,H('#A9A7A5')[None,None],.55*ridge(a,.20)*th);c=mix(c,H('#77767A')[None,None],.85*ridge(a,.030)*th);c=mix(c,H('#A8A29A')[None,None],.6*ridge(b,.022)*th)
    save('calacatta',c)
    # honed grey-taupe marble for the dining table
    c=mix(H('#8E857D')[None,None],H('#B5ACA3')[None,None],.5+.4*b*.6+.12*d1);c=mix(c,H('#E3DCD4')[None,None],.8*ridge(a,.035)*th);c=mix(c,H('#6E655E')[None,None],.6*ridge(b,.04));save('grey_marble',c[:2048,:2048])

def tex_wood():
    # oak veneer: grain runs along V (rows)
    n=2048;w=fbm(n,3,seed=31,lo=1,fy=3)
    g=fbm(n,1.7,1,26,seed=32,lo=6);g2=fbm(n,1.0,1,45,seed=33,lo=60);bnd=fbm(n,2.6,1,9,seed=34,lo=2)
    rings=np.sin((bnd*2.2+w*.9)*5.5)
    c=mix(H('#BFA280')[None,None],H('#D3BC9C')[None,None],.5+.2*bnd+.2*g+.13*rings);c=mix(c,H('#967A58')[None,None],.22*np.clip(g2-.7,0,1)+.12*np.clip(rings-.55,0,1))
    save('oak',c)
    # engineered parquet: 0.2 x 2.0 m planks, 4 x 4 m, planks along V
    P=np.zeros((4096,4096,3),np.float32);pw=4096//20;pl=2048
    lt=mix(c,H('#DFCFB8')[None,None],np.full(c.shape[:2],.42))
    for i in range(21):
        o=rg.integers(0,pl)
        for j in range(3):
            x0,x1=i*pw,min((i+1)*pw,4096)
            if x1<=x0:continue
            a,b=rg.integers(0,2048,2);pt=np.take(np.take(lt,(np.arange(pl)+a)%2048,0),(np.arange(x1-x0)+b)%2048,1)*(1+rg.normal()*.035)
            pt=pt.copy();pt[:2]*=.62;pt[:,:2]*=.66
            ys=(np.arange(pl)+o+(j-1)*pl);ok=(ys>=0)&(ys<4096);P[ys[ok],x0:x1]=pt[ok]
    save('parquet',P)

def tex_misc():
    # exterior travertine-look paving 0.6 x 1.2 (4.8 m)
    n=2048;b=fbm(n,2.,1,3,seed=41,lo=4);c=mix(H('#C9B79C')[None,None],H('#DCCDB5')[None,None],.5+.3*b);y,x=np.mgrid[:n,:n];tx,ty=n//8,n//4
    row=y//ty;xx=(x+(row%2)*0)%tx;G=np.minimum(np.minimum(xx,tx-xx),np.minimum(y%ty,ty-y%ty));idx=(x//tx)*7+row*13
    c*=(1+(np.random.default_rng(3).normal(size=200)*.03)[idx%200])[...,None];save('paving',mix(c,H('#8F8069')[None,None],(G<2)*.8))
    # soil/grass base, sand bed
    b=fbm(1024,1.6,seed=51,lo=3);save('grass',mix(H('#5A6838')[None,None],H('#838F56')[None,None],.5+.25*b));save('sand',mix(H('#CDB892')[None,None],H('#E2D2B4')[None,None],.5+.25*b))
    # terracotta/timber panel
    b=fbm(1024,1.8,1,8,seed=52,lo=3);save('terracotta',mix(H('#8E6850')[None,None],H('#A98468')[None,None],.5+.25*b))

def tex_soft():
    # rugs
    def rug(name,lo,hi,base,seed,aniso=1.):
        n=1536;a=fbm(n,2.3,1,aniso,seed=seed,lo=2);b=fbm(n,.4,seed=seed+1,lo=80);l=np.sin(np.arange(n)*2*np.pi*192/n)[None]*.07
        save(name,mix(H(lo)[None,None],H(hi)[None,None],base+.22*a+.10*b+l))
    rug('rug_grey','#8E8A86','#C9C5BF',.5,61,2);rug('rug_pale','#C9C4BC','#E6E2DB',.6,63);rug('rug_dark','#4A4541','#7C756E',.5,65,3)
    # navy brush rug (office), faded navy/ivory (master)
    n=1536;a=warp(fbm(n,3.4,1,5,seed=67,lo=1.5),fbm(n,3.6,seed=68,lo=1)*160,fbm(n,3,seed=69,lo=1)*160);b=fbm(n,.4,seed=70,lo=80)
    save('rug_navy',mix(H('#D8D4CD')[None,None],H('#2C3350')[None,None],np.clip((a-.25)*2.2,0,1)*.92+.05*b))
    y,x=np.mgrid[:n,:n]/n;a=fbm(n,1.6,1,9,seed=71,lo=2);e=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))
    save('rug_master',mix(H('#C6C5C6')[None,None],H('#4E5876')[None,None],np.clip(.95-e*7+.22*a,.12,.9)+.06*b))
    # woven leather (dining chair backs), linen
    n=512;y,x=np.mgrid[:n,:n];u=((x+y)//32)%2;v=.5+.5*np.sin((x-y)*2*np.pi/32)*(2*u-1)
    save('weave',mix(H('#7B5438')[None,None],H('#9C7250')[None,None],v*.8+.1*fbm(n,1,seed=73)))
    b=fbm(n,.3,1,1,seed=74,lo=30);save('linen_n',np.repeat((.5+.16*(np.sin(x*2*np.pi*64/n)+np.sin(y*2*np.pi*64/n))*.5+.10*b)[...,None],3,2))
    b=fbm(1024,1.0,seed=75,lo=8);save('plaster_n',np.repeat((.5+.15*b)[...,None],3,2))
    # abstract artwork (no lettering)
    n=1024;y,x=np.mgrid[:n,:n]/n;c=np.tile(H('#D9C4A5')[None,None],(n,n,1));j=fbm(n,4,seed=76,lo=2)*.012
    c=mix(c,H('#7A5140')[None,None],((x-.72)**2/.10+(y-.30)**2/.07+j*6<1)*1.);c=mix(c,H('#AE8C66')[None,None],((x-.25)**2/.05+(y-.68)**2/.16+j*6<1)*1.)
    c=mix(c,H('#EADBC2')[None,None],((x-.55)**2/.02+(y-.75)**2/.05+j*6<1)*1.);r=np.abs(np.hypot(x-.35,y-.45)-.33+j);c=mix(c,H('#3C2A22')[None,None],r<.005)
    save('art',np.clip(c*(1+.03*fbm(n,1,seed=77)[...,None]),0,1))

def textures():
    from multiprocessing import Pool
    os.makedirs(TEX,exist_ok=True)
    with Pool(4) as p:
        for r in [p.apply_async(f) for f in (tex_floor,tex_stone,tex_wood,tex_misc,tex_soft)]:r.get()

# ------------------------------------------------------------------ Cycles materials
def lin(h):
    c=H(h);return tuple(np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))+(1.,)

def build(bpy):
    mats={}
    def new(name):
        m=bpy.data.materials.new(name);m.use_nodes=True;m.cycles.emission_sampling='NONE';mats[name]=m
        t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');return m,t,o
    def node(t,k,**kw):
        n=t.nodes.new(k)
        for a,b in kw.items():
            if a.startswith('_'):n.inputs[a[1:].replace('_',' ')].default_value=b
            else:setattr(n,a,b)
        return n
    def tex(t,img,size,cs='sRGB'):
        im=bpy.data.images.load(os.path.join(TEX,img+'.png'),check_existing=True);im.colorspace_settings.name=cs
        uv=node(t,'ShaderNodeUVMap',uv_map='UV');mp=node(t,'ShaderNodeMapping');mp.inputs['Scale'].default_value=(1/size,1/size,1) if np.isscalar(size) else (1/size[0],1/size[1],1)
        i=node(t,'ShaderNodeTexImage',image=im);t.links.new(uv.outputs[0],mp.inputs[0]);t.links.new(mp.outputs[0],i.inputs[0]);return i.outputs[0]
    def pbr(name,col=None,img=None,size=1,rough=.6,metal=0,spec=.5,bump=None,bs=1,bd=.002,sheen=0,coat=0,trans=0,leaf=False):
        """GI attribute (baked irradiance/pi) x albedo goes to emission; the sun, reflections and glass stay live."""
        m,t,o=new(name);L=t.links.new
        p=node(t,'ShaderNodeBsdfPrincipled');p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Specular IOR Level'].default_value=spec
        if rough>=.85:p.inputs['Specular IOR Level'].default_value=0   # matte surfaces: a rough lobe only adds noise
        p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.08
        if img:c=tex(t,img,size)
        elif leaf:
            uv=node(t,'ShaderNodeUVMap',uv_map='UV');sx=node(t,'ShaderNodeSeparateXYZ');L(uv.outputs[0],sx.inputs[0]);r=node(t,'ShaderNodeValToRGB');L(sx.outputs[0],r.inputs[0])
            e=r.color_ramp.elements;e[0].color=lin(col[0]);e[1].color=lin(col[1]);c=r.outputs[0]
        else:n=node(t,'ShaderNodeRGB');n.outputs[0].default_value=lin(col);c=n.outputs[0]
        L(c,p.inputs['Base Color'])
        if bump:
            b=node(t,'ShaderNodeBump');b.inputs['Strength'].default_value=bs;b.inputs['Distance'].default_value=bd;L(tex(t,bump[0],bump[1],'Non-Color'),b.inputs['Height']);L(b.outputs[0],p.inputs['Normal'])
        if not metal:
            g=node(t,'ShaderNodeAttribute',attribute_name='GI');mx=node(t,'ShaderNodeVectorMath',operation='MULTIPLY');L(c,mx.inputs[0]);L(g.outputs['Color'],mx.inputs[1])
            L(mx.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=1
        s=p.outputs[0]
        if trans:
            tr=node(t,'ShaderNodeBsdfTranslucent');L(c,tr.inputs[0]);ms=node(t,'ShaderNodeMixShader');ms.inputs[0].default_value=trans;L(s,ms.inputs[1]);L(tr.outputs[0],ms.inputs[2]);s=ms.outputs[0]
        L(s,o.inputs[0]);return m,t,o,s
    def glass(name,tint,refl=1.,rough=0.):
        m,t,o=new(name);L=t.links.new
        tr=node(t,'ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(*tint,1);gl=node(t,'ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=rough
        fr=node(t,'ShaderNodeFresnel');fr.inputs[0].default_value=1.45
        lp=node(t,'ShaderNodeLightPath');inv=node(t,'ShaderNodeMath',operation='SUBTRACT');inv.inputs[0].default_value=refl;L(lp.outputs['Is Shadow Ray'],inv.inputs[1])
        cl=node(t,'ShaderNodeMath',operation='MULTIPLY');cl.use_clamp=True;L(fr.outputs[0],cl.inputs[0]);L(inv.outputs[0],cl.inputs[1])
        ms=node(t,'ShaderNodeMixShader');L(cl.outputs[0],ms.inputs[0]);L(tr.outputs[0],ms.inputs[1]);L(gl.outputs[0],ms.inputs[2]);L(ms.outputs[0],o.inputs[0])
    def emit(name,col,st):
        m,t,o=new(name);e=node(t,'ShaderNodeEmission');e.inputs[0].default_value=lin(col);e.inputs[1].default_value=st;t.links.new(e.outputs[0],o.inputs[0]);m['emitter']=True
    B=('plaster_n',1.2);Ln=('linen_n',.10)
    pbr('plaster','#ECE8E0',rough=.85,spec=.25,bump=B,bs=.25);pbr('ceiling','#F4F3EF',rough=.9,spec=.2);pbr('gap','#8C877F',rough=.9,spec=.1)
    pbr('marble_floor',img='marble_floor',size=4.8,rough=.22);pbr('marble',img='marble_plain',size=2.4,rough=.24)
    pbr('oak',img='oak',size=2.4,rough=.42,spec=.4);pbr('parquet',img='parquet',size=4.0,rough=.35,spec=.45)
    pbr('calacatta',img='calacatta',size=3.0,rough=.16);pbr('grey_marble',img='grey_marble',size=2.0,rough=.22)
    pbr('frame','#2B2C2F',rough=.38,spec=.5);pbr('slat','#34363A',rough=.5);pbr('charcoal_door','#38383A',rough=.55,bump=('plaster_n',.5),bs=.5)
    pbr('skirting','#E2D9CA',rough=.4);pbr('black','#17171A',rough=.3);pbr('screen','#08090B',rough=.12);pbr('white','#EEECE7',rough=.35);pbr('ceramic','#E9E4DB',rough=.25)
    pbr('silver','#C9CCCF',rough=.28,metal=1);pbr('brushed','#B4BABD',rough=.36,metal=1);pbr('bronze','#7A6148',rough=.32,metal=1);pbr('copper','#A87B5E',rough=.25,metal=1)
    pbr('linen_grey','#7F7B78',rough=.95,spec=.15,bump=Ln);pbr('linen_dark','#5C5855',rough=.95,spec=.15,bump=Ln);pbr('linen_white','#DAD6CF',rough=.95,spec=.15,bump=Ln);pbr('linen_cream','#D3C8B8',rough=.95,spec=.15,bump=Ln)
    pbr('taupe','#8B7D70',rough=.95,spec=.15,bump=Ln);pbr('blush','#A68E80',rough=.8,spec=.2,bump=Ln);pbr('pale_blue','#BFC6C6',rough=.9,spec=.15,bump=Ln);pbr('navy','#3A425C',rough=.9,spec=.15,bump=Ln)
    pbr('cognac','#8F6748',rough=.5,spec=.35);pbr('cognac_weave',img='weave',size=.12,rough=.5,spec=.35,bump=('weave',.12),bs=.5)
    pbr('blue_table','#8C99A6',rough=.35);pbr('dark_wood','#3A2A20',rough=.4);pbr('book','#6E6258',rough=.7);pbr('book2','#B9AE9E',rough=.7);pbr('candle','#EFE3C6',rough=.5);pbr('soil','#4A3A2C',rough=1)
    for r in ('rug_grey','rug_pale','rug_dark'):pbr(r,img=r,size=2.4,rough=1,spec=.05,bump=(r,2.4),bs=.6,bd=.006)
    pbr('rug_navy',img='rug_navy',size=3.6,rough=1,spec=.05);pbr('rug_master',img='rug_master',size=(3.9,3.1),rough=1,spec=.05);pbr('art',img='art',size=1.15,rough=.8,spec=.1)
    pbr('drape','#CFC8BD',rough=.95,spec=.1,trans=.22)
    pbr('paving',img='paving',size=4.8,rough=.6,spec=.3);pbr('grass',img='grass',size=2.,rough=1,spec=.1);pbr('sand',img='sand',size=2.,rough=1,spec=.1);pbr('gravel','#C7B697',rough=1,spec=.1)
    pbr('ext_white','#EDEAE4',rough=.9,spec=.15,bump=B,bs=.3);pbr('pod_stone','#E4DFD6',rough=.9,spec=.15,bump=B,bs=.6,bd=.01);pbr('terracotta',img='terracotta',size=2.,rough=.65);pbr('pod_slat','#41362E',rough=.55);pbr('bronze_frame','#5C4B3D',rough=.4)
    pbr('trunk','#8B7355',rough=1,spec=.1);pbr('stone','#BFAF98',rough=.9,spec=.15);pbr('ext_grey','#8F9091',rough=.8)
    LF=dict(leaf=True,rough=.5,spec=.35,trans=.35)
    pbr('blade',('#5F7038','#8F9C5C'),**LF);pbr('leaf',('#35561F','#6B8A3A'),**LF);pbr('leaf_dark',('#27431C','#4B6A2E'),**LF);pbr('leaf_grey',('#6E7F68','#9FAE93'),**LF);pbr('palm',('#4C6428','#8A9A4C'),**LF)
    pbr('flower_white',('#F2EDE2','#E6DCC8'),**LF);pbr('flower_blue',('#6F78B4','#A9AEDB'),**LF);pbr('flower_plum',('#7A3148','#B0647A'),**LF)
    # sheer: half open weave, half back-lit cloth
    m,t,o,s=pbr('sheer','#F1EEE8',rough=1,spec=0,trans=.5)
    tr=node(t,'ShaderNodeBsdfTransparent');ms=node(t,'ShaderNodeMixShader');ms.inputs[0].default_value=.46;t.links.new(s,ms.inputs[1]);t.links.new(tr.outputs[0],ms.inputs[2]);t.links.new(ms.outputs[0],o.inputs[0])
    glass('glass',(.95,.965,.96));glass('glass_guard',(.93,.955,.945));glass('glass_smoke',(.64,.56,.48),1.,.03);glass('glass_globe',(.62,.58,.55),1.4)
    emit('led','#FFD9A8',9);emit('spot_disc','#FFE3C0',14);emit('bulb','#FFD9A8',8);emit('flame','#FFC27A',4)
    return mats

if __name__=='__main__':
    textures()
