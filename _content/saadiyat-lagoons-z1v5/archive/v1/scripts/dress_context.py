"""After the light bake: swap three groups of sparse context shrubs that the camera sees against open sky
(west boundary, seen from the stairs; the row against the far garden wall and distant trees, seen from the master bedroom) for foliage with a solid
core and trunks. New geometry stays inside the old envelope, so the baked interior light is unaffected; its own
irradiance is copied from the shrubs it replaces.
usage: python dress_context.py     (run once after bake_light.py; rebuilds from gi.npy state in villa_lit.blend)"""
import bpy, os, numpy as np
from scipy.spatial import cKDTree
from plan import *
from lib import Model
from scene import FINAL, to_mesh
def get(me,n,k,dom=3):
    x=np.empty(len(n)*dom,np.float32);n.foreach_get(k,x);return x.reshape(-1,dom)
def foliage(M,x,y,prof,n,l,g,core,sx=1.,sy=1.):
    """lathe core (inset) covered by overlapping leaves; prof=[(radius,height)..] bottom to top"""
    p=np.array(prof,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    M.lathe(core,[(max(r-.6*l,0),z-(.6*l if i==len(p)-1 else 0)) for i,(r,z) in enumerate(p)],(x,y,0),28,sx=sx,sy=sy)
    w=np.interp(np.linspace(0,s[-1],200),s,p[:,0])+.02;u=np.interp(g.random(n),np.cumsum(w)/w.sum(),np.linspace(0,s[-1],200));a=g.random(n)*6.2832
    r=np.interp(u,s,p[:,0]);z=np.interp(u,s,p[:,1]);dr=np.gradient(p[:,0],s);dz=np.gradient(p[:,1],s);nr,nz=np.interp(u,s,dz),-np.interp(u,s,dr)
    lump=1+.10*np.sin(3*a+x*2.1+z*2.3)+.07*np.sin(5*a+y*1.7-z*3.1);k=(r*lump+l*(g.random(n)-.75))
    N=np.stack([np.cos(a)*nr,np.sin(a)*nr,nz],1);C=np.stack([x+np.cos(a)*k*sx,y+np.sin(a)*k*sy,z+l*(g.random(n)-.6)],1)
    D=g.normal(size=(n,3))*.7+N*.35+(0,0,.25)
    M.leaves('leaf' if g.random()<.5 else 'leaf_dark',C,D,N+g.normal(size=(n,3))*.35,l*(.7+.6*g.random(n)),l*.55)
def main():
    bpy.ops.wm.open_mainfile(filepath=FINAL);assert 'ctx_leaf' not in bpy.data.objects,'already dressed: re-run bake_light.py finalize first'
    g=np.random.default_rng(41);old=[];far=[]
    for k in ('leaf','leaf_dark'):
        me=bpy.data.objects[k].data;V=get(me,me.vertices,'co');L=V[:len(V)//4*4].reshape(-1,4,3);c=L.mean(1);assert len(V)%4==0
        west=(c[:,0]<-1.2)&(c[:,1]>7)&(c[:,1]<31.5);dist=c[:,1]>60;bed=(c[:,1]>41.2)&(c[:,1]<42.79)&(c[:,2]<1.8)&(c[:,0]>-7.5)&(c[:,0]<31.);hit=west|dist|bed;west|=bed
        G=get(me,me.attributes['GI'].data,'color',4).reshape(-1,4,4)[:,0,:3];old.append((c[west],G[west],c[dist],G[dist]))
        if k=='leaf_dark':far=c[dist].reshape(-1,260,3).mean(1)
        L[hit]=(0,0,-30);me.vertices.foreach_set('co',V.ravel());me.update();print(k,'west',west.sum(),'far',dist.sum())
    WC,WG,DC,DG=(np.concatenate([o[i] for o in old]) for i in range(4));print('west top',WC[:,2].max(),'far trees',len(far))
    core=bpy.data.materials.new('ctx_core');core.use_nodes=True;b=core.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.012,.024,.007,1);b.inputs['Roughness'].default_value=1;b.inputs['Specular IOR Level'].default_value=0
    M=Model()
    for i in range(23):
        h=3.0+.45*g.random();r=.74+.08*g.random();foliage(M,-2.75+g.normal()*.06,8.2+i*.98,[(r*.86,-.3),(r,.7),(r,h-.75),(r*.82,h-.25),(r*.45,h),(.02,h+.05)],8000,.13,g,'ctx_core')
    for x in np.arange(-6,30,.85):
        r=.46+.06*g.random();h=.75+.4*g.random();foliage(M,x+g.normal()*.08,42.25,[(r*.7,-.3),(r,.05),(r*.85,h-.2),(r*.5,h),(.02,h+.04)],1500,.10,g,'ctx_core')
    for x,y,_ in far:
        r=1.5+.4*g.random();h=4.0+1.5*g.random();M.tube('trunk',[(x,y,-.3),(x+.05,y,1.0),(x,y+.05,2.2)],.11,8)
        foliage(M,x,y,[(.1,1.3),(r*.7,1.6),(r,2.4),(r*.95,h-1.2),(r*.6,h-.4),(.03,h)],2200,.26,g,'ctx_core')
    P=np.concatenate(M.PP);tw,td=cKDTree(WC),cKDTree(DC)
    for k,a in M.m.items():
        me=to_mesh('ctx_'+k,a);me.materials.append(core if k=='ctx_core' else bpy.data.objects[k].data.materials[0]);o=bpy.data.objects.new('ctx_'+k,me);bpy.context.scene.collection.objects.link(o)
        p=P[np.concatenate(a.pid)];gi=np.where((p[:,1]<60)[:,None],WG[tw.query(p,k=24)[1]].mean(1),DG[td.query(p,k=24)[1]].mean(1))
        x=np.ones((len(p),4),np.float32);x[:,:3]=gi*.7;me.attributes.new('GI','FLOAT_COLOR','POINT').data.foreach_set('color',x.ravel());print('ctx',k,len(p))
    tmp=FINAL+'.tmp.blend';bpy.ops.wm.save_as_mainfile(filepath=tmp,compress=False);os.replace(tmp,FINAL)
if __name__=='__main__':main()
