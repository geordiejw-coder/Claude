"""Compose dissolves, disclosure label and end card, then encode.
 python finish.py encode FRAMES_DIR OUT.mp4 [a b] | card OUT.png | label IN.png OUT.png | sheet FRAMES_DIR OUT.jpg f1,f2,..
Missing 3-D frames are an error: nothing is silently interpolated or skipped."""
import os, sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from plan import *
import animate_camera as ac
FONT=os.path.join(ROOT,'..','..','sp_ce-design-system-pack','ASSETS','fonts','Inter-VariableFont_slnt_wght.ttf')
CHAR,CLOUD,MIST=(0x14,0x16,0x1A),(0xE4,0xE8,0xEF),(0x8B,0x95,0xA7)
LABEL='INDICATIVE VISUALISATION · LAYOUT & FINISHES ILLUSTRATIVE'
CARD=[('5-Bedroom Villa · Saadiyat Lagoons','SemiBold',44,CLOUD),('Indicative architectural walkthrough · Pool not included','Regular',28,MIST),
      ('The Prop Co Real Estate Space LLC OPC · Broker Licence No. 202400892044','Regular',22,MIST),('Madhmoun Permit: 20260001582348','Regular',22,MIST)]
X0,Y0=96,269
def font(sz,w):
    f=ImageFont.truetype(FONT,sz);n=[a['name'] for a in f.get_variation_axes()];f.set_variation_by_axes([dict(Regular=400,Medium=500,SemiBold=600)[w] if b'eight' in (k if isinstance(k,bytes) else k.encode()) else 0 for k in n]);return f
def label_layer():
    """#E4E8EF at 70 % over a soft charcoal plate so it stays legible on ivory plaster"""
    f=font(22,'Medium');l,t,r,b=f.getbbox(LABEL);px,py=18,13
    pl=Image.new('L',(W,H),0);ImageDraw.Draw(pl).rounded_rectangle((X0,Y0,X0+r-l+2*px,Y0+b-t+2*py),8,fill=172)
    tx=Image.new('L',(W,H),0);ImageDraw.Draw(tx).text((X0+px-l,Y0+py-t),LABEL,font=f,fill=round(255*.70))
    box=(X0,Y0,X0+r-l+2*px,Y0+b-t+2*py);assert box[2]<=984,box
    return np.asarray(pl,np.float32)[...,None]/255,np.asarray(tx,np.float32)[...,None]/255,box
PL,TX,LBOX=label_layer()
def label(a):
    a=a*(1-PL)+np.array(CHAR,np.float32)*PL;return a*(1-TX)+np.array(CLOUD,np.float32)*TX
def card(alpha=1.):
    im=Image.new('RGB',(W,H),CHAR);d=ImageDraw.Draw(im);y=812
    for i,(t,w,s,c) in enumerate(CARD):
        f=font(s,w);l,tp,r,b=f.getbbox(t);assert X0+r<=984,(t,r);d.text((X0-l,y),t,font=f,fill=c);y+=(78,96,42,0)[i]
    base=np.array(CHAR,np.float32);return base+(np.asarray(im,np.float32)-base)*alpha
CARD_A=card()
sm=lambda u:(lambda v:v*v*(3-2*v))(min(max(u,0),1))
def load(d,i,f):return np.asarray(Image.open(os.path.join(d,f's{i}_{f:04d}.png')).convert('RGB').resize((W,H),Image.LANCZOS),np.float32)
def frame(d,f):
    base=np.array(CHAR,np.float32)
    if f<F_3D_END:
        a=sum(w*load(d,i,f) for i,w in ac.layers(f));a=label(a)
        if f>=F_CARD:a=a+(base-a)*sm((f-F_CARD+1)/(F_3D_END-F_CARD))
    else:a=np.zeros((H,W,3),np.float32)+base
    if f>=806:k=sm((f-805)/18);a=a+(CARD_A-base)*k
    return np.clip(a+.5,0,255).astype(np.uint8)
def encode(d,out,a=0,b=F_TOTAL):
    miss=[(i,f) for f in range(a,min(b,F_3D_END)) for i,_ in ac.layers(f) if not os.path.exists(os.path.join(d,f's{i}_{f:04d}.png'))]
    if miss:sys.exit(f'{len(miss)} 3-D frames missing, first {miss[:3]}')
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','slow','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',out],stdin=subprocess.PIPE)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        for s in range(a,b,16):
            for q in ex.map(lambda f:frame(d,f),range(s,min(s+16,b))):p.stdin.write(q.tobytes())
    p.stdin.close();assert p.wait()==0
if __name__=='__main__':
    m,*v=sys.argv[1:]
    if m=='encode':encode(v[0],v[1],*(int(q) for q in v[2:4]))
    elif m=='card':Image.fromarray(card().astype(np.uint8)).save(v[0])
    elif m=='label':a=np.asarray(Image.open(v[0]).convert('RGB').resize((W,H),Image.LANCZOS),np.float32);Image.fromarray(label(a).astype(np.uint8)).save(v[1])
