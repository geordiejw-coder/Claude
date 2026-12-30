"""Interior styling + landscape. Layout follows the Aldar plan; the furniture itself is our own coastal-Mediterranean direction.
 python furnish.py  (WORK/shell.blend -> WORK/villa.blend)"""
from kit import *
g=np.random.default_rng(11)
# ------------------------------------------------------------------ vessels
def bowl(m,r,h,*a,**k):return put([lathe('bowl',m,[(0,.0),(r*.42,0),(r*.46,.004),(r*.8,h*.45),(r,h),(r*.965,h+.002),(r*.76,h*.48),(r*.4,.018),(0,.014)],56)],*a,**k)
def vase(m,prof,*a,**k):return put([lathe('vase',m,prof,56)],*a,**k)
V1=[(0,0),(.07,0),(.085,.01),(.13,.10),(.135,.17),(.10,.25),(.045,.29),(.04,.33),(.052,.345),(.046,.347),(.034,.33),(.036,.29),(0,.27)]
V2=[(0,0),(.055,0),(.075,.05),(.08,.20),(.06,.34),(.03,.40),(.028,.47),(.036,.48),(.030,.48),(.022,.46),(0,.40)]
V3=[(0,0),(.11,0),(.16,.04),(.19,.14),(.17,.25),(.10,.31),(.085,.325),(.095,.34),(.085,.342),(.07,.32),(0,.28)]
def planter(x,y,z,r,h,m='raw_stone',col=C):
    put([lathe('planter',m,[(0,0),(r*.72,0),(r*.78,.015),(r*.95,h*.55),(r,h-.02),(r*.985,h),(r*.86,h),(r*.84,h-.05),(0,h-.07)],64,col=col)],x,y,z);put([lathe('soil',"soil",[(r*.85,h-.06),(0,h-.055)],32,col=col,sub=0)],x,y,z)
def olive(x,y,z,s,rz=0,col=C):return ast('tree_small_02',['tree_small_02_trunk','tree_small_02_LOD1'],x,y,z,rz,s=s,col=col)
def trim(obs,xm,ym):
    """prune foliage that would pass through a wall or pane"""
    for o in obs:
        o.data=o.data.copy();M=np.array(o.matrix_basis);me=o.data;n=len(me.vertices);v=np.empty(n*3,np.float32);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3];bad=(v[:,0]>xm)|(v[:,1]>ym)
        bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(bad)[0]],context='VERTS');bm.to_mesh(me);bm.free()
    return obs
def prune(obs,bad):
    """drop foliage where bad(xyz) is true: nothing may poke through a wall or a lamp"""
    for o in obs:
        o.data=o.data.copy();M=np.array(o.matrix_basis);me=o.data;n=len(me.vertices);v=np.empty(n*3,np.float32);me.vertices.foreach_get('co',v);b=bad(v.reshape(-1,3)@M[:3,:3].T+M[:3,3])
        if not b.any():continue
        bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[i] for i in np.nonzero(b)[0]],context='VERTS');bm.to_mesh(me);bm.free()
    return obs
def branches(x,y,z,s=.5,rz=0,n='searsia_lucida_g_LOD0'):return ast('searsia_lucida',n,x,y,z,rz,s=s)
def spot_row(P,z,name):
    for i,(x,y) in enumerate(P):
        put([lathe('spot_ring','alu_dark',[(.030,.0),(.030,-.003),(.047,-.003),(.047,.0)],28,col='COL_SHELL_FF' if z<4 else 'COL_ROOF_CEILINGS',sub=0),lathe('spot_lens','spot_glow',[(0,.004),(.030,.004)],20,col='COL_SHELL_FF' if z<4 else 'COL_ROOF_CEILINGS',sub=0)],x,y,z-.002)
        l=bpy.data.lights.new('spot_'+name,'SPOT');l.energy=26;l.spot_size=math.radians(62);l.spot_blend=.65;l.shadow_soft_size=.03;l.use_temperature=True;l.temperature=2850;o=bpy.data.objects.new(f'L_{name}_{i}',l);o.location=(x,y,z-.03);link(o,C)
def glow(name,x,y,z,w,r=.05):
    l=bpy.data.lights.new(name,'POINT');l.energy=w;l.shadow_soft_size=r;l.use_temperature=True;l.temperature=2700;o=bpy.data.objects.new('L_'+name,l);o.location=(x,y,z);link(o,C)
def rug(n,m,x0,x1,y0,y1,z,t=.016):
    P=[(px+(x0+x1)/2,py+(y0+y1)/2) for px,py in rrect(x1-x0,y1-y0,.02,3)];return poly(n,m,P,z,z+t,bev=.006,seg=3)
# ------------------------------------------------------------------ seating
def sofa_run(L,n,m='boucle',depth=1.02,arm=(1,1),back=True,pil=()):
    """low modular sofa along +X, back at y=0, origin at back-left; cloth-simulated cushions on an upholstered plinth"""
    O=[box('sofa_plinth',C,'smoked_oak',.06,L-.06,.08,depth-.10,.02,.075,bev=.004),box('sofa_base',C,m,0,L,0,depth,.075,.25,bev=.045,seg=5)];a0=.20 if arm[0] else 0;a1=.20 if arm[1] else 0
    if back:O.append(box('sofa_back',C,m,0,L,0,.20,.20,.66,bev=.07,seg=6))
    if arm[0]:O.append(box('sofa_arm',C,m,0,.21,.02,depth,.20,.56,bev=.07,seg=6))
    if arm[1]:O.append(box('sofa_arm',C,m,L-.21,L,.02,depth,.20,.56,bev=.07,seg=6))
    w=(L-a0-a1)/n
    for i in range(n):
        x=a0+w*(i+.5);s=soft('seat_a',m,x,.61,.225,0);s.scale=((w-.0)/1.02,.84/1.02,.215/.46);O.append(s)
        if back:b=soft('back_a',m,x,.27,.43,g.normal()*1.5,rx=-9+g.normal()*1.5);b.scale=((w-.02)/1.04,.72,.86);O.append(b)
    for (px,py,pz,rz,rx,k,pm) in pil:O.append(soft(k,pm,px,py,pz,rz,rx=rx))
    return O
def teak_sofa(L=2.3,D=.88,m='outdoor_linen'):
    """open-frame outdoor sofa: slim teak rails and slats, deep loose cushions. origin back-left, front toward +Y"""
    w='teak';t=.045;B=[(x,x+t,y,y+t,0,h) for x in(0,L-t) for y,h in((0,.70),(D-t,.56))]+[(t,L-t,0,t,.24,.30),(t,L-t,D-t,D,.24,.30),(t,L-t,.005,t-.005,.655,.70)]
    B+=[(x,x+t,t,D-t,.24,.30) for x in(0,L-t)]+[(x-.012,x+t+.012,-.01,D+.01,.56 if 0 else .565,.592) for x in(0,L-t)]
    O=[boxes('teak_frame',C,w,B,bev=.007,seg=4),boxes('teak_slats',C,w,[(t,L-t,.07+i*.095,.07+i*.095+.06,.285,.303) for i in range(8)]+[(.10+i*.115,.10+i*.115+.022,.012,.032,.30,.655) for i in range(int((L-.16)/.115))],bev=.003)]
    n=2;W_=(L-2*t-.02)/n
    for i in range(n):
        x=t+.01+W_*(i+.5);s=soft('seat_a',m,x,.50,.303,0);s.scale=(W_/1.03,.80/1.02,.17/.46*1.0);O.append(s);b=soft('back_a',m,x,.17,.43,g.normal()*2,rx=-11);b.scale=(W_/1.06,.62,.82);O.append(b)
    for a in((.36,.36,.60,-14,-20,'pillow_50','cloth_rust'),(L-.40,.35,.60,12,-20,'pillow_50','cloth_sand'),(L-.78,.40,.58,-6,-22,'pillow_60','linen_oat')):O.append(soft(a[5],a[6],a[0],a[1],a[2],a[3],rx=a[4]+90 if 0 else a[4]))
    return O
