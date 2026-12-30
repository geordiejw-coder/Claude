"""Architectural shell from parts.json: plan plate, both floors, façade, roofs, glazing, hardscape and pod. No loose furniture.
 python build_shell.py  ->  WORK/shell.blend"""
from common import *
P=PARTS
GAP=[]
def openings(lst,z0,z1):
    A,S=[],[]
    for ax,a,b,c0,c1,s,h,k in lst:
        f=(a-.05,b+.05,c0,c1) if ax=='x' else (c0,c1,a-.05,b+.05);g=(a,b,c0-.2,c1+.2) if ax=='x' else (c0-.2,c1+.2,a,b)
        A.append((*f,z0,z1));S.append((*g,s if s>z0 else z0-.1,h))
    return A,S
def group(r):
    """which wing a wall belongs to, so the build-up can stagger"""
    x,y=(r[0]+r[1])/2,(r[2]+r[3])/2
    if x<3.3 and y<7.8:return 'annex'
    if x>11.2 and y<21.8:return 'east'
    return 'rear' if y>21.8 else 'west'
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
    gf=level=='GF';col='COL_SHELL_'+level;W=P['gf_walls' if gf else 'ff_walls'];O=P['gf_openings' if gf else 'ff_openings'];z0,z1=(0,GC) if gf else (FF,FC)
    G={}
    for r in W:G.setdefault(group(r),([],[]))[0].append((*r,z0,z1))
    for o in O:
        A,S=openings([o],z0,z1);r=A[0][:4];g=G[group(r)];g[0].extend(A);g[1].extend(S)
    for g,(A,S) in G.items():
        zz=z1 if g!='annex' else 3.0;A=[(*a[:5],min(a[5],zz)) for a in A]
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
    V=P['void'];z0,z1=GC,FF
    solid('floor_GF','COL_SHELL_GF',[(2.3,14.02,24.89,30.51,-.25,0),(2.3,7.72,12.08,24.89,-.25,0),(7.6,11.4,12.1,17.2,-.25,0),(7.6,9.35,17.,24.95,-.25,0),(11.29,18.3,5.68,21.39,-.25,0),(0,3.21,0,7.66,-.25,0)],[],['marble_floor','render_white'],pick=lambda d,p:0 if d[2]>0 else 1,bev=0)
    solid('slab_FF','COL_SHELL_FF',[(1.95,9.51,21.85,30.83,z0,z1),(1.95,7.89,10.03,21.85,z0,z1),(6.55,9.51,18.89,21.85,z0,z1),(7.54,11.6,12.2,19.1,z0,z1),(11.27,18.57,5.37,21.69,z0,z1)],
          [(V['stair'][0],V['stair'][1],V['stair'][2],V['stair'][3],3,4),(7.72,11.29,12.40,14.80,3,4)],['marble_floor','ceiling','plaster'],pick=lambda d,p:0 if d[2]>0 else 1 if d[2]<0 else 2,bev=.003)
    B=[(2.31,9.18,25.87,30.18),(5.95,9.18,22.04,25.72),(2.31,7.54,10.4,16.76),(13.36,18.29,16.12,21.39),(11.6,18.29,5.7,12.22)]
    boxes('parquet_FF','COL_SHELL_FF','parquet',[(*b,FF,FF+.012) for b in B],bev=0)
def void_band():
    """lines the double-height void between the two storeys (slab edge zone) so the walls run through unbroken"""
    boxes('void_band','COL_SHELL_FF','plaster',[(13.69,14.015,24.88,30.46,GC-.005,FF+.005),(9.52,13.70,30.17,30.46,GC-.005,FF+.005),(9.52,13.70,24.89,25.20,GC-.005,FF+.005)],bev=0)
def stairs():
    R=FF/22;go=.279;x=7.67;T=[];Z=[];col='COL_SHELL_GF'
    for i in range(14):T.append((x-(i+1)*go-.02,x-i*go,20.70,21.86,(i+1)*R-.035,(i+1)*R));Z.append((x-(i+1)*go,x-i*go-.02,20.70,21.86,0,(i+1)*R-.035))
    xs=x-14*go;zl=15*R;T.append((2.63,xs,19.25,21.86,zl-.035,zl));Z.append((2.63,xs,19.25,21.86,zl-.22,zl-.035));g2=(6.5-xs)/6
    for i in range(6):T.append((xs+i*g2,xs+(i+1)*g2+.02,19.25,20.45,zl+(i+1)*R-.035,zl+(i+1)*R));Z.append((xs+i*g2+.02,xs+(i+1)*g2,19.25,20.45,zl+(i-.6)*R,zl+(i+1)*R-.035))
    boxes('stair_treads',col,'marble_slab',T,bev=.004);boxes('stair_body',col,'plaster',Z,bev=.002)
    box('guard_landing','COL_SHELL_FF','glass',6.56,6.572,20.45,21.85,FF,FF+1.05,bev=0);box('guard_void','COL_SHELL_FF','glass',7.72,11.29,14.82,14.832,FF,FF+1.05,bev=0)
