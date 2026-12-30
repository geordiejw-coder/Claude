"""Finishing: hand-over dissolves, disclosure label, opening caption, end card with logo, numbered PNGs, H.264.
 python assemble.py frames RAW_DIR OUT_DIR [a b]   -> OUT_DIR/0000.png .. 1499.png (finished ones are skipped)
 python assemble.py mp4 OUT_DIR FILE.mp4 | sheet OUT_DIR FILE.jpg | preview RAW.png FRAME OUT.png
Text, logo and timing live only here: changing a caption never needs a re-render."""
import os,sys,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFilter
from titles import font,LABEL,CARD,CHAR,CLOUD,HERE
FPS,TOTAL=30,1500;ENTRY=(424,434);CUT=(1045,1055);CARD_IN=1365;END3D=1385;W,H=720,1280
CAPTION='For sale · 5-bedroom villa · Saadiyat Lagoons';CAP=(15,270);CAP_Y=424                 # in at 0.5 s, holds to 9.0 s; centred, upper third, clear of label and plan
LOGO=os.path.join(HERE,'..','..','..','sp_ce-design-system-pack','ASSETS','logos','logo-mark-small.png')
rgb=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)
def sm(u):u=min(max(u,0.),1.);return u*u*(3-2*u)
S=2                                                                                            # overlays drawn at 2x the 1080x1920 layout, then filtered down
def layer(draw):
    m=Image.new('L',(1080*S,1920*S),0);draw(ImageDraw.Draw(m));return m
def down(m):return np.asarray(m.resize((W,H),Image.LANCZOS),np.float32)[...,None]/255
def text(t,sz,wt,x=None,y=0,dx=0):
    f=font(sz*S,wt);l,tp,r,b=f.getbbox(t)
    X=((1080*S-(r-l))/2 if x is None else x*S)-l;return layer(lambda d:d.text((X+dx*S,y*S-tp),t,font=f,fill=255))
_lab=text(LABEL,20,500,96,269);LAB=down(_lab)*.60;LABS=down(text(LABEL,20,500,96,270,1).filter(ImageFilter.GaussianBlur(.8*S)))*.60
_f=font(30*S,500);_b=_f.getbbox(CAPTION);assert (_b[2]-_b[0])/S<=1080-2*96,'caption too wide'
CAPT=down(text(CAPTION,30,500,None,CAP_Y-15));CAPS=down(text(CAPTION,30,500,None,CAP_Y-14).filter(ImageFilter.GaussianBlur(5*S)))*.55
_y=np.arange(H)/H*1920;SCRIM=np.array([.60*(1-sm((v-60)/900)) for v in _y],np.float32)[:,None,None]     # soft top falloff behind the opening caption: light text over a pale plan
def endcard():
    """the four locked lines exactly where the approved still has them, official white wordmark above"""
    im=Image.new('RGB',(1080*S,1920*S),CHAR);d=ImageDraw.Draw(im);h=sum(c[4] for c in CARD)+22;y=(1920-h)/2
    lg=Image.open(LOGO).convert('RGBA');bb=lg.getchannel('A').getbbox();k=320*S/(bb[2]-bb[0]);lg=lg.resize((round(lg.width*k),round(lg.height*k)),Image.LANCZOS);im.paste(lg,(round(540*S-(bb[0]+bb[2])/2*k),round((y-86)*S-bb[3]*k)),lg)
    for t,w,s,c,dy in CARD:y+=dy;f=font(s*S,w);l,_,r,_=f.getbbox(t);d.text(((1080*S-(r-l))/2-l,y*S),t,font=f,fill=c)
    return np.asarray(im.resize((W,H),Image.LANCZOS),np.float32)
END=endcard();DARK=np.zeros((H,W,3),np.float32)+rgb(CHAR)
def shots(f):
    if f<ENTRY[0]:return [('live',1.)]
    if f<ENTRY[1]:u=sm((f-ENTRY[0]+1)/(ENTRY[1]-ENTRY[0]+1));return [('live',1-u),('day',u)]
    if f<CUT[0]:return [('day',1.)]
    if f<CUT[1]:u=sm((f-CUT[0]+1)/(CUT[1]-CUT[0]+1));return [('day',1-u),('master',u)]
    return [('master',1.)] if f<END3D else []
def finish(a,f):
    if f<CAP[1]+22:
        k=1-sm((f-CAP[1])/22);a=a+(rgb(CHAR)-a)*SCRIM*k;c=sm((f-CAP[0])/14)*(1-sm((f-CAP[1])/11))
        if c>0:a=a+(rgb(CHAR)-a)*CAPS*c;a=a+(rgb(CLOUD)-a)*CAPT*c
    l=1-sm((f-CARD_IN)/12)
    if l>0:a=a+(rgb(CHAR)-a)*LABS*l;a=a+(rgb(CLOUD)-a)*LAB*l
    if f>=CARD_IN:a=a+(DARK-a)*sm((f-CARD_IN+1)/(END3D-CARD_IN));a=a+(END-DARK)*sm((f-1377)/20)
    return np.clip(a+.5,0,255).astype(np.uint8)
def load(raw,s,f):
    im=Image.open(f'{raw}/{s}_{f:04d}.png').convert('RGB');return np.asarray(im if im.size==(W,H) else im.resize((W,H),Image.LANCZOS),np.float32)
def frame(raw,f):return finish(sum(w*load(raw,s,f) for s,w in shots(f)) if f<END3D else DARK.copy(),f)
def frames(raw,out,a=0,b=TOTAL):
    os.makedirs(out,exist_ok=True);miss=[(s,f) for f in range(a,b) for s,_ in shots(f) if not os.path.exists(f'{raw}/{s}_{f:04d}.png')]
    if miss:sys.exit(f'{len(miss)} rendered frames missing, first {miss[:4]}')
    def one(f):
        q=f'{out}/{f:04d}.png'
        if not os.path.exists(q):Image.fromarray(frame(raw,f)).save(q+'.part','PNG',compress_level=3);os.replace(q+'.part',q)
    with ThreadPoolExecutor(4) as ex:list(ex.map(one,range(a,b)))
    print('frames',len([q for q in os.listdir(out) if q.endswith('.png')]))
def mp4(out,dst):subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(FPS),'-start_number','0','-i',f'{out}/%04d.png','-frames:v',str(TOTAL),'-an','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-r',str(FPS),'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',dst],check=True)
def sheet(out,dst,cols=10,w=216):
    F=range(0,TOTAL,FPS);h=round(w*H/W);n=len(F);f=font(16,500);S_=Image.new('RGB',(cols*(w+6)+6,-(-n//cols)*(h+28)+6),CHAR);d=ImageDraw.Draw(S_)
    for i,k in enumerate(F):x,y=6+(i%cols)*(w+6),6+(i//cols)*(h+28);S_.paste(Image.open(f'{out}/{k:04d}.png').resize((w,h),Image.LANCZOS),(x,y));d.text((x,y+h+3),f'{k//FPS} s',font=f,fill='#8B95A7')
    S_.save(dst,quality=90)
if __name__=='__main__':
    m,*v=sys.argv[1:]
    if m=='frames':frames(v[0],v[1],*map(int,v[2:4]))
    elif m=='mp4':mp4(*v)
    elif m=='sheet':sheet(*v)
    elif m=='preview':Image.fromarray(finish(np.asarray(Image.open(v[0]).convert('RGB').resize((W,H),Image.LANCZOS),np.float32),int(v[1]))).save(v[2])