def dining_chair(m='cognac'):
    """barrel-back chair: saddle-leather shell, simulated seat pad, tapered smoked-oak legs"""
    O=[];n=30;k=8;V=[];F=[]
    for i in range(n+1):
        a=math.radians(-98+196*i/n);top=.79-.185*abs(a/math.radians(98))**2.4
        for j in range(k+1):
            t=j/k;z=.41+(top-.41)*t;r=.245+.035*t;V.append((r*1.0*math.sin(a),-r*.96*math.cos(a),z))
    for i in range(n):
        for j in range(k):q=i*(k+1)+j;F.append((q,q+k+1,q+k+2,q+1))
    s=mesh_obj('chair_shell',C,V,F,m,bev=0);s.data.shade_smooth();t=s.modifiers.new('t','SOLIDIFY');t.thickness=.026;t.offset=0;b=s.modifiers.new('b','BEVEL');b.width=.010;b.segments=4;b.limit_method='ANGLE';u=s.modifiers.new('s','SUBSURF');u.levels=u.render_levels=1;O.append(s)
    O.append(poly('chair_seat',m,blob(.45,.44,2.6),.385,.43,bev=.016,seg=4));p=soft('chairpad',m,0,.005,.425);p.scale=(.80,.80,1.);O.append(p)
    for x,y in ((-.155,-.135),(.155,-.135),(-.165,.165),(.165,.165)):
        P=np.array([[0,0,.39],[x*.12,y*.12,0]]);o=lathe('leg','smoked_oak',[(0,0),(.011,0),(.013,.004),(.020,.39),(0,.392)],20,sub=0);o.matrix_basis=T(x,y,0)@Mx.Rotation(math.radians(-5*np.sign(y)),4,'X')@Mx.Rotation(math.radians(5*np.sign(x)),4,'Y')@o.matrix_basis if 0 else T(x,y,0);O.append(o)
    O.append(boxes('chair_rail','smoked_oak' if 0 else C,'smoked_oak',[(-.155,.155,-.145,-.125,.345,.385),(-.165,.165,.155,.175,.345,.385),(-.170,-.150,-.13,.16,.345,.385),(.150,.170,-.13,.16,.345,.385)],bev=.003));return O
def stool():
    O=[poly('stool_seat','linen_cream',blob(.42,.40,3),.63,.675,bev=.016,seg=4)];p=soft('chairpad','linen_cream',0,0,.668);p.scale=(.86,.84,.9);O.append(p);n=20;V=[];F=[]
    for i in range(n+1):
        a=math.radians(-72+144*i/n)
        for j in range(6):t=j/5;V.append(((.205+.02*t)*math.sin(a),-(.205+.02*t)*math.cos(a),.655+.235*t))
    for i in range(n):
        for j in range(5):q=i*6+j;F.append((q,q+6,q+7,q+1))
    s=mesh_obj('stool_back',C,V,F,'linen_cream',bev=0);t=s.modifiers.new('t','SOLIDIFY');t.thickness=.032;t.offset=0;b=s.modifiers.new('b','BEVEL');b.width=.013;b.segments=4;u=s.modifiers.new('s','SUBSURF');u.levels=u.render_levels=1;s.data.shade_smooth();O.append(s)
    L=[(-.17,-.16),(.17,-.16),(.17,.16),(-.17,.16)]
    for x,y in L:O.append(tube('stool_leg','brass_dark',[(x*.92,y*.92,.64),(x*1.12,y*1.12,.004)],.0105))
    O.append(tube('stool_ring','brass_dark',[(x*1.07,y*1.07,.24) for x,y in L],.008,closed=True,smooth=False));return O
def lounge(*a):return ast('modern_arm_chair_01','modern_arm_chair_01',*a,remap={'modern_arm_chair_01_pillow':'linen_oat'})
# ------------------------------------------------------------------ rooms
def living():
    # modular L-sectional: long leg on the east wall, return along the south glazing, open to the arriving camera
    P=[(.62,.44,.56,-10,-14,'pillow_50','linen_oat'),(1.02,.48,.53,12,-20,'pillow_60','rust_linen'),(2.02,.43,.56,8,-14,'pillow_50','linen_sand')]
    put(sofa_run(2.55,2,arm=(0,1),pil=P),13.66,26.44,0,90)
    put(sofa_run(3.02,3,arm=(1,0),pil=[(.60,.43,.56,-9,-14,'pillow_50','boucle_dark'),(1.95,.44,.56,7,-15,'pillow_60','linen_oat')]),10.64,25.42)
    soft('throw_arm','wool_throw',11.86,25.98,-.115,0,s=1.)
    rug('rug_living','rug_wool',9.95,13.25,25.75,29.15,0)
    tr='travertine';poly('coffee_big',tr,[(x+11.42,y+27.72) for x,y in blob(1.25,1.05,2.4,96,.03,2)],.30,.375,bev=.022,seg=5);[poly('coffee_leg',tr,[(x+cx,y+cy) for x,y in blob(.34,.30,2.2,48)],.016,.30,bev=.01) for cx,cy in ((11.10,27.52),(11.72,27.95))]
    poly('coffee_small',tr,[(x+12.02,y+28.62) for x,y in blob(.62,.58,2.2,72,.03,5)],.016,.27,bev=.03,seg=5)
    h=books(11.18,27.88,.375,12,[(.25,.33,.032,'cloth_sand'),(.23,.30,.026,'cloth_rust'),(.20,.26,.022,'cloth_ivory')]);bowl('stoneware_dark',.075,.05,11.18,27.88,h)
    bowl('stoneware',.17,.085,11.42,27.42,.375);vase('stoneware',V1,11.80,27.86,.375);branches(11.80,27.86,.62,.62,40)
    vase('stoneware_dark',V2,12.02,28.62,.27,s=.6)
    lounge(10.02,28.75,.0,62)
    planter(12.98,29.55,0,.27,.46);prune(trim(olive(12.98,29.55,.40,.60,150),13.66,30.10),lambda p:(np.hypot(p[:,0]-13.40,p[:,1]-28.98)<.34)&(p[:,2]>1.2)&(p[:,2]<2.3))
    x,y=13.40,28.98+.12;tube('lamp_stem','brass',[(x,y,.02),(x,y,1.50)],.009);lathe_(x,y);glow('floor_lamp',x,y,1.56,14)
    poly('side_table','travertine',[(a+10.33,b+25.92) for a,b in blob(.40,.40,2,48)],0,.44,bev=.02,seg=4);vase('stoneware_dark',V3,10.33,25.92,.44,s=.55)
    art(13.695,27.75,2.0,1.60,1.15,'x',-1)
    for n,m,a,b,yy,s in (('drape_L','drape',9.55,10.02,30.03,1),('sheer_R','sheer',12.42,13.05,30.05,2),('drape_R','drape',13.02,13.45,30.02,3)):curtain('curtain_'+n,m,a,b,yy,.012,3.22,seed=s,amp=.05)
    for a,b,s,m in((9.6,10.1,4,'drape'),(12.45,13.0,5,'drape'),(10.1,11.0,14,'sheer'),(11.7,12.5,15,'sheer')):curtain('curtain_S%d'%s,m,a,b,25.33,.012,3.22,seed=s,amp=.045)
    # suspended linen-paper pendant cluster in the void
    for x,y,z,r in ((11.35,27.35,3.95,.25),(12.0,28.0,4.40,.20),(11.55,28.45,3.50,.16)):
        put([lathe('paper_lamp','paper_glow',[(r*max(.14,abs(math.cos(t))**.85),r*.66*math.sin(t)) for t in np.linspace(-1.44,1.44,40)],128,sub=0)],x,y,z);tube('cord','brass_dark',[(x,y,z+r*.6),(x,y,FC+.02)],.0025);glow('void',x,y,z,9,r*.5)