def facade():
    """rear elevation after brochure p35: terracotta framed recess, dark fins over the living void, continuous dark canopy"""
    c='COL_SHELL_FF';top=PAR;Y=30.83
    def panels(n,m,x0,x1,y0,y1,z0,z1,cols,rows,ax='x',g=.008):
        B=[]
        for i in range(cols):
            for j in range(rows):
                h0,h1=z0+(z1-z0)*j/rows+(g/2 if j else 0),z0+(z1-z0)*(j+1)/rows-(g/2 if j<rows-1 else 0)
                if ax=='x':w=(x1-x0)/cols;B.append((x0+w*i+(g/2 if i else 0),x0+w*(i+1)-(g/2 if i<cols-1 else 0),y0,y1,h0,h1))
                else:w=(y1-y0)/cols;B.append((x0,x1,y0+w*i+(g/2 if i else 0),y0+w*(i+1)-(g/2 if i<cols-1 else 0),h0,h1))
        return boxes(n,c,m,B,bev=.003,grain='z')
    lo=GC-.05
    box('clad_back',c,'alu_dark',1.93,9.55,Y-.001,Y+.02,lo+.02,FC,bev=0).hide_render=False if 0 else True
    panels('terracotta_L',"terracotta",1.89,5.01,Y+.02,Y+.05,lo,top,2,1);panels('terracotta_R',"terracotta",8.53,9.55,Y+.02,Y+.05,lo,top,1,1)
    panels('terracotta_side',"terracotta",1.89,1.92,25.70,Y+.02,lo,top,3,1,'y')
    box('terracotta_jamb_L',c,'terracotta',5.01,5.035,30.30,Y+.05,FF+.36,6.52,bev=.002);box('terracotta_jamb_R',c,'terracotta',8.505,8.53,30.30,Y+.05,FF+.36,6.52,bev=.002)
    box('terracotta_edge',c,'terracotta',9.55,9.58,30.47,Y+.05,lo,top,bev=.002)
    box('recess_soffit',c,'alu_dark',5.01,8.53,30.30,Y+.05,6.45,6.52,bev=.002);box('fascia_top',c,'panel_grey',5.012,8.528,Y+.012,Y+.042,6.52,top,bev=.003)
    box('spandrel',c,'panel_grey',5.012,8.528,Y+.012,Y+.042,lo,FF+.36,bev=.003);box('balcony_floor',c,'paving',5.035,8.505,30.37,Y+.01,FF-.01,FF+.015,bev=.002)
    box('balcony_glass',c,'glass_guard',5.05,8.49,Y+.02,Y+.032,FF+.30,FF+1.12,bev=.001);box('balcony_rail',c,'alu_dark',5.036,8.504,Y+.012,Y+.040,FF+1.12,FF+1.145,bev=.002)
    # dark canopy running above all ground-floor glazing, dark-clad pier, concrete panel
    box('canopy','COL_SHELL_FF','alu_dark',1.89,12.72,30.49,31.10,3.10,GC-.052,bev=.006)
    box('pier_dark','COL_SHELL_GF','alu_dark',8.60,9.47,30.512,30.54,0,3.10,bev=.003)
    boxes('concrete_panel','COL_SHELL_GF','concrete',[(2.29,3.64,30.512,30.545,0,3.10),(3.65,5.00,30.512,30.545,0,3.10)],bev=.003)
    box('void_back',c,'alu_dark',9.58,12.72,30.475,30.49,GC,3.9,bev=0);box('void_back_top',c,'alu_dark',9.58,12.72,30.475,30.49,6.5,top-.02,bev=0)
    fins('fins_void',c,'x',9.66,12.64,30.68,GC-.05,top,pitch=.155);boxes('fins_rails',c,'slat',[(9.60,12.70,30.50,30.62,z,z+.05) for z in (GC-.05,5.2,top-.06)],bev=.002)
    fins('fins_void_S',c,'x',9.5,12.5,24.76,3.8,6.7)
    # white render skins over the traced structure (outside faces) up to the parapet
    k=.03;S=[(12.72,14.05,30.51,30.545,0,top),(14.02,14.05,24.86,30.545,0,top)]
    boxes('render_rear','COL_SHELL_FF','render_white',S,bev=.004)
