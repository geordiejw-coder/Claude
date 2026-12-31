"""Architectural shell from core/layout.py: plan plate, both floors, façade, roofs, glazing, hardscape and pod. No loose furniture.
 python build_shell.py  ->  blend/shell.blend"""
from common import *
F_=LY.FACADE
def openings(lst,z0,z1):
    A,S=[],[]
    for ax,a,b,c0,c1,s,h,k in lst:
        f=(a-.05,b+.05,c0,c1) if ax=='x' else (c0,c1,a-.05,b+.05);g=(a,b,c0-.2,c1+.2) if ax=='x' else (c0-.2,c1+.2,a,b)
        A.append((*f,z0,z1));S.append((*g,s if s>z0 else z0-.1,h))
    return A,S
def group(r):
    """which wing a wall belongs to, so the build-up can stagger"""
    return LY.wing((r[0]+r[1])/2,(r[2]+r[3])/2)
def glazing(name,col,ax,a,b,c,z0,z1,n,t=.05,d=.085,transom=(),fm='alu_dark',gm='glass',ybar=()):
    """slim aluminium frame, n panes, double-skinned glass (6 mm) seated in the frame"""
    B=[];g=[]
    def q(s0,s1,zb,zt,dd=d):B.append((s0,s1,c-dd/2,c+dd/2,zb,zt) if ax=='x' else (c-dd/2,c+dd/2,s0,s1,zb,zt))
    q(a,b,z0,z0+.03);q(a,b,z1-t,z1);W=(b-a)/n
    for i in range(n+1):s=min(max(a+W*i-t/2,a),b-t);q(s,s+t,z0+.03,z1-t,d-.012)
    for z in transom:q(a,b,z-t/2,z+t/2,d-.02)
    for i in range(n):
        s0,s1=a+W*i+t/2,a+W*(i+1)-t/2;g.append((s0,s1,c-.003,c+.003,z0+.03,z1-t) if ax=='x' else (c-.003,c+.003,s0,s1,z0+.03,z1-t))
    return boxes('frame_'+name,col,fm,B,bev=.002,seg=2),boxes('glass_'+name,col,gm,g,bev=0)
def fins(name,col,ax,a,b,c,z0,z1,pitch=.16,w=.042,d=.12,m='slat'):
    n=int(round((b-a)/pitch));B=[]
    for i in range(n+1):
        s=a+(b-a)*i/n;B.append((s-w/2,s+w/2,c-d/2,c+d/2,z0,z1) if ax=='x' else (c-d/2,c+d/2,s-w/2,s+w/2,z0,z1))
    return boxes(name,col,m,B,bev=.003)
def floor(level):
    gf=level=='GF';col='COL_SHELL_'+level;W=LY.GF_WALLS if gf else LY.FF_WALLS;O=LY.GF_OPENINGS if gf else LY.FF_OPENINGS;z0,z1=(0,GC) if gf else (FF,FC)
    G={}
    for r in W:G.setdefault(group(r),([],[]))[0].append((*r,z0,z1))
    for o in O:
        A,S=openings([o],z0,z1);r=A[0][:4];g=G[group(r)];g[0].extend(A);g[1].extend(S)
    for g,(A,S) in G.items():
        zz=z1 if g!='annex' else LY.ANNEX_TOP;A=[(*a[:5],min(a[5],zz)) for a in A]
        solid(f'walls_{level}_{g}',col,A,S,['plaster'],bev=.005,seg=2)
    for i,(ax,a,b,c0,c1,s,h,k) in enumerate(O):
        c=(c0+c1)/2;n=f'{level}_{i:02d}_{k}'
        if k[:6]=='slider' or k[:5]=='glass':glazing(n,col,ax,a,b,c,max(s,z0),h,int(k[-1]))
        elif k=='entrance':
            glazing(n,col,ax,a,b,c,s,h,3);box('entry_door',col,'oak',b-1.17,b-.05,c-.035,c+.035,.03,h-.05,bev=.003)
        elif k=='patio':patio(ax,a,b,c,h)
        elif k=='void2':glazing(n,col,ax,a,b,c,s,h,2)
        elif k in('window','finwin','stairwin','finglass'):
            glazing(n,col,ax,a,b,c,s,h,1 if b-a<1.6 else 2)
            if k!='window':
                out=1 if (ax=='x') else (-1 if c<10 else 1);f=c1+.09 if out>0 else c0-.09;fins('fins_'+n,col,ax,a-.02,b+.02,f,s-.12,h+.12)
        elif k in('door','extdoor'):door(n,col,ax,a,b,c0,c1,max(s,z0),h)
        elif k=='opening' and gf:door(n,col,ax,a,b,c0,c1,max(s,z0),h,leaf=False)
        elif k=='lift':
            for q0,q1 in ((a,(a+b)/2-.002),((a+b)/2+.002,b)):box('lift_'+str(q0)[:5],col,'brushed',c-.02,c+.02,q0,q1,z0,h,bev=.002)