def lathe_(x,y):
    n=72;P=[];put([lathe('lamp_shade','shade_glow',[(.155,1.44),(.20,1.74)],96,sub=0)],x,y,0);put([lathe('lamp_base','brass',[(0,0),(.14,0),(.145,.006),(.14,.014),(.02,.022),(0,.022)],48)],x,y,0)
def art(c,u,z,w,h,ax,sg):
    """plaster-relief panel, no text: sculpted arcs in a slim oak frame"""
    nu,nv=90,70;V=[];UV=[]
    for j in range(nv+1):
        for i in range(nu+1):
            a,b=i/nu,j/nv;X,Y=(a-.5)*w,(b-.5)*h;r=math.hypot(X+.18*w,Y+.30*h);d=.012*math.tanh(8*math.sin(r*13))*(1 if r>.18 else .3)*min(1,6*min(a,1-a,b,1-b)+.0);d+=.006*math.sin(9*X+4*Y)
            q=c+sg*(.022+d);V.append((q,u+X,z+Y) if ax=='x' else (u+X,q,z+Y));UV.append((X,Y))
    k=nu+1;F=[(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) for j in range(nv) for i in range(nu)];F=[q[::-1] for q in F] if (ax=='x')!=(sg>0) else F;mesh_obj('art_relief',C,V,F,'plaster_art',bev=0,uv=[UV[v] for f in F for v in f]).data.shade_smooth()
    f=.014;B=[(u-w/2-f,u-w/2,z-h/2-f,z+h/2+f),(u+w/2,u+w/2+f,z-h/2-f,z+h/2+f),(u-w/2,u+w/2,z-h/2-f,z-h/2),(u-w/2,u+w/2,z+h/2,z+h/2+f)];c0,c1=sorted((c,c+sg*.045));boxes('art_frame',C,'oak',[(c0,c1,a,b,p,q) if ax=='x' else (a,b,c0,c1,p,q) for a,b,p,q in B],bev=.002)
