"""Download + cache CC0 assets (Poly Haven, ambientCG) into assets/. Re-running only fetches what is missing.
 python scripts/fetch_assets.py [models|textures|acg|hdri ...]      sources and licence are written to assets/SOURCES.json"""
import json, os, sys, urllib.request, zipfile, io, hashlib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.paths import ASSETS as A
UA={'User-Agent':'asset-fetch/1.0'}          # generic on purpose: nothing about the project or its owner is sent
LIST=json.load(open(os.path.join(A,'assets.json')))
def get(u,tries=4):
    for t in range(tries):
        try:return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read()
        except Exception as e:
            err=e;import time;time.sleep(1.5*(t+1))
    raise RuntimeError(f'{u}: {err}')
def put(u,p,md5=None):
    if os.path.exists(p) and os.path.getsize(p):return 0
    d=get(u)
    if md5 and hashlib.md5(d).hexdigest()!=md5:raise RuntimeError('checksum mismatch '+u)
    os.makedirs(os.path.dirname(p),exist_ok=True);open(p+'.part','wb').write(d);os.replace(p+'.part',p);return len(d)
def ph(i):return json.loads(get('https://api.polyhaven.com/files/'+i))
def model(e):
    i,res=(e.split('@')+['1k'])[:2];f=ph(i)['blend'];r=f.get(res) or f[sorted(f)[0]];b=r['blend'];d=os.path.join(A,'models',i)
    n=put(b['url'],os.path.join(d,i+'.blend'),b.get('md5'))
    for rel,q in b.get('include',{}).items():n+=put(q['url'],os.path.join(d,rel),q.get('md5'))
    return i,n
MAPS={'color':('Diffuse','diffuse','col','coll1','Color'),'rough':('Rough','rough'),'normal':('nor_gl',),'ao':('AO','ao'),'disp':('Displacement','disp')}
def tex(e):
    i,res=(e.split('@')+['2k'])[:2];f=ph(i);n=0
    for k,names in MAPS.items():
        for m in names:
            if m in f:
                r=f[m].get(res) or f[m][sorted(f[m])[-1]];q=r.get('jpg') or r.get('png');n+=put(q['url'],os.path.join(A,'textures',i,k+os.path.splitext(q['url'])[1]),q.get('md5'));break
    return i,n
def acg(e):
    i,res=(e.split('@')+['2K'])[:2];d=os.path.join(A,'textures',i)
    if os.path.exists(os.path.join(d,'color.jpg')):return i,0
    z=zipfile.ZipFile(io.BytesIO(get(f'https://ambientcg.com/get?file={i}_{res}-JPG.zip')));os.makedirs(d,exist_ok=True);n=0
    for m in z.namelist():
        for k,s in dict(color='_Color',rough='_Roughness',normal='_NormalGL',ao='_AmbientOcclusion',disp='_Displacement',metal='_Metalness',opacity='_Opacity').items():
            if m.endswith(s+'.jpg'):b=z.read(m);n+=len(b);open(os.path.join(d,k+'.jpg'),'wb').write(b)
    return i,n
def hdri(e):
    i,res=(e.split('@')+['4k'])[:2];q=ph(i)['hdri'][res]['hdr'];return i,put(q['url'],os.path.join(A,'hdris',i+'.hdr'),q.get('md5'))
if __name__=='__main__':
    want=sys.argv[1:] or list(LIST);fn=dict(models=model,textures=tex,acg=acg,hdri=hdri);bad=[];tot=0
    with ThreadPoolExecutor(8) as ex:
        jobs=[(k,e,ex.submit(fn[k],e)) for k in want for e in LIST[k]]
        for k,e,j in jobs:
            try:i,n=j.result();tot+=n
            except Exception as x:bad.append(f'{k}:{e} {x}')
    json.dump({'licence':'CC0 1.0 (public domain)','polyhaven':LIST.get('models',[])+LIST.get('textures',[])+LIST.get('hdri',[]),'ambientcg':LIST.get('acg',[])},open(os.path.join(A,'SOURCES.json'),'w'),indent=1)
    print('assets',len(jobs),'downloaded MB %.0f'%(tot/1e6),'failed',bad);sys.exit(bool(bad))
