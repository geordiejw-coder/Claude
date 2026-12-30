"""Finishing: dissolves, logo, disclosure, opening caption, room labels, end card -> numbered PNGs -> H.264.
 python assemble.py frames RAW_DIR OUT_DIR [a b]   -> OUT_DIR/0000.png .. 1199.png (finished ones are skipped)
 python assemble.py mp4 OUT_DIR FILE.mp4 | sheet OUT_DIR FILE.jpg | preview RAW.png FRAME OUT.png
All text, logo and timing live only here: changing a caption never needs a re-render.  Layout units = 1080 x 1920."""
import os,sys,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFilter,ImageFont
HERE=os.path.dirname(os.path.abspath(__file__));PACK=os.path.join(HERE,'..','..','..','sp_ce-design-system-pack','ASSETS');FONT=os.path.join(PACK,'fonts','Inter-VariableFont_slnt_wght.ttf');LOCKUP=os.path.join(PACK,'logos','logo-real-estate.png')
FPS,TOTAL,W,H=24,1200,1080,1920
SHOTS=dict(live=(0,366),living=(356,582),kitchen=(570,798),master=(786,1014),dusk=(1002,1110));CUTS=[('live','living',356,366),('living','kitchen',570,582),('kitchen','master',786,798),('master','dusk',1002,1014)];BLACK=(1098,1110)
CLOUD,MIST,BASE='#E4E8EF','#8B95A7','#14161A';SAFE=(96,269,984,1248)
CAPTION='For sale · 5-bedroom villa · Saadiyat Lagoons';DISC='INDICATIVE VISUALISATION'
ROOMS=[(15,24,'Family living · double height','5.00 × 4.50 m'),(24,33,'Kitchen & family dining','5.00 × 2.95 m · 5.00 × 3.65 m'),(33,42,'Master suite','6.90 × 4.30 m')]
PRINT=['Indicative architectural visualisation · Furniture, styling and landscaping illustrative · Plot boundary wall not shown','The Prop Co Real Estate Space LLC OPC · Broker Licence No. 202400892044','Madhmoun Permit: 20260001582348']
rgb=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)
def sm(u):u=min(max(u,0.),1.);return u*u*(3-2*u)
def oute(u):u=min(max(u,0.),1.);return 1-(1-u)**4
S=3
def font(sz,w):
    f=ImageFont.truetype(FONT,sz);ax=[a['name'] for a in f.get_variation_axes()];f.set_variation_by_axes([w if b'eight' in (n if isinstance(n,bytes) else n.encode()) else 0 for n in ax]);return f
def run(t,sz,wt,track=0.):
    """one line of text as a supersampled mask cropped to ink; returns mask, width, ascent offset in layout px"""
    f=font(int(round(sz*S)),wt);x=8*S;m=Image.new('L',(int(f.getlength(t)+len(t)*abs(track)*sz*S)+40*S,int(sz*S*1.6)),0);d=ImageDraw.Draw(m)
    if track:
        for i,c in enumerate(t):d.text((x,0),c,font=f,fill=255);x+=f.getlength(t[i:i+2])-f.getlength(t[i+1:i+2])+track*sz*S if i+1<len(t) else 0
    else:d.text((x,0),t,font=f,fill=255)
    b=m.getbbox();return m.crop((b[0],0,b[2],m.height)),(b[2]-b[0])/S,b[1]/S,b[3]/S
ALL=[]
def place(r,x=None,top=0,y=None):
    """mask on the full canvas; top = ink top in layout px; x=None centres. Checks the safe area"""
    m,w,a,b=r;x=(W-w)/2 if x is None else x;y0=top-a;box=(x,top,x+w,top+b-a);ALL.append(box);assert box[0]>=SAFE[0]-.5 and box[2]<=SAFE[2]+.5 and box[1]>=SAFE[1]-.5 and box[3]<=SAFE[3]+.5,('outside safe area',box)
    c=Image.new('L',(W*S,H*S),0);c.paste(m,(int(round(x*S)),int(round(y0*S))));return np.asarray(c.resize((W,H),Image.LANCZOS),np.float32)[...,None]/255