def patio(ax,a,b,c,h):
    """main living slider: fixed outer frame, one fixed leaf and one leaf that slides 1.5 m"""
    col='COL_SHELL_GF';boxes('frame_patio',col,'alu_dark',[(a,b,c-.06,c+.06,h-.05,h),(a,a+.05,c-.06,c+.06,0,h-.05),(b-.05,b,c-.06,c+.06,0,h-.05),(a,b,c-.06,c+.06,-.012,.003)],bev=.002)
    m=(a+b)/2
    for n,s0,s1,o in (('fixed',a+.05,m+.03,-.025),('slide',m-.03,b-.05,.025)):
        y=c+o;f=boxes('patio_'+n,col,'alu_dark',[(s0,s0+.045,y-.02,y+.02,.006,h-.05),(s1-.045,s1,y-.02,y+.02,.006,h-.05),(s0+.045,s1-.045,y-.02,y+.02,.006,.05),(s0+.045,s1-.045,y-.02,y+.02,h-.095,h-.05)],bev=.002)
        g=box('patio_glass_'+n,col,'glass',s0+.045,s1-.045,y-.003,y+.003,.05,h-.095,bev=0)
        g.parent=f;g.matrix_parent_inverse=f.matrix_world.inverted() if 0 else __import__('mathutils').Matrix.Translation([-q for q in f.location])
def door(n,col,ax,a,b,c0,c1,z,h,leaf=True):
    e=.012;t=.06;B=[]
    def q(s0,s1,o0,o1,zb,zt):return (s0,s1,o0,o1,zb,zt) if ax=='x' else (o0,o1,s0,s1,zb,zt)
    boxes('lining_'+n,col,'oak',[q(a,a+t,c0-e,c1+e,z,h),q(b-t,b,c0-e,c1+e,z,h),q(a+t,b-t,c0-e,c1+e,h-t,h)],bev=.002,grain='z')
    if leaf:
        m=(c0+c1)/2;box('leaf_'+n,col,'oak',*q(a+t+.003,b-t-.003,m-.022,m+.022,z+.005,h-t-.003),bev=.002,grain='z')
        boxes('handle_'+n,col,'brass',[q(b-t-.10,b-t-.085,m+s*.022-(.035 if s<0 else 0),m+s*.022+(.035 if s>0 else 0),z+1.0,z+1.015) for s in(-1,1)]+[q(b-t-.21,b-t-.085,m+s*.055-.005,m+s*.055+.005,z+1.0,z+1.015) for s in(-1,1)],bev=.002)
def slabs():
    V=LY.VOID;z0,z1=GC,FF
    solid('floor_GF','COL_SHELL_GF',[(*r,LY.FLOOR_GF_DEPTH,0) for r in LY.FLOOR_GF],[],['marble_floor','render_white'],pick=lambda d,p:0 if d[2]>0 else 1,bev=0)
    solid('slab_FF','COL_SHELL_FF',[(*r,z0,z1) for r in LY.SLAB_FF],
          [(*V['stair'],3,4),(*V['entrance_cut'],3,4)],['marble_floor','ceiling','plaster'],pick=lambda d,p:0 if d[2]>0 else 1 if d[2]<0 else 2,bev=.003)
    boxes('parquet_FF','COL_SHELL_FF','parquet',[(*b,FF,FF+.012) for b in LY.PARQUET_FF],bev=0)