def roofs():
    R=dict(rear=(1.95,9.51,18.89,30.83),void=(9.35,14.01,24.87,30.49),west=(1.95,7.89,10.03,18.89),mid=(7.70,11.45,12.2,18.95),east=(11.27,18.57,5.37,21.69));c='COL_ROOF_CEILINGS'
    A=[(*r,FC+.02,FC+.26) for r in R.values()];U=[]
    solid('roof_slab',c,A,[],['roof_gravel','ceiling','render_white'],pick=lambda d,p:0 if d[2]>0 else 1 if d[2]<0 else 2,bev=0)
    sub=[]
    A2=[(r[0],r[1],r[2],r[3],FC+.26,PAR-.03) for r in R.values()];t=.22
    sub=[(1.95+t,9.51-t,18.89+t,30.83-t,7,8),(9.35-.1,14.01-t,24.87+t,30.49-t,7,8),(1.95+t,7.89-t,10.03+t,19.2,7,8),(7.6,11.5,12.2+t,18.95-t,7,8),(11.27+t,18.57-t,5.37+t,21.69-t,7,8)]
    solid('parapet',c,A2,sub,['render_white'],bev=.006);solid('coping',c,[(a[0]-.02,a[1]+.02,a[2]-.02,a[3]+.02,PAR-.03,PAR+.01) for a in A2],[(s[0]+.02,s[1]-.02,s[2]+.02,s[3]-.02,7,8) for s in sub],['alu_dark'],bev=.004)
    boxes('roof_plant',c,'panel_grey',[(4,5.2,13,14.4,FC+.26,FC+1.0),(5.6,6.8,13,14.4,FC+.26,FC+1.0),(13.4,14.6,14,15.4,FC+.26,FC+1.0)],bev=.02)
    box('carport',c,'render_white',0,9.97,0,7.66,3.0,3.28,bev=.006);box('carport_soffit',c,'alu_dark',3.25,9.95,.02,7.64,2.985,3.0,bev=0)
    boxes('carport_col','COL_SHELL_GF','alu_dark',[(9.55,9.75,7.3,7.5,0,2.985)],bev=.01)
def trims():
    """9 cm skirtings and 1.5 cm ceiling shadow gaps in the hero rooms"""
    def runs(col,z,segs,h=.09,t=.014,m='skirting'):
        B=[]
        for ax,a,b,c,s in segs:B.append((a,b,min(c,c+s*t),max(c,c+s*t),z,z+h) if ax=='x' else (min(c,c+s*t),max(c,c+s*t),a,b,z,z+h))
        return boxes(f'skirting_{col[-2:]}_{z}',col,m,B,bev=.003)
    runs('COL_SHELL_GF',0,[('x',4.10,7.72,25.21,1),('x',12.57,13.70,25.21,1),('y',25.21,30.18,13.70,-1),('x',12.57,13.70,30.18,-1),('x',8.59,9.48,30.18,-1),('x',2.62,5.01,30.18,-1),('y',22.06,24.89,7.72,1),('x',13.05,18.,10.99,-1),('y',6.02,10.99,17.99,-1),('x',15.19,18.,6.02,1),('y',8.42,12.4,11.61,1)])
    runs('COL_SHELL_FF',FF+.012,[('y',25.87,30.18,2.31,1),('x',2.31,5.01,30.16,-1),('x',2.31,7.38,25.87,1),('y',25.87,30.18,9.18,-1),('x',8.53,9.18,30.16,-1)])
    g=.015;B=[]
    for x0,x1,y0,y1,z in ((2.62,9.35,25.21,30.18,GC),(9.52,13.70,25.21,30.16,FC+.02),(2.31,9.18,25.87,30.16,FC+.02)):
        B+=[(x0,x1,y0,y0+g,z-.004,z+.002),(x0,x1,y1-g,y1,z-.004,z+.002),(x0,x0+g,y0+g,y1-g,z-.004,z+.002),(x1-g,x1,y0+g,y1-g,z-.004,z+.002)]
    boxes('shadow_gap_GF','COL_SHELL_FF','gap',B[:4],bev=0);boxes('shadow_gap_FF','COL_ROOF_CEILINGS','gap',B[4:],bev=0)