def soft(a,r,dy=1):return np.roll(np.asarray(Image.fromarray((a[...,0]*255).clip(0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),np.float32),dy,0)[...,None]/255
def over(a,m,c,k):return a+(rgb(c)-a)*(m*k)
# ---- opening caption, room labels
CAP_T=470;CAPT=place(run(CAPTION,30,500),None,CAP_T);CAPS=soft(CAPT,6)
LAB=[(place(run(n,26,500),96,1172),place(run(d,22,400),96,1212)) for _,_,n,d in ROOMS];LABS=[np.clip(soft(np.maximum(a,b),7,2)*1.3,0,1) for a,b in LAB]
_y,_x=np.mgrid[0:H,0:W].astype(np.float32);_g=np.clip((_y-880)/315,0,1);_h=np.clip((_y-1240)/680,0,1);_v=np.clip((_x-520)/900,0,1);POOL=(_g*_g*(3-2*_g)*(1-.55*_h*_h*(3-2*_h))*(1-.45*_v))[...,None]*.42;HALO=[np.clip(soft(np.maximum(a,b),30,2)*2.2,0,1) for a,b in LAB]          # full-width soft lower shade under a room label, matching the one at the top; no plate, no blob
TOPS=np.clip(1-_y[...,None]/620,0,1)**1.4;SCRIM=np.clip(1-(_y[...,None]-60)/880,0,1);SCRIM=SCRIM*SCRIM*(3-2*SCRIM)
# ---- official lockup: full for 3 s, then the wordmark alone, smaller
_l=Image.open(LOCKUP).convert('RGBA').getchannel('A');_c=np.asarray(_l).max(0);_gap=next(i for i in range(500,900) if _c[i:i+40].max()==0);WM=_l.crop((0,0,_gap,_l.height));WM=WM.crop(WM.getbbox());REST=_l.crop((_gap,0,_l.width,_l.height));RX=_gap
BIG,SMALL=190.,118.            # wordmark width before / after
def logo(f):
    """wordmark mask, descriptor mask, disclosure mask"""
    u=sm((f/FPS-3.0)/.9);w=BIG+(SMALL-BIG)*u;k=w/WM.width;Y=SAFE[1]
    c=Image.new('L',(W,420),0);m=WM.resize((max(1,round(w*S)),max(1,round(WM.height*k*S))),Image.LANCZOS);t=Image.new('L',(620*S,130*S),0);t.paste(m,(0,0));a=t.resize((620,130),Image.LANCZOS)
    r=Image.new('L',(620*S,130*S),0);q=REST.resize((round(REST.width*k*S),round(REST.height*k*S)),Image.LANCZOS);r.paste(q,(round(RX*k*S),round(-WMY*k*S)));r=r.resize((620,130),Image.LANCZOS);h=WM.height*k
    z=np.zeros((H,W,1),np.float32);z2=z.copy();z[Y:Y+130,96:716,0]=np.asarray(a,np.float32)/255;z2[Y:Y+130,96:716,0]=np.asarray(r,np.float32)/255*(1-sm((f/FPS-2.85)/.45));return z,z2,Y+h+15,1-.30*u
WMY=np.asarray(_l.crop((0,0,_gap,_l.height))).max(1).nonzero()[0][0]
_D=run(DISC,16,500);_cache={}
def corner(f):
    k=min(f,96)
    if k not in _cache:
        z,z2,y,o=logo(k);d=place(_D,96,y);_cache[k]=(z,z2,d,soft(np.maximum(np.maximum(z,z2),d),5),o)
    return _cache[k]
# ---- end card: "Find your space." one line, unicorn gradient on "space" only (brand guide + Equinox film)
def tagline():
    track=-.025;sz=100.
    while run('Find your space.',sz,600,track)[1]>780:sz-=.5
    f=font(int(round(sz*S)),600);t='Find your space.';xs=[];x=0.
    for i,c in enumerate(t):xs.append(x);x+=(f.getlength(t[i:i+2])-f.getlength(t[i+1:i+2]) if i+1<len(t) else f.getlength(c))+track*sz*S
    x0=(W*S-x)/2;out=[]
    for a,b in((0,4),(5,9),(10,15),(15,16)):
        m=Image.new('L',(W*S,H*S),0);d=ImageDraw.Draw(m);[d.text((x0+xs[i],712*S),t[i],font=f,fill=255) for i in range(a,b)];out.append(m.resize((W,H),Image.LANCZOS))
    b=out[2].getbbox();gx,gy=(_x-b[0])/(b[2]-b[0]),(_y-b[1])/(b[3]-b[1]);wd,ht=b[2]-b[0],b[3]-b[1];p=((_x-(b[0]+b[2])/2)+(_y-(b[1]+b[3])/2))/(wd+ht)+.5;G=rgb('#AABCFF')+(rgb('#E0ADF9')-rgb('#AABCFF'))*np.clip(p,0,1)[...,None]
    bb=Image.fromarray(np.max([np.asarray(q) for q in out],0)).getbbox();assert bb[0]>=96 and bb[2]<=984,bb;print('tagline size %.1f px box'%sz,bb);return [np.asarray(q,np.float32)[...,None]/255 for q in out],G
TAG,GRAD=tagline()
def fit(t,sz,w=888):
    while run(t,sz,400)[1]>w:sz-=.25
    return sz
SZ=[fit(PRINT[0],20),20,20];SM=[place(run(t,s,400),None,y) for t,s,y in zip(PRINT,SZ,(1140,1176,1212))];print('small print sizes',SZ)
def endcard(f):
    a=np.zeros((H,W,3),np.float32);t=f/FPS-46.
    for i,(m,t0) in enumerate(zip(TAG,(.25,.45,.65,.65))):
        u=oute((t-t0)/.7)
        if u>0:q=np.roll(m,int(round(18*(1-u))),0);a=a+((GRAD if i==2 else np.full(3,255.,np.float32))-a)*q*u
    for i,m in enumerate(SM):a=over(a,m,MIST,sm((t-1.15-.12*i)/.5))
    return a
# ---- edit
def shots(f):
    if 79<=f<89:u=sm((f-78)/11);return [('slab',1-u),('live',u)]
    if 105<=f<114:u=sm((f-104)/10);return [('bare',1-u),('live',u)]
    for a,b,x,y in CUTS:
        if x<=f<y:u=sm((f-x+1)/(y-x+1));return [(a,1-u),(b,u)]
    e=[c[3] for c in CUTS];n=['live','living','kitchen','master','dusk'];i=sum(f>=q for q in e);return [(n[i],1.)] if f<BLACK[1] else []
def finish(a,f):
    t=f/FPS;live=1-sm((f-BLACK[0])/(BLACK[1]-BLACK[0]))
    if live>0:
        o=1-sm((t-9.)/.9);a=a+(rgb(BASE)-a)*np.maximum(SCRIM*.60*o,TOPS*.42*(1-o))
        c=sm((t-.5)/.5)*(1-sm((t-9.)/.4))
        if c>0:a=over(over(a,CAPS,BASE,.5*c),CAPT,CLOUD,c)
        for (t0,t1,_,_),(n,d),s,h in zip(ROOMS,LAB,LABS,HALO):
            k=sm((t-t0-.5)/.5)*(1-sm((t-t1+1.)/.5))
            if k>0:a=a*(1-POOL*k)*(1-h*.66*k);a=over(a,s,BASE,.60*k);a=over(over(a,n,CLOUD,k),d,MIST,k)
        z,z2,d,s,op=corner(f);g=1.;a=over(a,s,BASE,.40*g);a=over(a,z,'#FFFFFF',op);a=over(a,z2,'#FFFFFF',1.);a=over(a,d,CLOUD,.45);a=a*live
    else:a=a*0
    if f>=1104:a=np.maximum(a,endcard(f))
    return np.clip(a+.5,0,255).astype(np.uint8)
def horizon(a,f):
    """tints the distance haze to the sky just above it, so the far edge of the lawn melts into the sky instead of showing a pale band"""
    B=np.asarray(Image.fromarray(a[...,2].astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)),np.float32);h,w=B.shape;n=h//4;J=B[12:n+12]-B[:n];X=[];Y=[]
    for x in range(8,w-8,8):
        c=J[:,x];i=int(np.argmax(c>8))
        if c[i]>8 and B[max(i-1,0),x]>140 and B[i+12,x]>170:k=i+int(np.argmax(c[i:i+12]));X.append(x);Y.append(k+6)
    if len(X)>8:
        X=np.array(X);Y=np.array(Y);k=np.abs(Y-np.median(Y))<20;p=np.polyfit(X[k],Y[k],1);line=np.polyval(p,np.arange(w))
    elif f<235:line=np.full(w,-30.)
    else:return a
    y=np.arange(h)[:,None]-line[None];below=np.clip((np.interp(f,(238,250),(130,55))-y)/np.interp(f,(238,250),(50,25)),0,1)*np.clip(a[...,2]/193,0,1);edge=np.clip((a[...,2]-176)/17,0,1);k=np.where(y>8,below,np.where(y>-10,edge,0))
    k=k*sm((f-224)/5)*(1-sm((f-253)/5))
    return a+k[...,None]*np.array(HZ['shift'],np.float32)