def void_band():
    """lines the double-height void between the two storeys (slab edge zone) so the walls run through unbroken"""
    boxes('void_band','COL_SHELL_FF','plaster',[(*r,GC-.005,FF+.005) for r in LY.VOID_BAND],bev=0)
def stairs():
    S=LY.STAIR;R=FF/S['risers'];go,x,n=S['going'],S['x_start'],S['treads'];a,b=S['flight1_y'];lx,l0,l1=S['landing'];c,d=S['flight2_y'];T=[];Z=[];col='COL_SHELL_GF'
    for i in range(n):T.append((x-(i+1)*go-.02,x-i*go,a,b,(i+1)*R-.035,(i+1)*R));Z.append((x-(i+1)*go,x-i*go-.02,a,b,0,(i+1)*R-.035))
    xs=x-n*go;zl=(n+1)*R;T.append((lx,xs,l0,l1,zl-.035,zl));Z.append((lx,xs,l0,l1,zl-.22,zl-.035));m=S['flight2_treads'];g2=(S['flight2_x_end']-xs)/m
    for i in range(m):T.append((xs+i*g2,xs+(i+1)*g2+.02,c,d,zl+(i+1)*R-.035,zl+(i+1)*R));Z.append((xs+i*g2+.02,xs+(i+1)*g2,c,d,zl+(i-.6)*R,zl+(i+1)*R-.035))
    boxes('stair_treads',col,'marble_slab',T,bev=.004);boxes('stair_body',col,'plaster',Z,bev=.002)
    box('guard_landing','COL_SHELL_FF','glass',*LY.GUARD_LANDING,FF,FF+1.05,bev=0);box('guard_void','COL_SHELL_FF','glass',*LY.GUARD_VOID,FF,FF+1.05,bev=0)
def facade():
    """rear elevation after brochure p35: terracotta framed recess, dark fins over the living void, continuous dark canopy"""
    c='COL_SHELL_FF';top=PAR;Y=LY.REAR_Y
    def panels(n,m,x0,x1,y0,y1,z0,z1,cols,rows,ax='x',g=.008):
        B=[]
        for i in range(cols):
            for j in range(rows):
                h0,h1=z0+(z1-z0)*j/rows+(g/2 if j else 0),z0+(z1-z0)*(j+1)/rows-(g/2 if j<rows-1 else 0)
                if ax=='x':w=(x1-x0)/cols;B.append((x0+w*i+(g/2 if i else 0),x0+w*(i+1)-(g/2 if i<cols-1 else 0),y0,y1,h0,h1))
                else:w=(y1-y0)/cols;B.append((x0,x1,y0+w*i+(g/2 if i else 0),y0+w*(i+1)-(g/2 if i<cols-1 else 0),h0,h1))
        return boxes(n,c,m,B,bev=.003,grain='z')
    lo=LY.FACADE_LO;j0,j1=F_['jamb_z'];ry=F_['recess_y'];gh=F_['gf_head']
    box('clad_back',c,'alu_dark',*F_['clad_back'],Y-.001,Y+.02,lo+.02,FC,bev=0).hide_render=True
    panels('terracotta_L',"terracotta",*F_['terracotta_L'],Y+.02,Y+.05,lo,top,2,1);panels('terracotta_R',"terracotta",*F_['terracotta_R'],Y+.02,Y+.05,lo,top,1,1)
    panels('terracotta_side',"terracotta",*F_['terracotta_side'],Y+.02,lo,top,3,1,'y')
    box('terracotta_jamb_L',c,'terracotta',*F_['jamb_L'],ry,Y+.05,j0,j1,bev=.002);box('terracotta_jamb_R',c,'terracotta',*F_['jamb_R'],ry,Y+.05,j0,j1,bev=.002)
    box('terracotta_edge',c,'terracotta',*F_['edge'],Y+.05,lo,top,bev=.002)
    box('recess_soffit',c,'alu_dark',*F_['recess'],ry,Y+.05,*F_['recess_soffit_z'],bev=.002);box('fascia_top',c,'panel_grey',*F_['fascia'],Y+.012,Y+.042,j1,top,bev=.003)
    box('spandrel',c,'panel_grey',*F_['fascia'],Y+.012,Y+.042,lo,j0,bev=.003);box('balcony_floor',c,'paving',*F_['balcony_floor'],Y+.01,FF-.01,FF+.015,bev=.002)
    box('balcony_glass',c,'glass_guard',*F_['balcony_glass'],Y+.02,Y+.032,*F_['balcony_glass_z'],bev=.001);box('balcony_rail',c,'alu_dark',*F_['balcony_rail'],Y+.012,Y+.040,*F_['balcony_rail_z'],bev=.002)
    # dark canopy running above all ground-floor glazing, dark-clad pier, concrete panel
    box('canopy','COL_SHELL_FF','alu_dark',*F_['canopy'],bev=.006)
    box('pier_dark','COL_SHELL_GF','alu_dark',*F_['pier'],0,gh,bev=.003)
    boxes('concrete_panel','COL_SHELL_GF','concrete',[(*r,0,gh) for r in F_['concrete']],bev=.003)
    box('void_back',c,'alu_dark',*F_['void_back'],GC,F_['void_back_z'][0],bev=0);box('void_back_top',c,'alu_dark',*F_['void_back'],F_['void_back_z'][1],top-.02,bev=0)
    fins('fins_void',c,'x',*F_['fins'],GC-.05,top,pitch=.155);boxes('fins_rails',c,'slat',[(*F_['fin_rails'],z,z+.05) for z in (GC-.05,F_['fin_rail_mid_z'],top-.06)],bev=.002)
    fins('fins_void_S',c,'x',*F_['fins_south'])
    # white render skins over the traced structure (outside faces) up to the parapet
    boxes('render_rear','COL_SHELL_FF','render_white',[(*r,0,top) for r in F_['render']],bev=.004)
