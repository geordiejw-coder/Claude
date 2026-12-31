"""Cycles + OpenImageDenoise renderer.
 python render.py still  OUT f1,f2,.. [scale%] [spp]      verification frames
 python render.py frames OUT a b [scale%] [spp] [stride offset]   every (shot,frame) job in output range a..b, resumable"""
import bpy, sys, os, time
from plan import *
import animate_camera as ac
from scene import FINAL
BASE_EXP=1.9
def setup(scale=100,spp=16,mb=True):
    bpy.ops.wm.open_mainfile(filepath=FINAL);s=bpy.context.scene;r=s.render;c=s.cycles
    r.resolution_x,r.resolution_y,r.resolution_percentage=W,H,scale;r.fps=FPS;r.use_persistent_data=True;r.film_transparent=False
    c.device='CPU';c.samples=spp;c.use_adaptive_sampling=False;c.use_light_tree=False   # adaptive stopping left speckle that OIDN preserved; fixed counts are cleaner
    c.max_bounces=8;c.diffuse_bounces=0;c.glossy_bounces=3;c.transmission_bounces=4;c.transparent_max_bounces=24;c.sample_clamp_indirect=1.;c.sample_clamp_direct=0;c.caustics_reflective=False;c.caustics_refractive=False;c.blur_glossy=.3
    c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='FAST';c.denoising_quality='HIGH'
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    r.use_motion_blur=mb;r.motion_blur_shutter=.2;r.image_settings.file_format='PNG';r.image_settings.compression=20
    # one camera action per shot
    for i in range(len(ac.SHOTS)):
        a,b=ac.shot_range(i);cam=bpy.data.objects.new(f'cam{i}',s.camera.data);s.collection.objects.link(cam)
        for f in range(a-1,b+2):
            ac.apply(cam,i,min(max(f,a-5),b+5));cam.keyframe_insert('location',frame=f);cam.rotation_mode='XYZ';cam.keyframe_insert('rotation_euler',frame=f)
    return s
def shoot(s,i,f,path):
    s.camera=bpy.data.objects[f'cam{i}'];s.frame_set(f);s.view_settings.exposure=BASE_EXP+ac.EXPOSURE[ac.SHOTS[i][0]];tmp=path+'.part.png';s.render.filepath=tmp;bpy.ops.render.render(write_still=True);os.replace(tmp,path)
if __name__=='__main__':
    mode,out=sys.argv[1:3];os.makedirs(out,exist_ok=True)
    if mode=='still':
        fr=[int(q) for q in sys.argv[3].split(',')];s=setup(int((sys.argv+['']*9)[4] or 50),int((sys.argv+['']*9)[5] or 32))
        for f in fr:
            i=max(ac.layers(f),key=lambda q:q[1])[0];t=time.time();shoot(s,i,f,os.path.join(out,f'f{f:04d}.png'));print('frame',f,'%.1fs'%(time.time()-t),flush=True)
    else:
        a,b=int(sys.argv[3]),int(sys.argv[4]);x=sys.argv[5:];s=setup(int(x[0]) if x else 100,int(x[1]) if len(x)>1 else 16);st,of=(int(x[2]),int(x[3])) if len(x)>3 else (1,0)
        todo=[(i,f) for i,f in ac.jobs() if a<=f<b][of::st];t0=time.time();k=0
        for i,f in todo:
            p=os.path.join(out,f's{i}_{f:04d}.png')
            if os.path.exists(p):continue
            shoot(s,i,f,p);k+=1;print(f'{k}/{len(todo)} s{i} f{f} avg {(time.time()-t0)/k:.1f}s',flush=True)