def kitchen():
    x0,xf=2.625,3.265;o='oak'
    def fronts(name,Y,z0,z1,x,m=o,t=.019,gp=.003):return boxes(name,C,m,[(x-t,x,a+gp/2,b-gp/2,z0+gp/2,z1-gp/2) for a,b in zip(Y,Y[1:])],bev=.0015,grain='z')
    # tall units (integrated appliances) both ends
    for n,Y in (('A',[25.24,25.80,26.40,27.0]),('B',[29.42,30.12])):
        box('tall_carcass_'+n,C,'oak_dark',x0,xf-.021,Y[0],Y[-1],.10,2.72,bev=0);box('tall_plinth_'+n,C,'alu_dark',x0,xf-.06,Y[0],Y[-1],0,.10,bev=.001)
        fronts('tall_lo_'+n,Y,.10,1.02,xf);fronts('tall_hi_'+n,Y,1.02,2.72,xf);boxes('tall_pull_'+n,C,'brass',[(xf,xf+.018,b-.05,b-.038,.92,1.40) for b in Y[1:]],bev=.002)
    # base run, stone top, full-height backsplash, bronze-glass uppers, LED
    Y=[27.0,27.80,28.62,29.42];box('base_carcass',C,'oak_dark',x0,xf-.021,Y[0],Y[-1],.10,.86,bev=0);box('base_plinth',C,'alu_dark',x0,xf-.06,Y[0],Y[-1],0,.10,bev=.001)
    fronts('base_lo',Y,.10,.48,xf);fronts('base_hi',Y,.48,.835,xf);box('counter',C,'calacatta',x0,xf+.012,Y[0]+.001,Y[-1]-.001,.86,.90,bev=.003);box('backsplash',C,'calacatta',x0,x0+.02,Y[0],Y[-1],.90,1.50,bev=.001)
    U=[27.0,27.605,28.21,28.815,29.42];ux=x0+.36
    boxes('upper_carcass',C,'oak',[(x0,ux-.022,U[0],U[-1],1.50,1.522),(x0,ux-.022,U[0],U[-1],2.698,2.72)]+[(x0,ux-.022,y-.009 if 0<i<4 else (y if i==0 else y-.018),y+.009 if 0<i<4 else (y+.018 if i==0 else y),1.522,2.698) for i,y in enumerate(U)]+[(x0,x0+.012,U[0],U[-1],1.522,2.698)],bev=.001,grain='z')
    boxes('upper_shelf',C,'glass_shelf',[(x0+.014,ux-.03,U[i]+.02,U[i+1]-.02,z,z+.008) for i in range(4) for z in(1.90,2.30)],bev=0)
    fr=[]
    for a,b in zip(U,U[1:]):a+=.0015;b-=.0015;fr+=[(ux-.02,ux,a,a+.045,1.502,2.718),(ux-.02,ux,b-.045,b,1.502,2.718),(ux-.02,ux,a+.045,b-.045,1.502,1.547),(ux-.02,ux,a+.045,b-.045,2.673,2.718)]
    boxes('upper_frames',C,'oak',fr,bev=.0015,grain='z');boxes('upper_glass',C,'glass_bronze',[(ux-.012,ux-.008,a+.046,b-.046,1.547,2.673) for a,b in zip(U,U[1:])],bev=0)
    boxes('led_under',C,'led',[(x0+.30,x0+.312,U[0]+.03,U[-1]-.03,1.494,1.4995)],bev=0);boxes('led_in',C,'led',[(ux-.05,ux-.04,U[i]+.03,U[i+1]-.03,z,z+.004) for i in range(4) for z in(2.69,)],bev=0)
    for z,e in((1.488,14.),(2.68,6.)):
        l=bpy.data.lights.new('led','AREA');l.shape='RECTANGLE';l.size=2.3;l.size_y=.02;l.energy=e;l.use_temperature=True;l.temperature=2850;q=bpy.data.objects.new('L_led',l);q.location=(x0+.27,28.21,z);q.rotation_euler=(0,0,math.pi/2);link(q,C)
    box('bulkhead','COL_SHELL_GF','plaster',x0,xf,25.215,30.175,2.723,GC,bev=.003);boxes('bulk_gap',C,'gap',[(xf-.03,xf-.001,25.24,30.12,2.7205,2.7225)],bev=0)
    for (y,z,k) in ((27.3,1.522,0),(27.9,1.908,1),(28.5,1.522,2),(29.1,2.308,0),(27.3,2.308,3),(28.5,2.308,1),(29.1,1.908,2),(27.9,1.522,3)):
        m=('stoneware','ceramic_white','stoneware_dark','stoneware')[k]
        if k==3:
            for i in range(5):bowl(m,.085-.001*i,.04,x0+.17,y,z+.012*i)
        elif k==1:[put([lathe('cup',m,[(0,0),(.03,0),(.036,.02),(.038,.085),(.035,.085),(.032,.02),(0,.008)],32)],x0+.12+.09*(i%2),y-.12+.12*(i//2)*1.,z) for i in range(5)]
        elif k==2:vase(m,V3,x0+.17,y,z,s=.62)
        else:bowl(m,.12,.07,x0+.17,y-.06,z);bowl(m,.10,.06,x0+.17,y-.06,z+.022)
    box('hob',C,'black_glass',x0+.09,x0+.58,27.88,28.54,.90,.906,bev=.002)
    ast('wooden_bowl_01','wooden_bowl_01',2.95,29.05,.90,30);[ast('food_lime_01','food_lime_01',2.95+.05*math.cos(i*2.1),29.05+.05*math.sin(i*2.1),.925+.02*(i>3),i*50,ry=70,s=.9) for i in range(5)]
    vase('ceramic_white',V2,2.80,27.28,.90,s=.75);box('board',C,'wood_bowl',2.655,2.675,27.42,27.72,.905,1.32,bev=.006,grain='z');put([lathe('pot','stoneware_dark',[(0,0),(.05,0),(.055,.01),(.055,.13),(.048,.135),(.045,.02),(0,.015)],40)],2.80,27.52,.90)
    # island: 40 mm mitred waterfall
    a,b,c,d=4.02,5.06,26.35,29.10;solid('island_stone',C,[(a,b,c,d,.86,.90),(a,b,c,c+.04,0,.90),(a,b,d-.04,d,0,.90)],[(4.30,4.72,28.05,28.62,.85,1)],['calacatta'],bev=.0025,seg=2)
    box('island_body',C,'oak_dark',a+.022,b-.32,c+.045,d-.045,.08,.855,bev=0);box('island_plinth',C,'alu_dark',a+.06,b-.36,c+.045,d-.045,0,.08,bev=0)
    fronts('island_W',[c+.045+(d-c-.09)*i/4 for i in range(5)],.08,.835,a+.022+.0);fronts('island_E',[c+.045+(d-c-.09)*i/5 for i in range(6)],.02,.855,b-.30)
    solid('sink',C,[(4.29,4.73,28.04,28.63,.66,.862)],[(4.305,4.715,28.055,28.615,.672,1)],['brass_dark'],bev=.006)
    tp=[(4.20,28.34,.90),(4.20,28.34,1.22)]+[(4.20+.11-.11*math.cos(t),28.34,1.22+.11*math.sin(t)) for t in np.linspace(.2,math.pi,14)]+[(4.42,28.34,1.15)];tube('tap','brass_dark',tp,.0125,res=8);put([lathe('tap_base','brass_dark',[(0,0),(.028,0),(.028,.012),(.018,.016),(.018,.05),(0,.05)],32,sub=0)],4.20,28.34,.90);tube('tap_lever','brass_dark',[(4.20,28.36,.98),(4.20,28.43,1.0)],.006)
    s=stool();put(s,5.42,28.55,0,90+4)
    for y,r in((27.72,-3),(26.90,3)):
        k=clone(s);
        for o in k:o.matrix_basis=T(5.42,y,0,r)@T(-5.42,-28.55,0)@o.matrix_basis
    vase('stoneware',V1,4.62,26.95,.90,s=1.25);branches(4.62,26.95,1.24,.78,120,'searsia_lucida_f_LOD0');bowl('stoneware_dark',.19,.075,4.50,27.52,.90);[ast('food_pomegranate_01','food_pomegranate_01',4.50+.07*math.cos(i*2.1+.4),27.52+.07*math.sin(i*2.1+.4),.925,i*77,ry=20*i,s=.95) for i in range(3)]
    books(4.72,28.86,.90,85,[(.24,.31,.03,'cloth_sand'),(.21,.27,.024,'cloth_rust')])
def halo(cx,cy,cz,w,d,rz,tilt,ph):
    n=160;P=[]
    for i in range(n):
        a=2*math.pi*i/n;r=1+.16*math.cos(3*a+ph);P.append((w/2*r*math.cos(a),d/2*r*math.sin(a),.05*math.sin(2*a+ph)))
    M=T(cx,cy,cz,rz,rx=tilt);P=[tuple(M@mathutils.Vector(p)) for p in P]
    sweep('halo_body','brass',P,[(-.011,-.026),(.011,-.026),(.011,.026),(-.011,.026)]);sweep('halo_led','halo_glow',P,[(-.0145,-.021),(-.0115,-.021),(-.0115,.021),(-.0145,.021)]);sweep('halo_led2','halo_glow',P,[(-.008,-.029),(.008,-.029),(.008,-.0265),(-.008,-.0265)])
    for k in(8,62,115):tube('halo_wire','brass_dark',[P[k],(cx+(P[k][0]-cx)*.12,cy+(P[k][1]-cy)*.12,GC-.02)],.0012,res=2)
    put([lathe('halo_rose','brass',[(0,-.03),(.085,-.03),(.09,-.026),(.09,0)],48,sub=0)],cx,cy,GC-.002);glow('halo',cx,cy,cz-.02,20,.22)
def dining():
    cx,cy=7.02,27.75;rug('rug_dining','rug_flat',5.98,8.06,25.95,29.6,0,.010)
    poly('table_top','grey_marble',[(x+cx,y+cy) for x,y in rrect(1.08,2.75,.50,20)],.715,.755,bev=.010,seg=4)
    for y in(-.72,.72):
        n=112;put([poly('table_leg','grey_marble',[((.245+.009*abs(math.sin(14*2*math.pi*i/n*1.)))*math.cos(2*math.pi*i/n),(.245+.009*abs(math.sin(14*2*math.pi*i/n)))*math.sin(2*math.pi*i/n)) for i in range(n)],.010,.715,bev=0)],cx,cy+y)
    c=dining_chair();put(c,6.18,cy-1.02,0,-88)
    def ch(x,y,r):
        for o in clone(c):o.matrix_basis=T(x,y,0,r)@T(6.18,cy-1.02,0,-88).inverted()@o.matrix_basis
    for i,y in enumerate((-.34,.34,1.02)):ch(6.18+g.normal()*.02,cy+y,-90+g.normal()*4)
    for i,y in enumerate((-1.02,-.34,.34,1.02)):ch(7.86+g.normal()*.02,cy+y,90+g.normal()*4)
    halo(cx-.06,cy-.62,2.12,.92,.78,18,5,.4);halo(cx+.10,cy+.55,1.96,1.10,.86,-24,-6,2.2)
    for s in(-1,1):
        for y in(-1.02,-.34,.34,1.02):
            X=cx+s*.33;put([lathe('plate','stoneware',[(0,0),(.09,0),(.135,.014),(.137,.017),(.09,.006),(0,.006)],56)],X,cy+y,.755);put([lathe('plate2','ceramic_white',[(0,0),(.065,0),(.098,.014),(.1,.016),(.065,.006),(0,.006)],48)],X,cy+y,.764)
            tube('napkin_ring','brass',[(X+.0+.018*math.cos(t),cy+y-.17,.773+.018*math.sin(t)) for t in np.linspace(0,6.28,20)],.003,closed=True,res=3) if 0 else None
            put([lathe('glass','clear_glass',[(0,0),(.028,0),(.031,.01),(.036,.095),(.0345,.095),(.029,.012),(0,.008)],32)],X-s*.13,cy+y+.17,.755)
    vase('stoneware_dark',V3,cx,cy,.755,s=1.0);branches(cx,cy,1.04,.85,10,'searsia_lucida_e_LOD0');bowl('wood_bowl',.15,.06,cx+.02,cy-.62,.755);[put([lathe('candle','candle',[(0,0),(.022,0),(.022,.002),(.0215,h),(.012,h+.002),(0,h-.004)],24,sub=0)],cx-.05+.09*i,cy+.62+.03*i,.755) for i,h in enumerate((.17,.11))]
    for a,b,s,m,yy in((4.42,5.02,21,'drape',30.02),(8.52,9.10,22,'drape',30.02),(5.0,5.95,23,'sheer',30.06),(7.75,8.55,24,'sheer',30.06)):curtain('curtain_D%d'%s,m,a,b,yy,.012,3.32,seed=s,amp=.05)
def bed(w=2.0,duv='duvet_linen',full=True):
    """origin: head centre on the wall, bed runs +Y"""
    O=[box('bed_base',C,'linen_oat',-w/2-.03,w/2+.03,.10,2.24,.10,.36,bev=.04,seg=5),box('bed_plinth',C,'smoked_oak',-w/2+.1,w/2-.1,.2,2.1,.0,.10,bev=.004),box('mattress',C,'cotton_white',-w/2+.03,w/2-.03,.13,2.20,.36,.60,bev=.06,seg=5)]
    d=soft('duvet',duv,0,1.28,-.012);d.scale=(w/2.0,1,1);O.append(d);t=soft('throw_bed','wool_throw',0,1.86,.018,3);t.scale=(w/1.93,.85,1.0);O.append(t)
    for x in(-.5,.5):
        O+=[soft('pillow_euro','linen_oat',x,.27,.86,0,rx=74),soft('pillow_bed','cotton_white',x,.47,.79,g.normal()*3,rx=52),soft('pillow_bed','linen_sand',x*.96,.66,.745,g.normal()*4,rx=38)]
    O.append(soft('bolster','rust_linen',.04,.84,.735,2,rx=20,s=.95));return O
def master():
    z=FF+.012;x,y=4.86,25.875
    put(bed(),x,y+.10,z)
    # headboard: full-width channelled linen, travertine ledge
    n=16;X0,X1=2.95,6.77;w=(X1-X0)/n;boxes('headboard',C,'linen_sand',[(X0+i*w+.003,X0+(i+1)*w-.003,y+.02,y+.105,z+.16,z+1.22) for i in range(n)],bev=.032,seg=5);box('headboard_back',C,'smoked_oak',X0-.02,X1+.02,y,y+.03,z+.12,z+1.25,bev=.003)
    for sx in(-1,1):
        cx=x+sx*1.36;box('night_%d'%sx,C,'oak',cx-.27,cx+.27,y+.115,y+.53,z+.24,z+.48,bev=.004,grain='x');box('night_top',C,'travertine',cx-.28,cx+.28,y+.108,y+.54,z+.48,z+.505,bev=.004);boxes('night_gap',C,'gap',[(cx-.27,cx+.27,y+.5295,y+.5315,z+.359,z+.362)],bev=0)
        # sculptural pendant: stacked stone + opal globe
        px,py=cx,y+.36;tube('bp_cord','brass_dark',[(px,py,z+1.42),(px,py,FC+.02)],.0025);put([lathe('bp_cap','travertine',[(0,.12),(.022,.12),(.045,.10),(.06,.045),(.058,.0),(0,0)],48)],px,py,z+1.33);put([lathe('bp_globe','opal_glow',[(0,-.105),(.045,-.098),(.085,-.06),(.098,0),(.085,.05),(.05,.072),(0,.074)],48)],px,py,z+1.27);glow('bed_pend',px,py,z+1.24,9,.09)
    books(x-1.44,y+.33,z+.505,8,[(.17,.24,.028,'cloth_rust'),(.15,.22,.022,'cloth_ivory')]);bowl('stoneware',.05,.035,x-1.28,y+.30,z+.505);vase('stoneware',V2,x+1.44,y+.30,z+.505,s=.6);put([lathe('carafe','clear_glass',[(0,0),(.035,0),(.04,.02),(.04,.10),(.018,.14),(.022,.17),(.02,.17),(.015,.14),(.036,.10),(0,.01)],36)],x+1.27,y+.33,z+.505)
    rug('rug_master','rug_wool',3.05,8.15,26.75,29.45,z)
    # bench
    b=[soft('ottoman','boucle',x+dx,28.52,z+.17) for dx in(-.42,.42)]
    for o in b:o.scale=(.86,.50,.62)
    box('bench_frame',C,'smoked_oak',x-.80,x+.80,28.30,28.74,z+.13,z+.175,bev=.005);boxes('bench_leg',C,'smoked_oak',[(x+a-.03,x+a+.03,c-.03,c+.03,z,z+.13) for a in(-.72,.72) for c in(28.34,28.70)],bev=.004)
    # floating marble console on the east wall
    box('console',C,'calacatta',8.72,9.175,26.15,29.75,z+.42,z+.60,bev=.003);boxes('console_gap',C,'gap',[(8.717,8.7205,26.35+i*.85,26.35+i*.85+.003,z+.425,z+.575) for i in(1,2,3)],bev=0)
    vase('stoneware',V3,8.95,26.80,z+.60,s=1.1);branches(8.95,26.80,z+.92,.75,200);vase('stoneware_dark',V2,8.98,27.15,z+.60,s=.9);books(8.95,28.15,z+.60,88,[(.25,.33,.032,'cloth_sand'),(.23,.30,.028,'cloth_ivory'),(.20,.26,.022,'cloth_rust')]);bowl('stoneware_dark',.07,.045,8.95,28.15,z+.682);bowl('stoneware',.16,.08,8.95,28.85,z+.60);art(9.178,28.05,z+1.62,1.75,1.05,'x',-1)
    lounge(3.22,28.95,z,48);poly('side_m','travertine',[(a+2.74,c+28.12) for a,c in blob(.38,.38,2,48)],z,z+.46,bev=.02,seg=4);vase('stoneware',V1,2.74,28.12,z+.46,s=.62);art(2.312,27.55,z+1.62,.95,1.25,'x',1)
    planter(8.72,30.0-.35,z,.0001,.0001) if 0 else None
    planter(8.72,25.0,z,.0001,.0001) if 0 else None
    planter(2.80,29.72,z,.23,.40);ast('pachira_aquatica_01',['pachira_aquatica_01_leaves_d','pachira_aquatica_01_bark_d'],2.80,29.72,z+.34,30,s=1.0)
    for a,b_,s,m,yy in((4.35,4.98,31,'drape',29.98),(8.58,9.12,32,'drape',29.98),(4.95,6.05,33,'sheer',30.03),(7.45,8.6,34,'sheer',30.03)):curtain('curtain_M%d'%s,m,a,b_,yy,z,FC-.02,seed=s,amp=.05)
def others():
    """remaining rooms: furnished to plan so the dollhouse reads as a complete home"""
    z=FF+.012
    # formal living + dining, guest, maid
    rug('rug_formal','rug_wool',12.6,17.2,6.5,10.2,0);put(sofa_run(3.7,4),17.85,10.85,0,180);put(sofa_run(2.3,2,arm=(0,1)),17.85,9.8 if 0 else 9.75,0,-90-0) if 0 else put(sofa_run(2.3,2,arm=(1,0)),17.88,7.4,0,90)
    poly('ft1','travertine',[(x+14.9,y+8.35) for x,y in blob(1.2,1.0,2.4)],0,.36,bev=.03,seg=4);lounge(13.6,7.1,0,-30);lounge(14.9,6.75,0,5);vase('stoneware',V1,14.9,8.35,.36)
    rug('rug_fd','rug_flat',13.6,17.3,13.3,16.4,0,.01);poly('fd_top','grey_marble',[(x+15.45,y+14.85) for x,y in rrect(2.7,1.1,.5,16)],.715,.755,bev=.01);[box('fd_leg',C,'grey_marble',15.45+s*.7-.2,15.45+s*.7+.2,14.65,15.05,0,.715,bev=.02) for s in(-1,1)]
    c=[o for o in dining_chair()];put(c,14.4,14.05,0,0);[clone(c,dx,0,0) for dx in(.7,1.4,2.1)]
    for dx in(0,.7,1.4,2.1):
        for o in clone(c):o.matrix_basis=T(14.4+dx,15.65,0,180)@T(14.4,14.05,0).inverted()@o.matrix_basis
    b=bed();put(b,17.98,19.3,0,90)
    def bd(*a):
        for o in clone(b):o.matrix_basis=T(*a)@T(17.98,19.3,0,90).inverted()@o.matrix_basis
    bd(2.33,12.4,z,-90);bd(18.27,18.95,z,90);bd(15.4,9.78,z,180);rug('r1','rug_wool',2.6,5.6,11.0,14.0,z);rug('r2','rug_wool',14.6,17.8,17.4,20.5,z);rug('r3','rug_wool',13.6,17.2,6.6,9.2,z);rug('r0','rug_wool',14.4,17.6,17.7,20.9,0)
    [box('mbed',C,'linen_oat',x,x+.95,12.5,14.5,.1,.5,bev=.06,seg=4) for x in(4.1,6.2)]
    # office lounge, retreat bench, wet kitchen, wardrobes, bathrooms
    rug('rug_of','rug_flat',13.6,17.4,12.7,15.4,z);put(sofa_run(3.0,3),17.7,15.85,z,180);poly('oft','travertine',[(x+15.7,y+14.0) for x,y in blob(1.1,.7,3)],z,z+.34,bev=.02);lounge(13.7,14.3,z,-90);box('ofc',C,'oak',13.4,17.0,12.38,12.78,z+.2,z+.55,bev=.004)
    boxes('wetk',C,'oak',[(7.0,7.53,22.7,24.88,0,.86),(3.9,6.95,24.3,24.88,0,.86),(3.75,6.8,22.07,22.65,0,.86)],bev=.004,grain='z');boxes('wetk_top',C,'calacatta',[(6.98,7.535,22.7,24.88,.86,.90),(3.88,6.98,24.28,24.88,.86,.90),(3.73,6.8,22.07,22.67,.86,.90)],bev=.003)
    boxes('ward',C,'oak',[(8.55,9.17,22.1,25.7,z,z+2.6),(5.79,6.40,24.32,25.7,z,z+2.6),(6.40,7.21,25.1,25.7,z,z+2.6),(5.0,7.5,16.1,16.74,z,z+2.6),(11.65,12.2,16.2,18.5,z,z+2.6),(11.65,12.2,10.0,12.2,z,z+2.6),(3.4,5.1,16.05,16.6,0,2.4) ],bev=.004,grain='z')
    boxes('vanity',C,'travertine',[(3.4,5.7,22.08,22.6,z+.5,z+.8),(3.8,4.9,18.4,18.98,z+.5,z+.8),(11.65,12.15,19.0,20.3,z+.5,z+.8),(14.4,15.6,11.6,12.2,z+.5,z+.8),(13.2,15.4,11.12,11.65,.5,.8)],bev=.01)
    put([lathe('tub','ceramic_white',[(0,.08),(.30,.08),(.34,.55),(.37,.56),(.38,.54),(.33,.02),(0,0)],48,sy=2.2)],2.85,23.6,z);planter(8.1,15.6,0,.24,.42);olive(8.1,15.6,.36,.5,20);put([box('hall_console',C,'travertine',-.18,.18,-.7,.7,0,.78,bev=.02,seg=4)],7.95,13.8)
    curtain('fc1','drape',11.75,12.2,6.15,.012,3.2,seed=41);curtain('fc2','drape',14.6,15.15,6.15,.012,3.2,seed=42)
    boxes('drv',C,'linen_oat',[(.35,1.3,3.2,5.1,.1,.5)],bev=.05)
# ------------------------------------------------------------------ landscape
E_='COL_EXTERIOR_POD'
def palm_mesh(seed,h,s):
    sys.path.insert(0,os.path.join(HERE,'..','scripts'))
    from lib import Model
    from build_garden import palm
    M=Model();palm(M,0,0,h,s,seed,0,54);O=[]
    for k,a in M.m.items():
        V=np.concatenate(a.V);UV=np.concatenate(a.UV);F=[tuple(f) for q in a.Q for f in q]+[tuple(f) for q in a.T for f in q];o=mesh_obj(f'palm{seed}_{k}',E_,V,F,'palm_bark' if k=='trunk' else 'palm_leaf',bev=0,origin=(0,0,0),uv=[tuple(UV[v]) for f in F for v in f]);o.data.shade_smooth();O.append(o)
    return O
PAVED=[(1.30,17.35,30.55,33.10),(14.06,17.35,24.,30.55),(9.36,17.35,21.45,24.),(9.36,14.06,24.,24.86),(3.25,9.3,.02,12.),(9.32,11.25,.02,12.05)]+[(1.,1.9,8.4+i*1.08,9.3+i*1.08) for i in range(20)]+[(18.75,19.65,1.2+i*1.08,2.1+i*1.08) for i in range(23)]
HOUSE=[(2.3,14.02,24.89,30.51),(2.3,7.72,12.08,24.89),(7.6,11.4,12.1,17.2),(7.6,9.36,17.,24.95),(11.29,18.3,5.68,21.39),(0.,3.24,0.,7.68),(17.49,21.71,27.34,35.59)]
#      centre x,y  size x,y  tall share   (planted drifts, flush in the lawn)
DRIFT=[(.62,28.2,.85,4.2,.45),(.55,19.6,.8,5.4,.35),(.6,11.6,.8,3.8,.3),(20.9,23.6,2.3,4.6,.8),(20.8,14.6,2.2,5.6,.7),(20.9,5.6,2.2,5.2,.6),(13.6,36.55,3.8,1.35,.30),(10.25,19.4,1.4,3.7,.55),(15.0,3.3,4.8,1.3,.35),(19.6,26.55,3.4,.75,.6),(22.3,31.6,.7,5.2,.25)]
def garden():
    """palms, trees and planted drifts growing straight out of the lawn"""
    palms=[palm_mesh(1,4.6,1.05),palm_mesh(2,5.4,1.12),palm_mesh(3,3.7,.95)];spots=[(.75,29.4,2),(20.7,24.6,1),(20.4,15.2,0),(20.6,6.4,1),(21.6,36.75,0)]
    r_=np.random.default_rng(21);far=[(12+R*math.cos(a),17+R*math.sin(a),int(r_.integers(3))) for a,R in zip(np.linspace(0,6.283,46,endpoint=False)+r_.normal(size=46)*.05,76+r_.random(46)*50)]
    used=set()
    for i,(x,y,k) in enumerate(spots+far):
        if k not in used:used.add(k);base=palms[k];put(base,x,y,-.05,i*70);ref=T(x,y,-.05,i*70);palms[k]=(base,ref)
        else:
            b,ref=palms[k];z=-.05
            for o in clone(b):o.matrix_basis=T(x,y,z,i*70,s=(.92+.2*g.random())*(1.25 if i>=len(spots) else 1))@ref.inverted()@o.matrix_basis;o.name=('park_' if i>=len(spots) else '')+o.name
    ex=dict(col=E_);SL='searsia_lucida';D='didelta_spinosa';R='wild_rooibos_bush'
    def mix(x,y,tall=False,q=1.):
        k=g.random();r=g.random()*360;z=-.03
        if tall and k<.55:ast(SL,f"searsia_lucida_{'cde'[int(g.random()*3)]}_LOD1",x,y,z,r,s=q*(.65+.25*g.random()),**ex)
        elif k<.10:ast(D,'didelta_spinosa_small_LOD1',x,y,z,r,s=q*(.55+.25*g.random()),**ex)
        elif k<.40:ast(R,f"wild_rooibos_bush_{'abc'[int(g.random()*3)]}_LOD1",x,y,z,r,s=q*(1.1+.5*g.random()),**ex)
        elif k<.72:ast(SL,f"searsia_lucida_{'fg'[int(g.random()*2)]}_LOD0",x,y,z,r,s=q*(.8+.3*g.random()),**ex)
        else:ast('grass_medium_01',f"grass_medium_01_tall_{'abc'[int(g.random()*3)]}_LOD0",x,y,z,r,s=q*(1.5+.5*g.random()),**ex)
    for n,(cx,cy,w,d,t) in enumerate(DRIFT):
        poly('bed_mulch','mulch',[(cx+a,cy+b) for a,b in blob(w+.12,d+.12,2.6,90,.05,n)],-.05,-.012,bev=0,col=E_);P=[]
        for _ in range(4000):
            a,b=g.random()*2-1,g.random()*2-1
            if abs(a)**2.6+abs(b)**2.6>.92:continue
            x,y=cx+a*w/2,cy+b*d/2
            if any(x0-.22<x<x1+.22 and y0-.22<y<y1+.22 for x0,x1,y0,y1 in HOUSE+PAVED) or any((x-u)**2+(y-v)**2<.105 for u,v in P):continue
            P.append((x,y));mix(x,y,g.random()<t*(1-.6*max(abs(a),abs(b))),1.55)
    for (x,y,s,r) in ((15.6,36.4,.22,100),(20.9,21.6,.36,10),(10.5,17.9,.25,140),(12.6,3.2,.24,60)):ast('namaqualand_boulder_02','namaqualand_boulder_02_LOD1',x,y,-.10,r,s=s,**ex)
    olive(10.5,20.4,-.05,.85,40,E_);olive(13.4,36.6,-.05,.95,130,E_)
    outdoor()
    ast('island_tree_02',['island_tree_02_LOD1'],20.7,21.9,-.05,60,s=.95,**ex);ast('island_tree_02',['island_tree_02_LOD1'],20.7,11.4,-.05,200,s=.9,**ex)
    # terrace: raw-stone planters and a low outdoor lounge
    for x,y,r,h,s,rz in ((3.0,31.35,.36,.62,.82,30),(14.75,29.75,.34,.60,.62,200)):planter(x,y,-.012,r,h,col=E_);prune(olive(x,y,h-.09,s,rz,E_),(lambda p:p[:,1]<30.62) if x<10 else (lambda p:p[:,0]<14.10))
    for x,y in ((3.75,31.30),(15.35,29.95)):
        planter(x,y,-.012,.24,.36,col=E_);ast(R,'wild_rooibos_bush_a_LOD1',x,y,.27,60,s=.9,**ex)
    n0=len(bpy.data.objects);O=teak_sofa(2.3);L1=lounge(0,0,0,0)
    put(O,5.0,31.05-.35 if 0 else 30.95,-.012,0);put(L1,8.0,32.1,-.012,-235 if 0 else 140)
    poly('out_table','travertine',[(a+6.35,b+32.45) for a,b in blob(1.0,.8,2.4)],-.012,.30,bev=.025,seg=4,col=E_);bowl('stoneware_dark',.14,.07,6.35,32.45,.30)
    for o in O+L1:
        for u in list(o.users_collection):u.objects.unlink(o)
        link(o,E_)
    # pod interior
    k=[*sofa_run(2.4,2)];put(k,21.45,32.0,.06,90);k+=lounge(18.7,33.9,.06,-120);k.append(poly('pod_t','travertine',[(a+19.6,b+33.1) for a,b in blob(.9,.8)],.06,.36,bev=.02));k.append(rug('pod_rug','rug_wool',18.3,21.0,31.6,34.7,.052))
    for o in k:
        for u in list(o.users_collection):u.objects.unlink(o)
        link(o,E_)
    curtain('pod_curtain','sheer',30.2,31.2,17.95,.07,2.75,ax='y',seed=51,col=E_);glow('pod',19.6,32.4,2.3,40,.3);bpy.data.objects['L_pod'].users_collection[0].objects.unlink(bpy.data.objects['L_pod']);link(bpy.data.objects['L_pod'],E_)
    lawn()
def outdoor():
    n0=set(bpy.data.objects);cx,cy=13.6,23.0;poly('od_top','travertine',[(x+cx,y+cy) for x,y in rrect(2.5,1.05,.45,16)],.70,.75,bev=.012,col=E_);[poly('od_leg','travertine',[(x+cx+s*.65,y+cy) for x,y in blob(.42,.42,2,40)],-.012,.70,bev=.01,col=E_) for s in(-1,1)]
    rug('od_rug','rug_flat',cx-1.9,cx+1.9,cy-1.5,cy+1.5,-.012,.01);c=dining_chair('outdoor_linen');put(c,cx-.75,cy-.72,-.0,0)
    for dx,s in((.75,-1),(1.5,-1),(0,1),(.75,1),(1.5,1)):
        for o in clone(c):o.matrix_basis=T(cx-.75+dx,cy+s*.72,0,0 if s<0 else 180)@T(cx-.75,cy-.72,0).inverted()@o.matrix_basis
    bowl('stoneware_dark',.17,.08,cx,cy,.75)
    for x,y,r,h,k,rz in((11.9,24.35,.36,.62,.9,80),(16.6,23.4,.36,.62,.85,190),(16.5,28.6,.34,.6,.8,20),(16.7,26.2,.3,.5,.7,300)):planter(x,y,-.012,r,h,col=E_);prune(olive(x,y,h-.09,k,rz,E_),(lambda p:p[:,1]>24.80) if x<12 else (lambda p:p[:,0]<14.10))
    for o in set(bpy.data.objects)-n0:
        for u in list(o.users_collection):u.objects.unlink(o)
        link(o,E_)
def lawn():
    """dense turf: curved blades in instanced patches, 1 m around the villa (cut exactly to paving, walls and beds), 4 m beyond"""
    r=np.random.default_rng(5)
    def blades(S,n,keep=None,ox=0,oy=0):
        X=r.random((n,2))*S
        if keep is not None:X=X[keep(X[:,0]+ox,X[:,1]+oy)];n=len(X)
        a=r.random(n)*6.283;h=.026+.020*r.random(n);w=.0022+.001*r.random(n);b=(.012+.02*r.random(n));V=np.zeros((n,5,3),np.float32);c,s=np.cos(a),np.sin(a);d=r.random(n)*6.283
        for i,(t,ww) in enumerate(((0,1),(0,-1),(.6,.7),(.6,-.7),(1,0))):V[:,i,0]=X[:,0]+ww*w*c+b*t*t*np.cos(d);V[:,i,1]=X[:,1]+ww*w*s+b*t*t*np.sin(d);V[:,i,2]=h*t
        me=bpy.data.meshes.new('turf');k=np.arange(n)[:,None]*5;L_=np.concatenate([k+np.array([0,1,3,2]),k+np.array([2,3,4])],1).ravel().astype(np.int32);me.vertices.add(5*n);me.vertices.foreach_set('co',V.ravel());me.loops.add(7*n);me.loops.foreach_set('vertex_index',L_);me.polygons.add(2*n);me.polygons.foreach_set('loop_start',(np.arange(n)[:,None]*7+np.array([0,4])).ravel().astype(np.int32));me.update(calc_edges=True)
        uv=np.stack([np.repeat(r.random(n),7),np.tile([0,0,.6,.6,.6,.6,1],n)],1).astype(np.float32);me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.ravel());me.shade_smooth();me.materials.append(mat('turf'));return me
    def add(me,x,y,S,z=-.020,rot=True):
        o=bpy.data.objects.new('turf',me);link(o,E_);q=int(r.integers(4)) if rot else 0;o.matrix_basis=T(x+S/2,y+S/2,z,90*q)@Mx.Translation((-S/2,-S/2,0));return o
    B=[(cx,cy,(w+.06)/2,(d+.06)/2) for cx,cy,w,d,_ in DRIFT];Q=PAVED+HOUSE
    def ok(x,y):
        k=np.ones(len(x),bool)
        for x0,x1,y0,y1 in Q:k&=~((x>x0-.012)&(x<x1+.012)&(y>y0-.012)&(y<y1+.012))
        for cx,cy,a,b in B:k&=(np.abs((x-cx)/a)**2.6+np.abs((y-cy)/b)**2.6)>1
        return k
    N=5600;one=[blades(1,N) for _ in range(3)];four=[blades(4,N*16) for _ in range(2)];eight=[blades(8,N*64)];c=[0,0,0];gx,gy=np.meshgrid(np.linspace(0,1,21),np.linspace(0,1,21))
    X0,X1,Y0,Y1=-8,32,-8,48
    for x in range(X0,X1):
        for y in range(Y0,Y1):
            k=ok(gx.ravel()+x,gy.ravel()+y)
            if k.all():add(one[int(r.integers(3))],x,y,1);c[0]+=1
            elif k.any():
                me=blades(1,N,ok,x,y)
                if len(me.vertices):add(me,x,y,1,rot=False);c[1]+=1
    for x in range(-64,88,4):
        for y in range(-56,88,4):
            if X0<=x<X1 and Y0<=y<Y1:continue
            add(four[int(r.integers(2))],x,y,4);c[2]+=1
    for x in range(-160,184,8):
        for y in range(-152,188,8):
            if -64<=x<88 and -56<=y<88 or math.hypot(x+4-12,y+4-17)>165:continue
            add(eight[0],x,y,8);c[2]+=1
    print('turf patches whole/cut/far',c)
def context():
    """one flat lawn to the horizon, closed by a distant belt of trees: no neighbours, road or edges"""
    c=E_;r=np.random.default_rng(9);box('ground_far',c,'lawn',-600,600,-600,600,-.5,-.020,bev=0)
    n=560
    for i in range(n):
        a=6.283*i/n+r.normal()*.02;R=72+70*r.random()**1.4;x,y=12+R*math.cos(a),17+R*math.sin(a);k=r.random()
        O=ast('searsia_burchellii','searsia_burchellii_small_LOD2',x,y,-.1,r.random()*360,s=2.4+1.8*r.random(),col=c) if k<.45 else ast('island_tree_02',['island_tree_02_LOD1'],x,y,-.1,r.random()*360,s=1.7+1.1*r.random(),col=c)
        for o in O:o.name='park_'+o.name
def lights():
    spot_row([(3.75,29.5),(3.75,27.9),(3.75,26.2),(5.5,25.8),(5.5,29.6),(8.6,25.8),(8.6,29.6)],GC,'kit');spot_row([(10.3,26.0),(12.9,26.0),(10.3,29.4),(12.9,29.4)],FC+.02,'liv');spot_row([(3.0,26.6),(6.9,26.6),(3.0,29.4),(6.2,29.4),(8.4,27.4),(8.4,29.2)],FC+.02,'mas')
def qa():
    bad=[o.name for o in bpy.data.objects if any(w in o.name.lower() for w in('water','pool','sea_'))];bad+=[m.name for m in bpy.data.materials if any(w in m.name.lower() for w in('water','pool'))];assert not bad,bad
if __name__=='__main__':
    import time;t=time.time();load('shell.blend')
    for f in(living,kitchen,dining,master,others,lights,garden,context):f();print(f.__name__,len(bpy.data.objects),'%.0fs'%(time.time()-t),flush=True)
    qa()
    for x in list(bpy.data.objects):
        if x.type=='MESH' and not x.users_collection:pass
    print('materials',sorted(m.name for m in bpy.data.materials));save('villa.blend')