def roofs():
    R=LY.ROOFS;c='COL_ROOF_CEILINGS';A=[(*r,FC+.02,FC+.26) for r in R.values()]
    solid('roof_slab',c,A,[],['roof_gravel','ceiling','render_white'],pick=lambda d,p:0 if d[2]>0 else 1 if d[2]<0 else 2,bev=0)
    A2=[(r[0],r[1],r[2],r[3],FC+.26,PAR-.03) for r in R.values()];sub=[(*r,7,8) for r in LY.PARAPET_INNER]
    solid('parapet',c,A2,sub,['render_white'],bev=.006);solid('coping',c,[(a[0]-.02,a[1]+.02,a[2]-.02,a[3]+.02,PAR-.03,PAR+.01) for a in A2],[(s[0]+.02,s[1]-.02,s[2]+.02,s[3]-.02,7,8) for s in sub],['alu_dark'],bev=.004)
    boxes('roof_plant',c,'panel_grey',[(*r,FC+.26,FC+1.0) for r in LY.ROOF_PLANT],bev=.02)
    box('carport',c,'render_white',*LY.CARPORT,bev=.006);box('carport_soffit',c,'alu_dark',*LY.CARPORT_SOFFIT,bev=0)
    boxes('carport_col','COL_SHELL_GF','alu_dark',[LY.CARPORT_COLUMN],bev=.01)
def trims():
    """9 cm skirtings and 1.5 cm ceiling shadow gaps in the hero rooms"""
    def runs(col,z,segs,h=.09,t=.014,m='skirting'):
        B=[]
        for ax,a,b,c,s in segs:B.append((a,b,min(c,c+s*t),max(c,c+s*t),z,z+h) if ax=='x' else (min(c,c+s*t),max(c,c+s*t),a,b,z,z+h))
        return boxes(f'skirting_{col[-2:]}_{z}',col,m,B,bev=.003)
    runs('COL_SHELL_GF',0,LY.SKIRTING_GF)
    runs('COL_SHELL_FF',FF+.012,LY.SKIRTING_FF)
    g=.015;B=[]
    for x0,x1,y0,y1,z in LY.SHADOW_GAPS:
        B+=[(x0,x1,y0,y0+g,z-.004,z+.002),(x0,x1,y1-g,y1,z-.004,z+.002),(x0,x0+g,y0+g,y1-g,z-.004,z+.002),(x1-g,x1,y0+g,y1-g,z-.004,z+.002)]
    boxes('shadow_gap_GF','COL_SHELL_FF','gap',B[:4],bev=0);boxes('shadow_gap_FF','COL_ROOF_CEILINGS','gap',B[4:],bev=0)
