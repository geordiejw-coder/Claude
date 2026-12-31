"""python scripts/still.py OUTDIR scale% spp name[,name..]  – hero stills from blend/look.blend"""
import sys,time;from lookdev import *
if __name__=='__main__':
    out,sc,spp,names=os.path.abspath(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sorted(sys.argv[4].split(','),key=lambda n:n=='qa_01_dollhouse');   # the cutaway changes geometry: always last
    load('look.blend');settings(spp,.03 if spp>=96 else .05);s=bpy.context.scene;s.render.resolution_percentage=sc;os.makedirs(out,exist_ok=True)
    for n in names:
        dress(n);t=time.time();s.render.filepath=os.path.join(out,n+'.png');bpy.ops.render.render(write_still=True);print('STILL',n,'%.0fs'%(time.time()-t),flush=True)
