"""Disclosure label + end card.  python titles.py label IN.png OUT.png | card OUT.png"""
import os,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__));FONT=os.path.join(HERE,'..','..','..','sp_ce-design-system-pack','ASSETS','fonts','Inter-VariableFont_slnt_wght.ttf')
W,H=1080,1920;CHAR,CLOUD,MIST='#14161A','#E4E8EF','#8B95A7'
LABEL='INDICATIVE VISUALISATION · LAYOUT & FINISHES ILLUSTRATIVE'
CARD=[('5-Bedroom Villa · Saadiyat Lagoons',600,44,CLOUD,0),('Indicative Architectural Visualisation',400,28,MIST,78),('The Prop Co Real Estate Space LLC OPC · Broker Licence No. 202400892044',400,22,MIST,96),('Madhmoun Permit: 20260001582348',400,22,MIST,42)]
def font(sz,w):
    f=ImageFont.truetype(FONT,sz);ax=[a['name'] for a in f.get_variation_axes()];f.set_variation_by_axes([w if b'eight' in (n if isinstance(n,bytes) else n.encode()) else 0 for n in ax]);return f
def label(im,alpha=1.):
    """x=96 y=269, Inter Medium 20 px, #E4E8EF at 60 %, 1 px drop shadow, no plate"""
    f=font(20,500);l,t,r,b=f.getbbox(LABEL);assert 96+r-l<=W-96
    s=Image.new('L',(W,H),0);ImageDraw.Draw(s).text((97-l,270-t),LABEL,font=f,fill=255);s=s.filter(ImageFilter.GaussianBlur(.8));m=Image.new('L',(W,H),0);ImageDraw.Draw(m).text((96-l,269-t),LABEL,font=f,fill=255)
    im=im.convert('RGB');im.paste(Image.new('RGB',(W,H),CHAR),mask=s.point(lambda v:int(v*.60*alpha)));im.paste(Image.new('RGB',(W,H),CLOUD),mask=m.point(lambda v:int(v*.60*alpha)));return im
def card():
    im=Image.new('RGB',(W,H),CHAR);d=ImageDraw.Draw(im);h=sum(c[4] for c in CARD)+22;y=(H-h)/2
    for t,w,s,c,dy in CARD:
        y+=dy;f=font(s,w);l,_,r,_=f.getbbox(t);assert r-l<=W-2*96,(t,r-l);d.text(((W-(r-l))/2-l,y),t,font=f,fill=c)
    return im
if __name__=='__main__':
    if sys.argv[1]=='card':card().save(sys.argv[2])
    else:label(Image.open(sys.argv[2])).save(sys.argv[3])