def pod():
    x0,x1,y0,y1=LY.POD;c='COL_EXTERIOR_POD';h=LY.POD_H;g0,g1=LY.POD_GLAZING_Y;s0,s1=LY.POD_SLATS_Y;gz,sz=LY.POD_HEAD,LY.POD_SLAT_HEAD;s='pod_stone'
    solid('pod_walls',c,[(x0,x1,y0,y1,-.10,h)],[(x0+.22,x1-.2,y0+.2,y1-.2,.05,h-.15),(x0-1,x0+.6,g0,g1,.05,gz),(x0-1,x0+.14,g0-.12,g1+.12,-.03,2.78),(x0-1,x0+.10,s0,s1,-.03,sz)],[s,'marble_floor','ceiling'],pick=lambda d,p:1 if d[2]>0 and p[2]<.2 else 2 if d[2]<0 and p[2]>2.8 else 0,bev=.005)
    B=[];z=0
    while z<h:                                       # split-face courses: real relief, as in brochure p51
        for a,b in ((y0,s0),(s1,g0-.12),(g1+.12,y1)):B.append((x0-.012,x0+.01,a,b,z+.002,z+.034))
        if z>2.80:B.append((x0-.012,x0+.01,g0-.12,g1+.12,z+.002,z+.034))
        B.append((x0-.01,x1+.01,y0-.012,y0+.01,z+.002,z+.034));z+=.038
    boxes('pod_courses',c,s,B,bev=0);box('pod_coping',c,'pod_stone',x0-.05,x1+.05,y0-.05,y1+.05,h,h+.05,bev=.004)
    boxes('pod_parapet',c,'pod_stone',[(x0,x1,y0,y0+.18,h+.05,h+.20),(x0,x1,y1-.18,y1,h+.05,h+.20),(x0,x0+.18,y0+.18,y1-.18,h+.05,h+.20),(x1-.18,x1,y0+.18,y1-.18,h+.05,h+.20)],bev=.004);box('pod_gravel',c,'roof_gravel',x0+.18,x1-.18,y0+.18,y1-.18,h+.05,h+.09,bev=0)
    boxes('pod_slats',c,'slat',[(x0-.02,x0+.09,s0+.03+i*.072,s0+.03+i*.072+.038,.02,sz) for i in range(23)],bev=.003);box('pod_slat_back',c,'alu_dark',x0+.09,x0+.10,s0,s1,0,sz,bev=0)
    glazing('pod',c,'y',g0,g1,x0+.18,.05,gz,4,t=.06,d=.09,fm='bronze')
def site():
    """everything lies flush in ONE flat lawn: no wall, gate, kerb, edging, bed box or plinth"""
    c='COL_EXTERIOR_POD';z=LY.TERRACE_Z;V=LY.PAVING
    def tiles(n,m,g=.004,t=.03):
        (x0,x1,y0,y1),tx,ty=V[n]
        nx,ny=max(1,round((x1-x0)/tx)),max(1,round((y1-y0)/ty));w,h=(x1-x0)/nx,(y1-y0)/ny
        return boxes(n,c,m,[(x0+i*w+g/2,x0+(i+1)*w-g/2,y0+j*h+g/2,y0+(j+1)*h-g/2,z-t,z) for i in range(nx) for j in range(ny)],bev=.0025,seg=1)
    for n in('terrace','terrace_E','court','court2','entry_path'):tiles(n,'paving')
    boxes('steps_W',c,'paving',[(*r,-.05,z) for r in LY.STEPS_W],bev=.004);boxes('steps_E',c,'paving',[(*r,-.05,z) for r in LY.STEPS_E],bev=.004)
    tiles('drive','paver_warm',.006)
    x0,x1,y0,y1=LY.PLOT;w=LY.PLOT_LINE_W;Z=LY.PLOT_LINE_Z;boxes('plot_line',c,'plot_line',[(x0,x1,y0,y0+w,*Z),(x0,x1,y1-w,y1,*Z),(x0,x0+w,y0+w,y1-w,*Z),(x1-w,x1,y0+w,y1-w,*Z)],bev=0)
    print('plot',LY.PLOT,'%.2f sqm'%((x1-x0)*(y1-y0)))