HZ={'shift':(-7,-13,-17)} # sky at the horizon (191,182,176) minus haze (198,195,193)
def load(raw,s,f):
    im=Image.open(f'{raw}/{s}_{f:04d}.png').convert('RGB')
    if s=='live' and 224<=f<=258:im=Image.fromarray(horizon(np.asarray(im,np.float32),f).clip(0,255).round().astype(np.uint8))
    if im.size!=(W,H):im=im.resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.1,45,0))
    return np.asarray(im,np.float32)
def frame(raw,f):
    q=shots(f);return finish(sum(w*load(raw,s,f) for s,w in q) if q else np.zeros((H,W,3),np.float32),f)
def frames(raw,out,a=0,b=TOTAL):
    os.makedirs(out,exist_ok=True);miss=[(s,f) for f in range(a,b) for s,_ in shots(f) if not os.path.exists(f'{raw}/{s}_{f:04d}.png')]
    if miss:sys.exit(f'{len(miss)} rendered frames missing, first {miss[:4]}')
    def one(f):
        q=f'{out}/{f:04d}.png'
        if not os.path.exists(q):Image.fromarray(frame(raw,f)).save(q+'.part','PNG',compress_level=2);os.replace(q+'.part',q)
    with ThreadPoolExecutor(4) as ex:list(ex.map(one,range(a,b)))
    print('frames',len([q for q in os.listdir(out) if q.endswith('.png')]))
