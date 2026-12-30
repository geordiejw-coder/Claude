"""Resumable draft renderer: every frame is its own PNG, finished frames are skipped, a crash costs one frame.
 python render.py live|living|kitchen|master|dusk OUT [--frame-start a --frame-end b --step n --size 720x1280 --spp 20]"""
import argparse,time
from film import *
FILE=dict(live='film_locked.blend',living='lit_day.blend',kitchen='lit_day.blend',master='lit_master.blend',dusk='film_locked.blend',slab='film_locked.blend',bare='film_locked.blend')          # slab / bare = the live take without the first floor / without turf and paving, for soft reveals
RANGE=dict(SHOTS,slab=(79,89),bare=(105,114))
VARIANT=dict(slab=('slab','ff'),bare=('turf','fill','flat'))
LIVE=('live','dusk','slab','bare')
def setup(shot,spp,size):
    load(FILE[shot]);settings(spp,0.);s=bpy.context.scene;r=s.render;c=s.cycles;r.resolution_x,r.resolution_y=size;c.use_adaptive_sampling=False;c.max_bounces=6 if shot in LIVE else 7;c.diffuse_bounces=(4 if shot=='dusk' else 3) if shot in LIVE else 0;c.glossy_bounces=2 if shot in LIVE else 3;c.transmission_bounces=4;c.transparent_max_bounces=20;c.denoising_prefilter='FAST'
    r.use_motion_blur=True;r.motion_blur_shutter=.35;r.image_settings.compression=20;return s
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('shot');p.add_argument('out');p.add_argument('--frame-start',type=int);p.add_argument('--frame-end',type=int);p.add_argument('--step',type=int,default=1);p.add_argument('--size',default='720x1280');p.add_argument('--spp',type=int,default=20);a=p.parse_args()
    lo,hi=RANGE[a.shot];lo=a.frame_start if a.frame_start is not None else lo;hi=a.frame_end if a.frame_end is not None else hi;os.makedirs(a.out,exist_ok=True);todo=[f for f in range(lo,hi,a.step) if not os.path.exists(f'{a.out}/{a.shot}_{f:04d}.png')]
    if not todo:print('nothing to do');sys.exit()
    s=setup(a.shot,a.spp,tuple(map(int,a.size.split('x'))));sh=a.shot
    vw='live' if sh in VARIANT else sh
    if sh in LIVE:state(vw)
    key_camera(lo,hi,vw);t0=time.time()
    for i,f in enumerate(todo):
        if vw=='live':b=beat(f,vw);build(b);door(b)
        if sh in VARIANT:
            for n,q in ROLE.items():
                if q[0] in VARIANT[sh]:bpy.data.objects[n].hide_render=True
        s.frame_set(f);camera(beat(f,vw),vw);look(beat(f,vw),vw);q=f'{a.out}/{sh}_{f:04d}.png';s.render.filepath=q+'.part.png';bpy.ops.render.render(write_still=True);os.replace(q+'.part.png',q);print(f'FRAME {sh} {f} {i+1}/{len(todo)} avg {(time.time()-t0)/(i+1):.1f}s',flush=True)
