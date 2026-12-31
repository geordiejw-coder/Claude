"""Interior styling + landscape. Layout follows the Aldar plan; the furniture itself is our own coastal-Mediterranean direction.
 python furnish.py  (blend/shell.blend -> blend/villa.blend)"""
from kit import *
LV,KI,DI,MA,OT=LY.LIVING,LY.KITCHEN,LY.DINING,LY.MASTER,LY.OTHER_ROOMS;TZ=LY.TERRACE_Z
def curtains(rows,z0,z1,amp):
    for n,m,a,b,y,s in rows:curtain(n,m,a,b,y,z0,z1,seed=s,amp=amp)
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
    put(sofa_run(2.55,2,arm=(0,1),pil=P),*LV['sofa_east'])
    put(sofa_run(3.02,3,arm=(1,0),pil=[(.60,.43,.56,-9,-14,'pillow_50','boucle_dark'),(1.95,.44,.56,7,-15,'pillow_60','linen_oat')]),*LV['sofa_south'])
    soft('throw_arm','wool_throw',*LV['throw'],s=1.)
    rug('rug_living','rug_wool',*LV['rug'],0)
    tr='travertine';ax,ay=LV['coffee'];sx,sy=LV['coffee_small'];bx,by=LV['books'];vx,vy=LV['vase'];poly('coffee_big',tr,[(x+ax,y+ay) for x,y in blob(1.25,1.05,2.4,96,.03,2)],.30,.375,bev=.022,seg=5);[poly('coffee_leg',tr,[(x+cx,y+cy) for x,y in blob(.34,.30,2.2,48)],.016,.30,bev=.01) for cx,cy in LV['coffee_legs']]
    poly('coffee_small',tr,[(x+sx,y+sy) for x,y in blob(.62,.58,2.2,72,.03,5)],.016,.27,bev=.03,seg=5)
    h=books(bx,by,.375,12,[(.25,.33,.032,'cloth_sand'),(.23,.30,.026,'cloth_rust'),(.20,.26,.022,'cloth_ivory')]);bowl('stoneware_dark',.075,.05,bx,by,h)
    bowl('stoneware',.17,.085,*LV['bowl'],.375);vase('stoneware',V1,vx,vy,.375);branches(vx,vy,.62,.62,40)
    vase('stoneware_dark',V2,sx,sy,.27,s=.6)
    lounge(*LV['armchair'])
    tx,ty=LV['tree'];kx,ky=LV['lamp_keep_clear'];planter(tx,ty,0,.27,.46);prune(trim(olive(tx,ty,.40,.60,150),*LV['tree_limit']),lambda p:(np.hypot(p[:,0]-kx,p[:,1]-ky)<.34)&(p[:,2]>1.2)&(p[:,2]<2.3))
    x,y=LV['lamp'];tube('lamp_stem','brass',[(x,y,.02),(x,y,1.50)],.009);lathe_(x,y);glow('floor_lamp',x,y,1.56,14)
    ex,ey=LV['side_table'];poly('side_table','travertine',[(a+ex,b+ey) for a,b in blob(.40,.40,2,48)],0,.44,bev=.02,seg=4);vase('stoneware_dark',V3,ex,ey,.44,s=.55)
    art(*LV['art'],1.60,1.15,'x',-1)
    curtains(LV['curtains_rear'],.012,3.22,.05);curtains(LV['curtains_court'],.012,3.22,.045)
    # suspended linen-paper pendant cluster in the void
    for x,y,z,r in LV['pendants']:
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
    x0,xf=KI['back_x'],KI['front_x'];o='oak'
    def fronts(name,Y,z0,z1,x,m=o,t=.019,gp=.003):return boxes(name,C,m,[(x-t,x,a+gp/2,b-gp/2,z0+gp/2,z1-gp/2) for a,b in zip(Y,Y[1:])],bev=.0015,grain='z')
    # tall units (integrated appliances) both ends
    for n,Y in KI['tall_units']:
        box('tall_carcass_'+n,C,'oak_dark',x0,xf-.021,Y[0],Y[-1],.10,2.72,bev=0);box('tall_plinth_'+n,C,'alu_dark',x0,xf-.06,Y[0],Y[-1],0,.10,bev=.001)
        fronts('tall_lo_'+n,Y,.10,1.02,xf);fronts('tall_hi_'+n,Y,1.02,2.72,xf);boxes('tall_pull_'+n,C,'brass',[(xf,xf+.018,b-.05,b-.038,.92,1.40) for b in Y[1:]],bev=.002)
    # base run, stone top, full-height backsplash, bronze-glass uppers, LED
    Y=KI['base_units'];box('base_carcass',C,'oak_dark',x0,xf-.021,Y[0],Y[-1],.10,.86,bev=0);box('base_plinth',C,'alu_dark',x0,xf-.06,Y[0],Y[-1],0,.10,bev=.001)
    fronts('base_lo',Y,.10,.48,xf);fronts('base_hi',Y,.48,.835,xf);box('counter',C,'calacatta',x0,xf+.012,Y[0]+.001,Y[-1]-.001,.86,.90,bev=.003);box('backsplash',C,'calacatta',x0,x0+.02,Y[0],Y[-1],.90,1.50,bev=.001)
    U=KI['wall_units'];ux=x0+KI['wall_unit_depth']
    boxes('upper_carcass',C,'oak',[(x0,ux-.022,U[0],U[-1],1.50,1.522),(x0,ux-.022,U[0],U[-1],2.698,2.72)]+[(x0,ux-.022,y-.009 if 0<i<4 else (y if i==0 else y-.018),y+.009 if 0<i<4 else (y+.018 if i==0 else y),1.522,2.698) for i,y in enumerate(U)]+[(x0,x0+.012,U[0],U[-1],1.522,2.698)],bev=.001,grain='z')
    boxes('upper_shelf',C,'glass_shelf',[(x0+.014,ux-.03,U[i]+.02,U[i+1]-.02,z,z+.008) for i in range(4) for z in(1.90,2.30)],bev=0)
    fr=[]
    for a,b in zip(U,U[1:]):a+=.0015;b-=.0015;fr+=[(ux-.02,ux,a,a+.045,1.502,2.718),(ux-.02,ux,b-.045,b,1.502,2.718),(ux-.02,ux,a+.045,b-.045,1.502,1.547),(ux-.02,ux,a+.045,b-.045,2.673,2.718)]
    boxes('upper_frames',C,'oak',fr,bev=.0015,grain='z');boxes('upper_glass',C,'glass_bronze',[(ux-.012,ux-.008,a+.046,b-.046,1.547,2.673) for a,b in zip(U,U[1:])],bev=0)
    boxes('led_under',C,'led',[(x0+.30,x0+.312,U[0]+.03,U[-1]-.03,1.494,1.4995)],bev=0);boxes('led_in',C,'led',[(ux-.05,ux-.04,U[i]+.03,U[i+1]-.03,z,z+.004) for i in range(4) for z in(2.69,)],bev=0)
    for z,e in((1.488,14.),(2.68,6.)):
        l=bpy.data.lights.new('led','AREA');l.shape='RECTANGLE';l.size=2.3;l.size_y=.02;l.energy=e;l.use_temperature=True;l.temperature=2850;q=bpy.data.objects.new('L_led',l);q.location=(x0+.27,KI['led_y'],z);q.rotation_euler=(0,0,math.pi/2);link(q,C)
    box('bulkhead','COL_SHELL_GF','plaster',x0,xf,*KI['bulkhead_y'],2.723,GC,bev=.003);boxes('bulk_gap',C,'gap',[(xf-.03,xf-.001,*KI['bulkhead_gap_y'],2.7205,2.7225)],bev=0)
    for (y,z,k) in KI['shelf_items']:
        m=('stoneware','ceramic_white','stoneware_dark','stoneware')[k]
        if k==3:
            for i in range(5):bowl(m,.085-.001*i,.04,x0+.17,y,z+.012*i)
        elif k==1:[put([lathe('cup',m,[(0,0),(.03,0),(.036,.02),(.038,.085),(.035,.085),(.032,.02),(0,.008)],32)],x0+.12+.09*(i%2),y-.12+.12*(i//2)*1.,z) for i in range(5)]
        elif k==2:vase(m,V3,x0+.17,y,z,s=.62)
        else:bowl(m,.12,.07,x0+.17,y-.06,z);bowl(m,.10,.06,x0+.17,y-.06,z+.022)
    box('hob',C,'black_glass',x0+.09,x0+.58,*KI['hob_y'],.90,.906,bev=.002)
    fx,fy=KI['fruit_bowl'];ast('wooden_bowl_01','wooden_bowl_01',fx,fy,.90,30);[ast('food_lime_01','food_lime_01',fx+.05*math.cos(i*2.1),fy+.05*math.sin(i*2.1),.925+.02*(i>3),i*50,ry=70,s=.9) for i in range(5)]
    vase('ceramic_white',V2,*KI['jug'],.90,s=.75);box('board',C,'wood_bowl',*KI['board'],.905,1.32,bev=.006,grain='z');put([lathe('pot','stoneware_dark',[(0,0),(.05,0),(.055,.01),(.055,.13),(.048,.135),(.045,.02),(0,.015)],40)],*KI['pot'],.90)
    # island: 40 mm mitred waterfall
    a,b,c,d=KI['island'];solid('island_stone',C,[(a,b,c,d,.86,.90),(a,b,c,c+.04,0,.90),(a,b,d-.04,d,0,.90)],[(*KI['sink_cut'],.85,1)],['calacatta'],bev=.0025,seg=2)
    box('island_body',C,'oak_dark',a+.022,b-.32,c+.045,d-.045,.08,.855,bev=0);box('island_plinth',C,'alu_dark',a+.06,b-.36,c+.045,d-.045,0,.08,bev=0)
    fronts('island_W',[c+.045+(d-c-.09)*i/4 for i in range(5)],.08,.835,a+.022+.0);fronts('island_E',[c+.045+(d-c-.09)*i/5 for i in range(6)],.02,.855,b-.30)
    solid('sink',C,[(*KI['sink'],.66,.862)],[(*KI['sink_bowl'],.672,1)],['brass_dark'],bev=.006)
    qx,qy=KI['tap'];tp=[(qx,qy,.90),(qx,qy,1.22)]+[(qx+.11-.11*math.cos(t),qy,1.22+.11*math.sin(t)) for t in np.linspace(.2,math.pi,14)]+[(qx+.22,qy,1.15)];tube('tap','brass_dark',tp,.0125,res=8);put([lathe('tap_base','brass_dark',[(0,0),(.028,0),(.028,.012),(.018,.016),(.018,.05),(0,.05)],32,sub=0)],qx,qy,.90);tube('tap_lever','brass_dark',[(qx,qy+.02,.98),(qx,qy+.09,1.0)],.006)
    s=stool();zx,zy=KI['stool'][:2];put(s,*KI['stool'])
    for y,r in KI['stools_more']:
        k=clone(s);
        for o in k:o.matrix_basis=T(zx,y,0,r)@T(-zx,-zy,0)@o.matrix_basis
    ix,iy=KI['island_vase'];jx,jy=KI['island_bowl'];vase('stoneware',V1,ix,iy,.90,s=1.25);branches(ix,iy,1.24,.78,120,'searsia_lucida_f_LOD0');bowl('stoneware_dark',.19,.075,jx,jy,.90);[ast('food_pomegranate_01','food_pomegranate_01',jx+.07*math.cos(i*2.1+.4),jy+.07*math.sin(i*2.1+.4),.925,i*77,ry=20*i,s=.95) for i in range(3)]
    books(*KI['island_books'],.90,85,[(.24,.31,.03,'cloth_sand'),(.21,.27,.024,'cloth_rust')])
def halo(cx,cy,cz,w,d,rz,tilt,ph):
    n=160;P=[]
    for i in range(n):
        a=2*math.pi*i/n;r=1+.16*math.cos(3*a+ph);P.append((w/2*r*math.cos(a),d/2*r*math.sin(a),.05*math.sin(2*a+ph)))
    M=T(cx,cy,cz,rz,rx=tilt);P=[tuple(M@mathutils.Vector(p)) for p in P]
    sweep('halo_body','brass',P,[(-.011,-.026),(.011,-.026),(.011,.026),(-.011,.026)]);sweep('halo_led','halo_glow',P,[(-.0145,-.021),(-.0115,-.021),(-.0115,.021),(-.0145,.021)]);sweep('halo_led2','halo_glow',P,[(-.008,-.029),(.008,-.029),(.008,-.0265),(-.008,-.0265)])
    for k in(8,62,115):tube('halo_wire','brass_dark',[P[k],(cx+(P[k][0]-cx)*.12,cy+(P[k][1]-cy)*.12,GC-.02)],.0012,res=2)
    put([lathe('halo_rose','brass',[(0,-.03),(.085,-.03),(.09,-.026),(.09,0)],48,sub=0)],cx,cy,GC-.002);glow('halo',cx,cy,cz-.02,20,.22)
def dining():
    cx,cy=DI['table'];wx,ex_=DI['chairs_W_x'],DI['chairs_E_x'];dy=DI['chair_dy'];rug('rug_dining','rug_flat',*DI['rug'],0,.010)
    poly('table_top','grey_marble',[(x+cx,y+cy) for x,y in rrect(1.08,2.75,.50,20)],.715,.755,bev=.010,seg=4)
    for y in(-.72,.72):
        n=112;put([poly('table_leg','grey_marble',[((.245+.009*abs(math.sin(14*2*math.pi*i/n*1.)))*math.cos(2*math.pi*i/n),(.245+.009*abs(math.sin(14*2*math.pi*i/n)))*math.sin(2*math.pi*i/n)) for i in range(n)],.010,.715,bev=0)],cx,cy+y)
    c=dining_chair();put(c,wx,cy+dy[0],0,-88)
    def ch(x,y,r):
        for o in clone(c):o.matrix_basis=T(x,y,0,r)@T(wx,cy+dy[0],0,-88).inverted()@o.matrix_basis
    for i,y in enumerate(dy[1:]):ch(wx+g.normal()*.02,cy+y,-90+g.normal()*4)
    for i,y in enumerate(dy):ch(ex_+g.normal()*.02,cy+y,90+g.normal()*4)
    halo(*DI['halo_1'],.92,.78,18,5,.4);halo(*DI['halo_2'],1.10,.86,-24,-6,2.2)
    for s in(-1,1):
        for y in dy:
            X=cx+s*.33;put([lathe('plate','stoneware',[(0,0),(.09,0),(.135,.014),(.137,.017),(.09,.006),(0,.006)],56)],X,cy+y,.755);put([lathe('plate2','ceramic_white',[(0,0),(.065,0),(.098,.014),(.1,.016),(.065,.006),(0,.006)],48)],X,cy+y,.764)
            tube('napkin_ring','brass',[(X+.0+.018*math.cos(t),cy+y-.17,.773+.018*math.sin(t)) for t in np.linspace(0,6.28,20)],.003,closed=True,res=3) if 0 else None
            put([lathe('glass','clear_glass',[(0,0),(.028,0),(.031,.01),(.036,.095),(.0345,.095),(.029,.012),(0,.008)],32)],X-s*.13,cy+y+.17,.755)
    vase('stoneware_dark',V3,cx,cy,.755,s=1.0);branches(cx,cy,1.04,.85,10,'searsia_lucida_e_LOD0');bowl('wood_bowl',.15,.06,cx+.02,cy-.62,.755);[put([lathe('candle','candle',[(0,0),(.022,0),(.022,.002),(.0215,h),(.012,h+.002),(0,h-.004)],24,sub=0)],cx-.05+.09*i,cy+.62+.03*i,.755) for i,h in enumerate((.17,.11))]
    curtains(DI['curtains'],.012,3.32,.05)
def bed(w=2.0,duv='duvet_linen',full=True):
    """origin: head centre on the wall, bed runs +Y"""
    O=[box('bed_base',C,'linen_oat',-w/2-.03,w/2+.03,.10,2.24,.10,.36,bev=.04,seg=5),box('bed_plinth',C,'smoked_oak',-w/2+.1,w/2-.1,.2,2.1,.0,.10,bev=.004),box('mattress',C,'cotton_white',-w/2+.03,w/2-.03,.13,2.20,.36,.60,bev=.06,seg=5)]
    d=soft('duvet',duv,0,1.28,-.012);d.scale=(w/2.0,1,1);O.append(d);t=soft('throw_bed','wool_throw',0,1.86,.018,3);t.scale=(w/1.93,.85,1.0);O.append(t)
    for x in(-.5,.5):
        O+=[soft('pillow_euro','linen_oat',x,.27,.86,0,rx=74),soft('pillow_bed','cotton_white',x,.47,.79,g.normal()*3,rx=52),soft('pillow_bed','linen_sand',x*.96,.66,.745,g.normal()*4,rx=38)]
    O.append(soft('bolster','rust_linen',.04,.84,.735,2,rx=20,s=.95));return O
def master():
    z=FF+.012;x,y=MA['bed_x'],MA['headwall_y']
    put(bed(),x,y+.10,z)
    # headboard: full-width channelled linen, travertine ledge
    n=16;X0,X1=MA['headboard_x'];w=(X1-X0)/n;boxes('headboard',C,'linen_sand',[(X0+i*w+.003,X0+(i+1)*w-.003,y+.02,y+.105,z+.16,z+1.22) for i in range(n)],bev=.032,seg=5);box('headboard_back',C,'smoked_oak',X0-.02,X1+.02,y,y+.03,z+.12,z+1.25,bev=.003)
    for sx in(-1,1):
        cx=x+sx*1.36;box('night_%d'%sx,C,'oak',cx-.27,cx+.27,y+.115,y+.53,z+.24,z+.48,bev=.004,grain='x');box('night_top',C,'travertine',cx-.28,cx+.28,y+.108,y+.54,z+.48,z+.505,bev=.004);boxes('night_gap',C,'gap',[(cx-.27,cx+.27,y+.5295,y+.5315,z+.359,z+.362)],bev=0)
        # sculptural pendant: stacked stone + opal globe
        px,py=cx,y+.36;tube('bp_cord','brass_dark',[(px,py,z+1.42),(px,py,FC+.02)],.0025);put([lathe('bp_cap','travertine',[(0,.12),(.022,.12),(.045,.10),(.06,.045),(.058,.0),(0,0)],48)],px,py,z+1.33);put([lathe('bp_globe','opal_glow',[(0,-.105),(.045,-.098),(.085,-.06),(.098,0),(.085,.05),(.05,.072),(0,.074)],48)],px,py,z+1.27);glow('bed_pend',px,py,z+1.24,9,.09)
    books(x-1.44,y+.33,z+.505,8,[(.17,.24,.028,'cloth_rust'),(.15,.22,.022,'cloth_ivory')]);bowl('stoneware',.05,.035,x-1.28,y+.30,z+.505);vase('stoneware',V2,x+1.44,y+.30,z+.505,s=.6);put([lathe('carafe','clear_glass',[(0,0),(.035,0),(.04,.02),(.04,.10),(.018,.14),(.022,.17),(.02,.17),(.015,.14),(.036,.10),(0,.01)],36)],x+1.27,y+.33,z+.505)
    rug('rug_master','rug_wool',*MA['rug'],z)
    # bench
    b=[soft('ottoman','boucle',x+dx,MA['bench_y'],z+.17) for dx in(-.42,.42)]
    for o in b:o.scale=(.86,.50,.62)
    box('bench_frame',C,'smoked_oak',x-.80,x+.80,*MA['bench'],z+.13,z+.175,bev=.005);boxes('bench_leg',C,'smoked_oak',[(x+a-.03,x+a+.03,c-.03,c+.03,z,z+.13) for a in(-.72,.72) for c in MA['bench_legs_y']],bev=.004)
    # floating marble console on the east wall
    gx0,gx1,gy=MA['console_gap'];vx,vy=MA['console_vase'];kx,ky=MA['console_books'];box('console',C,'calacatta',*MA['console'],z+.42,z+.60,bev=.003);boxes('console_gap',C,'gap',[(gx0,gx1,gy+i*.85,gy+i*.85+.003,z+.425,z+.575) for i in(1,2,3)],bev=0)
    vase('stoneware',V3,vx,vy,z+.60,s=1.1);branches(vx,vy,z+.92,.75,200);vase('stoneware_dark',V2,*MA['console_vase2'],z+.60,s=.9);books(kx,ky,z+.60,88,[(.25,.33,.032,'cloth_sand'),(.23,.30,.028,'cloth_ivory'),(.20,.26,.022,'cloth_rust')]);bowl('stoneware_dark',.07,.045,kx,ky,z+.682);bowl('stoneware',.16,.08,*MA['console_bowl'],z+.60);art(*MA['art_east'],z+1.62,1.75,1.05,'x',-1)
    qx,qy,_,qr=MA['armchair'];ux,uy=MA['side_table'];wx,wy=MA['planter'];lounge(qx,qy,z,qr);poly('side_m','travertine',[(a+ux,c+uy) for a,c in blob(.38,.38,2,48)],z,z+.46,bev=.02,seg=4);vase('stoneware',V1,ux,uy,z+.46,s=.62);art(*MA['art_west'],z+1.62,.95,1.25,'x',1)
    planter(wx,wy,z,.23,.40);ast('pachira_aquatica_01',['pachira_aquatica_01_leaves_d','pachira_aquatica_01_bark_d'],wx,wy,z+.34,30,s=1.0)
    curtains(MA['curtains'],z,FC-.02,.05)
def others():
    """remaining rooms: furnished to plan so the dollhouse reads as a complete home"""
    z=FF+.012
    # formal living + dining, guest, maid
    fo,fd,fl=OT['formal'],OT['formal_dining'],OT['family_lounge'];tx,ty=fo['table'];dx_,dy_=fd['table'];hx,hy=fd['chair'];lx,ly=fl['table']
    rug('rug_formal','rug_wool',*fo['rug'],0);put(sofa_run(3.7,4),*fo['sofa_long']);put(sofa_run(2.3,2,arm=(1,0)),*fo['sofa_short'])
    poly('ft1','travertine',[(x+tx,y+ty) for x,y in blob(1.2,1.0,2.4)],0,.36,bev=.03,seg=4);[lounge(*q) for q in fo['armchairs']];vase('stoneware',V1,tx,ty,.36)
    rug('rug_fd','rug_flat',*fd['rug'],0,.01);poly('fd_top','grey_marble',[(x+dx_,y+dy_) for x,y in rrect(2.7,1.1,.5,16)],.715,.755,bev=.01);[box('fd_leg',C,'grey_marble',dx_+s*.7-.2,dx_+s*.7+.2,*fd['leg_y'],0,.715,bev=.02) for s in(-1,1)]
    c=[o for o in dining_chair()];put(c,hx,hy,0,0);[clone(c,dx,0,0) for dx in(.7,1.4,2.1)]
    for dx in(0,.7,1.4,2.1):
        for o in clone(c):o.matrix_basis=T(hx+dx,fd['chair_back_y'],0,180)@T(hx,hy,0).inverted()@o.matrix_basis
    b=bed();put(b,*OT['guest_bed'])
    for x,y,r in OT['ff_beds']:
        for o in clone(b):o.matrix_basis=T(x,y,z,r)@T(*OT['guest_bed']).inverted()@o.matrix_basis
    for n,*r in OT['rugs_ff']:rug(n,'rug_wool',*r,z)
    rug('r0','rug_wool',*OT['rug_guest'],0)
    [box('mbed',C,'linen_oat',x,x+.95,y0,y1,.1,.5,bev=.06,seg=4) for x,y0,y1 in OT['maid_beds']]
    # office lounge, retreat bench, wet kitchen, wardrobes, bathrooms
    sx,sy,sr=fl['sofa'];ax,ay,ar=fl['armchair'];rug('rug_of','rug_flat',*fl['rug'],z);put(sofa_run(3.0,3),sx,sy,z,sr);poly('oft','travertine',[(x+lx,y+ly) for x,y in blob(1.1,.7,3)],z,z+.34,bev=.02);lounge(ax,ay,z,ar);box('ofc',C,'oak',*fl['console'],z+.2,z+.55,bev=.004)
    boxes('wetk',C,'oak',[(*r,0,.86) for r in OT['wet_kitchen']],bev=.004,grain='z');boxes('wetk_top',C,'calacatta',[(*r,.86,.90) for r in OT['wet_kitchen_top']],bev=.003)
    boxes('ward',C,'oak',[(*r,z,z+2.6) for r in OT['wardrobes_ff']]+[(*OT['wardrobe_gf'],0,2.4)],bev=.004,grain='z')
    boxes('vanity',C,'travertine',[(*r,z+.5,z+.8) for r in OT['vanities_ff']]+[(*OT['vanity_gf'],.5,.8)],bev=.01)
    hx,hy=OT['hall_tree'];put([lathe('tub','ceramic_white',[(0,.08),(.30,.08),(.34,.55),(.37,.56),(.38,.54),(.33,.02),(0,0)],48,sy=2.2)],*OT['bath'],z);planter(hx,hy,0,.24,.42);olive(hx,hy,.36,.5,20);put([box('hall_console',C,'travertine',-.18,.18,-.7,.7,0,.78,bev=.02,seg=4)],*OT['hall_console'])
    for n,(a,b,y,s) in zip(('fc1','fc2'),fo['curtains']):curtain(n,'drape',a,b,y,.012,3.2,seed=s)
    boxes('drv',C,'linen_oat',[(*OT['driver_bed'],.1,.5)],bev=.05)
# ------------------------------------------------------------------ landscape
E_='COL_EXTERIOR_POD'
def palm_mesh(seed,h,s):
    from palms import Model,palm
    M=Model();palm(M,0,0,h,s,seed,0,54);O=[]
    for k,a in M.m.items():
        V=np.concatenate(a.V);UV=np.concatenate(a.UV);F=[tuple(f) for q in a.Q for f in q]+[tuple(f) for q in a.T for f in q];o=mesh_obj(f'palm{seed}_{k}',E_,V,F,'palm_bark' if k=='trunk' else 'palm_leaf',bev=0,origin=(0,0,0),uv=[tuple(UV[v]) for f in F for v in f]);o.data.shade_smooth();O.append(o)
    return O
PAVED,HOUSE,DRIFT=LY.PAVED,LY.FOOTPRINTS,LY.PLANT_DRIFTS
def garden():
    """palms, trees and planted drifts growing straight out of the lawn"""
    palms=[palm_mesh(1,4.6,1.05),palm_mesh(2,5.4,1.12),palm_mesh(3,3.7,.95)];spots=LY.PALMS;pcx,pcy=LY.PARK_CENTRE;r0,dr=LY.PARK_PALMS_R
    r_=np.random.default_rng(21);far=[(pcx+R*math.cos(a),pcy+R*math.sin(a),int(r_.integers(3))) for a,R in zip(np.linspace(0,6.283,46,endpoint=False)+r_.normal(size=46)*.05,r0+r_.random(46)*dr)]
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
    for (x,y,s,r) in LY.BOULDERS:ast('namaqualand_boulder_02','namaqualand_boulder_02_LOD1',x,y,-.10,r,s=s,**ex)
    for q in LY.OLIVES:olive(*q,E_)
    outdoor()
    for *q,s in LY.ISLAND_TREES:ast('island_tree_02',['island_tree_02_LOD1'],*q,s=s,**ex)
    TE,PO=LY.TERRACE,LY.POD_ROOM
    # terrace: raw-stone planters and a low outdoor lounge
    for x,y,r,h,s,rz in TE['planters_tree']:planter(x,y,TZ,r,h,col=E_);prune(olive(x,y,h-.09,s,rz,E_),(lambda p:p[:,1]<TE['clear_rear_y']) if x<TE['west_of_x'] else (lambda p:p[:,0]<TE['clear_east_x']))
    for x,y in TE['planters_low']:
        planter(x,y,TZ,.24,.36,col=E_);ast(R,'wild_rooibos_bush_a_LOD1',x,y,.27,60,s=.9,**ex)
    n0=len(bpy.data.objects);O=teak_sofa(2.3);L1=lounge(0,0,0,0)
    put(O,*TE['sofa']);put(L1,*TE['armchair']);tx,ty=TE['table']
    poly('out_table','travertine',[(a+tx,b+ty) for a,b in blob(1.0,.8,2.4)],TZ,.30,bev=.025,seg=4,col=E_);bowl('stoneware_dark',.14,.07,tx,ty,.30)
    for o in O+L1:
        for u in list(o.users_collection):u.objects.unlink(o)
        link(o,E_)
    # pod interior
    k=[*sofa_run(2.4,2)];put(k,*PO['sofa']);k+=lounge(*PO['armchair']);px,py=PO['table'];k.append(poly('pod_t','travertine',[(a+px,b+py) for a,b in blob(.9,.8)],.06,.36,bev=.02));k.append(rug('pod_rug','rug_wool',*PO['rug'],.052))
    for o in k:
        for u in list(o.users_collection):u.objects.unlink(o)
        link(o,E_)
    curtain('pod_curtain','sheer',*PO['curtain'],ax='y',seed=51,col=E_);glow('pod',*PO['lamp'],40,.3);bpy.data.objects['L_pod'].users_collection[0].objects.unlink(bpy.data.objects['L_pod']);link(bpy.data.objects['L_pod'],E_)
    lawn()
def outdoor():
    n0=set(bpy.data.objects);cx,cy=LY.COURT['table'];poly('od_top','travertine',[(x+cx,y+cy) for x,y in rrect(2.5,1.05,.45,16)],.70,.75,bev=.012,col=E_);[poly('od_leg','travertine',[(x+cx+s*.65,y+cy) for x,y in blob(.42,.42,2,40)],TZ,.70,bev=.01,col=E_) for s in(-1,1)]
    rug('od_rug','rug_flat',cx-1.9,cx+1.9,cy-1.5,cy+1.5,TZ,.01);c=dining_chair('outdoor_linen');put(c,cx-.75,cy-.72,-.0,0)
    for dx,s in((.75,-1),(1.5,-1),(0,1),(.75,1),(1.5,1)):
        for o in clone(c):o.matrix_basis=T(cx-.75+dx,cy+s*.72,0,0 if s<0 else 180)@T(cx-.75,cy-.72,0).inverted()@o.matrix_basis
    bowl('stoneware_dark',.17,.08,cx,cy,.75)
    for x,y,r,h,k,rz in LY.COURT['planters']:planter(x,y,TZ,r,h,col=E_);prune(olive(x,y,h-.09,k,rz,E_),(lambda p:p[:,1]>LY.COURT['clear_rear_y']) if x<LY.COURT['west_of_x'] else (lambda p:p[:,0]<LY.TERRACE['clear_east_x']))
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
    def add(me,x,y,S,z=LY.TURF_Z,rot=True):
        o=bpy.data.objects.new('turf',me);link(o,E_);q=int(r.integers(4)) if rot else 0;o.matrix_basis=T(x+S/2,y+S/2,z,90*q)@Mx.Translation((-S/2,-S/2,0));return o
    B=[(cx,cy,(w+.06)/2,(d+.06)/2) for cx,cy,w,d,_ in DRIFT];Q=PAVED+HOUSE
    def ok(x,y):
        k=np.ones(len(x),bool)
        for x0,x1,y0,y1 in Q:k&=~((x>x0-.012)&(x<x1+.012)&(y>y0-.012)&(y<y1+.012))
        for cx,cy,a,b in B:k&=(np.abs((x-cx)/a)**2.6+np.abs((y-cy)/b)**2.6)>1
        return k
    N=5600;one=[blades(1,N) for _ in range(3)];four=[blades(4,N*16) for _ in range(2)];eight=[blades(8,N*64)];c=[0,0,0];gx,gy=np.meshgrid(np.linspace(0,1,21),np.linspace(0,1,21))
    X0,X1,Y0,Y1=LY.LAWN_NEAR;MX0,MX1,MY0,MY1=LY.LAWN_MID;FX0,FX1,FY0,FY1=LY.LAWN_FAR;pcx,pcy=LY.PARK_CENTRE
    for x in range(X0,X1):
        for y in range(Y0,Y1):
            k=ok(gx.ravel()+x,gy.ravel()+y)
            if k.all():add(one[int(r.integers(3))],x,y,1);c[0]+=1
            elif k.any():
                me=blades(1,N,ok,x,y)
                if len(me.vertices):add(me,x,y,1,rot=False);c[1]+=1
    for x in range(MX0,MX1,4):
        for y in range(MY0,MY1,4):
            if X0<=x<X1 and Y0<=y<Y1:continue
            add(four[int(r.integers(2))],x,y,4);c[2]+=1
    for x in range(FX0,FX1,8):
        for y in range(FY0,FY1,8):
            if MX0<=x<MX1 and MY0<=y<MY1 or math.hypot(x+4-pcx,y+4-pcy)>LY.LAWN_FAR_R:continue
            add(eight[0],x,y,8);c[2]+=1
    print('turf patches whole/cut/far',c)
def context():
    """one flat lawn to the horizon, closed by a distant belt of trees: no neighbours, road or edges"""
    c=E_;r=np.random.default_rng(9);h=LY.GROUND_HALF;pcx,pcy=LY.PARK_CENTRE;r0,dr=LY.PARK_TREES_R;box('ground_far',c,'lawn',-h,h,-h,h,-.5,LY.TURF_Z,bev=0)
    n=560
    for i in range(n):
        a=6.283*i/n+r.normal()*.02;R=r0+dr*r.random()**1.4;x,y=pcx+R*math.cos(a),pcy+R*math.sin(a);k=r.random()
        O=ast('searsia_burchellii','searsia_burchellii_small_LOD2',x,y,-.1,r.random()*360,s=2.4+1.8*r.random(),col=c) if k<.45 else ast('island_tree_02',['island_tree_02_LOD1'],x,y,-.1,r.random()*360,s=1.7+1.1*r.random(),col=c)
        for o in O:o.name='park_'+o.name
def lights():
    spot_row(LY.SPOTS_KITCHEN,GC,'kit');spot_row(LY.SPOTS_LIVING,FC+.02,'liv');spot_row(LY.SPOTS_MASTER,FC+.02,'mas')
def qa():
    bad=[o.name for o in bpy.data.objects if any(w in o.name.lower() for w in('water','pool','sea_'))];bad+=[m.name for m in bpy.data.materials if any(w in m.name.lower() for w in('water','pool'))];assert not bad,bad
if __name__=='__main__':
    import time;t=time.time();load('shell.blend')
    for f in(living,kitchen,dining,master,others,lights,garden,context):f();print(f.__name__,len(bpy.data.objects),'%.0fs'%(time.time()-t),flush=True)
    qa()
    for x in list(bpy.data.objects):
        if x.type=='MESH' and not x.users_collection:pass
    print('materials',sorted(m.name for m in bpy.data.materials));save('villa.blend')