def mp4(out,dst):subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(FPS),'-start_number','0','-i',f'{out}/%04d.png','-frames:v',str(TOTAL),'-an','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-r',str(FPS),'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',dst],check=True)
def sheet(out,dst,cols=10,w=216):
    F=range(0,TOTAL,FPS);h=round(w*H/W);n=len(F);f=font(16,500);S_=Image.new('RGB',(cols*(w+6)+6,-(-n//cols)*(h+28)+6),BASE);d=ImageDraw.Draw(S_)
    for i,k in enumerate(F):x,y=6+(i%cols)*(w+6),6+(i//cols)*(h+28);S_.paste(Image.open(f'{out}/{k:04d}.png').resize((w,h),Image.LANCZOS),(x,y));d.text((x,y+h+3),f'{k//FPS} s',font=f,fill=MIST)
    S_.save(dst,quality=90)
if __name__=='__main__':
    m,*v=sys.argv[1:]
    if m=='frames':frames(v[0],v[1],*map(int,v[2:4]))
    elif m=='mp4':mp4(*v)
    elif m=='sheet':sheet(*v)
    elif m=='preview':
        im=Image.open(v[0]).convert('RGB').resize((W,H),Image.LANCZOS);Image.fromarray(finish(np.asarray(im,np.float32),int(v[1]))).save(v[2])