def plan_plate():
    """1:100 ground-floor linework at true scale, as ink only (no sheet edge). Printed text, dimension strings, pool provision, gate and the 22 x 36 m wall are taken out; the plot outline is redrawn at 865.49 sqm"""
    from PIL import Image;from scipy import ndimage as nd
    im=Image.open(os.path.join(REFS,LY.PLAN_IMAGE)).convert('L');s=LY.PLAN_PX_PER_M;ox,oy=LY.PLAN_ORIGIN_PX;M=LY.PLAN_MARGIN;PLOT=LY.PLOT;Xm,Ym=PLOT[1]+M,PLOT[3]+M
    G=np.asarray(im);H,W_=int((Ym+M)*s),int((Xm+M)*s);a=np.full((H,W_),255,np.uint8);x0,y0=ox-int(M*s),oy-int(Ym*s);sy0=max(y0,0);q=G[sy0:oy+int(M*s),x0:x0+W_];a[sy0-y0:sy0-y0+q.shape[0],:q.shape[1]]=q
    def wipe(xa,xb,ya,yb):a[max(int((Ym-yb)*s),0):int((Ym-ya)*s),max(int((M+xa)*s),0):int((M+xb)*s)]=255
    for r in LY.PLAN_ERASE:wipe(*r)
    b=a<215;l,n=nd.label(b,np.ones((3,3)));k=0
    for i,o in enumerate(nd.find_objects(l)):                     # printed lettering = small loose marks
        h,w=o[0].stop-o[0].start,o[1].stop-o[1].start
        if max(h,w)<.30*s and not (min(h,w)<=2 and max(h,w)>=5):a[o][l[o]==i+1]=255;k+=1
    # lettering that touches itself or furniture: only its dark strokes go, the grey furniture lines underneath stay
    for x0_,y0_,x1_,y1_ in LY.PLAN_LETTERING_PX:
        f_=lambda q,o:int(round((q*3+o)/3));q=a[f_(y0_,300):f_(y1_,300),f_(x0_,0):f_(x1_,0)];q[nd.binary_dilation(q<135,np.ones((3,3)),iterations=1)]=255
    a[a>222]=255
    u=3;im=Image.fromarray(a).resize((W_*u,H*u),Image.LANCZOS);b=np.clip((np.asarray(im,float)-60)*1.35,0,255);S=s*u
    def line(xa,xb,ya,yb):b[int(round((Ym-yb)*S)):int(round((Ym-ya)*S)),int(round((M+xa)*S)):int(round((M+xb)*S))]=30
    X0,X1,Y0,Y1=PLOT;t=.035;line(X0,X1,Y0,Y0+t);line(X0,X1,Y1-t,Y1);line(X0,X0+t,Y0,Y1);line(X1-t,X1,Y0,Y1);o=np.zeros((*b.shape,3),np.uint8);o[...]=b[...,None];Image.fromarray(o).save(os.path.join(GENERATED,'plan.png'));print('plan marks removed',k)
    w,h=W_/s,H/s;mesh_obj('plan_plate','COL_PLAN_2D',[(-M,Ym-h,0),(w-M,Ym-h,0),(w-M,Ym,0),(-M,Ym,0)],[(0,1,2,3)],'plan',bev=0,uv=[(0,0),(1,0),(1,1),(0,1)])
if __name__=='__main__':
    reset();plan_plate();floor('GF');floor('FF');slabs();void_band();stairs();facade();roofs();trims();pod();site()
    for c in COLS:print(c,len(bpy.data.collections[c].objects))
    print('walls bbox',[tuple(round(v,2) for v in o.dimensions) for o in bpy.data.objects if o.name.startswith('walls_')]);save('shell.blend')
