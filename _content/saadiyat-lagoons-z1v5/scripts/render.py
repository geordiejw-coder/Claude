"""Resumable draft renderer: every frame is its own PNG, finished frames are skipped, a crash costs one frame.
 python scripts/render.py live|slab|bare|living|kitchen|master|dusk OUT [--frame-start a --frame-end b --step n --size 1080x1920 --spp 20]
 --live-rooms   path-trace living / kitchen / master fully live instead of using the pre-calculated light (final quality; use with a GPU)
 --adaptive 0.01   stop sampling a pixel once its noise is below this level; --spp is then the maximum. Off by default (draft)"""
import argparse,time
from film import *
FILE=dict(living='lit_day.blend',kitchen='lit_day.blend',master='lit_master.blend')      # every other shot, and --live-rooms, uses film.blend
RANGE=dict(SHOTS,slab=(79,89),bare=(105,114))          # slab / bare = the live take without the first floor / without turf and paving, for soft reveals
VARIANT=dict(slab=('slab','ff'),bare=('turf','fill','flat'))
LIVE=('live','dusk','slab','bare');ROOMS=('living','kitchen','master')
def setup(shot,spp,size,live_rooms=False,adaptive=0.):
    deep=live_rooms and shot in ROOMS;lit=shot in ROOMS and not deep
    load(FILE[shot] if lit else 'film.blend');settings(spp,0.);s=bpy.context.scene;r=s.render;c=s.cycles;r.resolution_x,r.resolution_y=size;c.use_adaptive_sampling=adaptive>0;c.adaptive_threshold=adaptive;c.adaptive_min_samples=32
    c.max_bounces=9 if deep else 7 if lit else 6;c.diffuse_bounces=6 if deep else 0 if lit else 4 if shot=='dusk' else 3;c.glossy_bounces=3 if shot in ROOMS else 2;c.transmission_bounces=4;c.transparent_max_bounces=20;c.denoising_prefilter='ACCURATE' if adaptive>0 else 'FAST'
    r.use_motion_blur=True;r.motion_blur_shutter=.35;r.image_settings.compression=20;return s
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('shot');p.add_argument('out');p.add_argument('--frame-start',type=int);p.add_argument('--frame-end',type=int);p.add_argument('--step',type=int,default=1);p.add_argument('--size',default='1080x1920');p.add_argument('--spp',type=int,default=20);p.add_argument('--live-rooms',action='store_true');p.add_argument('--adaptive',type=float,default=0.);a=p.parse_args()
    lo,hi=RANGE[a.shot];lo=a.frame_start if a.frame_start is not None else lo;hi=a.frame_end if a.frame_end is not None else hi;a.out=os.path.abspath(a.out);os.makedirs(a.out,exist_ok=True);todo=[f for f in range(lo,hi,a.step) if not os.path.exists(f'{a.out}/{a.shot}_{f:04d}.png')]
    if not todo:print('nothing to do');sys.exit()
    s=setup(a.shot,a.spp,tuple(map(int,a.size.split('x'))),a.live_rooms,a.adaptive);sh=a.shot
    vw='live' if sh in VARIANT else sh
    deep=a.live_rooms and sh in ROOMS
    if sh in LIVE or deep:state(vw)
    key_camera(lo,hi,vw);t0=time.time()
    for i,f in enumerate(todo):
        if vw=='live' or deep and vw!='master':b=beat(f,vw);build(b);door(b)
        if sh in VARIANT:
            for n,q in ROLE.items():
                if q[0] in VARIANT[sh]:bpy.data.objects[n].hide_render=True
        s.frame_set(f);camera(beat(f,vw),vw);look(beat(f,vw),vw);q=f'{a.out}/{sh}_{f:04d}.png';s.render.filepath=q+'.part.png';bpy.ops.render.render(write_still=True);os.replace(q+'.part.png',q);print(f'FRAME {sh} {f} {i+1}/{len(todo)} avg {(time.time()-t0)/(i+1):.1f}s',flush=True)