def pod():
    x0,x1,y0,y1=P['pod'];c='COL_EXTERIOR_POD';h=3.05;g0,g1=30.15,34.75;s='pod_stone'
    solid('pod_walls',c,[(x0,x1,y0,y1,-.10,h)],[(x0+.22,x1-.2,y0+.2,y1-.2,.05,h-.15),(x0-1,x0+.6,g0,g1,.05,2.5),(x0-1,x0+.14,g0-.12,g1+.12,-.03,2.78),(x0-1,x0+.10,28.05,29.75,-.03,2.86)],[s,'marble_floor','ceiling'],pick=lambda d,p:1 if d[2]>0 and p[2]<.2 else 2 if d[2]<0 and p[2]>2.8 else 0,bev=.005)
    B=[];z=0
    while z<h:                                       # split-face courses: real relief, as in brochure p51
        for a,b in ((y0,28.05),(29.75,g0-.12),(g1+.12,y1)):B.append((x0-.012,x0+.01,a,b,z+.002,z+.034))
        if z>2.80:B.append((x0-.012,x0+.01,g0-.12,g1+.12,z+.002,z+.034))
        B.append((x0-.01,x1+.01,y0-.012,y0+.01,z+.002,z+.034));z+=.038
    boxes('pod_courses',c,s,B,bev=0);box('pod_coping',c,'pod_stone',x0-.05,x1+.05,y0-.05,y1+.05,h,h+.05,bev=.004)
    boxes('pod_parapet',c,'pod_stone',[(x0,x1,y0,y0+.18,h+.05,h+.20),(x0,x1,y1-.18,y1,h+.05,h+.20),(x0,x0+.18,y0+.18,y1-.18,h+.05,h+.20),(x1-.18,x1,y0+.18,y1-.18,h+.05,h+.20)],bev=.004);box('pod_gravel',c,'roof_gravel',x0+.18,x1-.18,y0+.18,y1-.18,h+.05,h+.09,bev=0)
    boxes('pod_slats',c,'slat',[(x0-.02,x0+.09,28.08+i*.072,28.08+i*.072+.038,.02,2.86) for i in range(23)],bev=.003);box('pod_slat_back',c,'alu_dark',x0+.09,x0+.10,28.05,29.75,0,2.86,bev=0)
    glazing('pod',c,'y',g0,g1,x0+.18,.05,2.5,4,t=.06,d=.09,fm='bronze')
K_=math.sqrt(P['areas']['plot_sqm']/(22*36));PLOT=(0.,round(22*K_,3),0.,round(36*K_,3))      # the drawn 22 x 36 m outline scaled to the 865.49 sqm title area; street + west edges carry the carport block, so the extra depth falls to the rear and east
def site():
    """everything lies flush in ONE flat lawn: no wall, gate, kerb, edging, bed box or plinth"""
    c='COL_EXTERIOR_POD';z=-.012
    def tiles(n,m,x0,x1,y0,y1,z,tx,ty,g=.004,t=.03):
        nx,ny=max(1,round((x1-x0)/tx)),max(1,round((y1-y0)/ty));w,h=(x1-x0)/nx,(y1-y0)/ny
        return boxes(n,c,m,[(x0+i*w+g/2,x0+(i+1)*w-g/2,y0+j*h+g/2,y0+(j+1)*h-g/2,z-t,z) for i in range(nx) for j in range(ny)],bev=.0025,seg=1)
    tiles('terrace',"paving",1.30,17.35,30.55,33.10,z,.9,.85);tiles('terrace_E',"paving",14.06,17.35,24.0,30.55,z,.82,.82);tiles('court',"paving",9.36,17.35,21.45,24.0,z,.9,.85);tiles('court2',"paving",9.36,14.06,24.0,24.86,z,.9,.86)
    boxes('steps_W',c,'paving',[(1.0,1.9,8.4+i*1.08,8.4+i*1.08+.90,-.05,z) for i in range(20)],bev=.004);boxes('steps_E',c,'paving',[(18.75,19.65,1.2+i*1.08,1.2+i*1.08+.90,-.05,z) for i in range(23)],bev=.004)
    tiles('drive',"paver_warm",3.25,9.3,.02,12.0,z,.42,.21,.006);tiles('entry_path',"paving",9.32,11.25,.02,12.05,z,.95,.95)
    x0,x1,y0,y1=PLOT;w=.02;boxes('plot_line',c,'plot_line',[(x0,x1,y0,y0+w,.020,.0205),(x0,x1,y1-w,y1,.020,.0205),(x0,x0+w,y0+w,y1-w,.020,.0205),(x1-w,x1,y0+w,y1-w,.020,.0205)],bev=0)
    print('plot',PLOT,'%.2f sqm'%((x1-x0)*(y1-y0)))
def plan_plate():
    """1:100 ground-floor linework at true scale, as ink only (no sheet edge). Printed text, dimension strings, pool provision, gate and the 22 x 36 m wall are taken out; the plot outline is redrawn at 865.49 sqm"""
    from PIL import Image;from scipy import ndimage as nd
    src=os.environ.get('SAADIYAT_PACK');im=Image.open(os.path.join(src,P['source'].split(',')[0])).convert('L');s=49.5;ox,oy=1336,2020;M=1.;Xm,Ym=PLOT[1]+M,PLOT[3]+M
    G=np.asarray(im);H,W_=int((Ym+M)*s),int((Xm+M)*s);a=np.full((H,W_),255,np.uint8);x0,y0=ox-int(M*s),oy-int(Ym*s);sy0=max(y0,0);q=G[sy0:oy+int(M*s),x0:x0+W_];a[sy0-y0:sy0-y0+q.shape[0],:q.shape[1]]=q
    def wipe(xa,xb,ya,yb):a[max(int((Ym-yb)*s),0):int((Ym-ya)*s),max(int((M+xa)*s),0):int((M+xb)*s)]=255
    wipe(3.0,15.6,31.4,35.6);wipe(-2,.15,-2,60);wipe(21.78,60,-2,60);wipe(-2,60,35.78,60);wipe(-2,60,-2,.15);wipe(1.92,11.6,-1,.95);wipe(9.3,11.6,.5,1.7);wipe(5.2,8.0,4.1,4.7);wipe(18.7,21.3,31.4,32.2)
    b=a<215;l,n=nd.label(b,np.ones((3,3)));k=0
    for i,o in enumerate(nd.find_objects(l)):                     # printed lettering = small loose marks
        h,w=o[0].stop-o[0].start,o[1].stop-o[1].start
        if max(h,w)<.30*s and not (min(h,w)<=2 and max(h,w)>=5):a[o][l[o]==i+1]=255;k+=1
    # lettering that touches itself or furniture: only its dark strokes go, the grey furniture lines underneath stay
    for x0_,y0_,x1_,y1_ in ((238,350,306,392),(350,350,432,391),(598,424,682,459),(263,628,346,667),(200,783,232,802),(248,881,322,912),(347,914,420,953),(431,914,437,931),(203,970,247,989),(289,1002,333,1016),(300,1016,333,1047),(347,1002,376,1016),(346,1016,406,1031),(308,1068,380,1100),(490,1039,560,1057),(748,848,786,882),(646,839,686,856),(788,1064,858,1101),(728,1196,772,1214),(850,1181,880,1196),(846,1197,912,1213),(770,1340,852,1375),(80,1465,122,1480),(80,1481,143,1498),(82,1580,152,1602),(92,1715,156,1749)):
        f_=lambda q,o:int(round((q*3+o)/3));q=a[f_(y0_,300):f_(y1_,300),f_(x0_,0):f_(x1_,0)];q[nd.binary_dilation(q<135,np.ones((3,3)),iterations=1)]=255
    a[a>222]=255
    u=3;im=Image.fromarray(a).resize((W_*u,H*u),Image.LANCZOS);b=np.clip((np.asarray(im,float)-60)*1.35,0,255);S=s*u
    def line(xa,xb,ya,yb):b[int(round((Ym-yb)*S)):int(round((Ym-ya)*S)),int(round((M+xa)*S)):int(round((M+xb)*S))]=30
    X0,X1,Y0,Y1=PLOT;t=.035;line(X0,X1,Y0,Y0+t);line(X0,X1,Y1-t,Y1);line(X0,X0+t,Y0,Y1);line(X1-t,X1,Y0,Y1);o=np.zeros((*b.shape,3),np.uint8);o[...]=b[...,None];Image.fromarray(o).save(os.path.join(WORK,'plan.png'));print('plan marks removed',k)
    w,h=W_/s,H/s;mesh_obj('plan_plate','COL_PLAN_2D',[(-M,Ym-h,0),(w-M,Ym-h,0),(w-M,Ym,0),(-M,Ym,0)],[(0,1,2,3)],'plan',bev=0,uv=[(0,0),(1,0),(1,1),(0,1)])
if __name__=='__main__':
    reset();plan_plate();floor('GF');floor('FF');slabs();void_band();stairs();facade();roofs();trims();pod();site()
    for c in COLS:print(c,len(bpy.data.collections[c].objects))
    print('walls bbox',[tuple(round(v,2) for v in o.dimensions) for o in bpy.data.objects if o.name.startswith('walls_')]);save('shell.blend')
