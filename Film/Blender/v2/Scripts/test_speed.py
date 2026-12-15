import bpy,sys,os,time
sys.path.insert(0,os.path.abspath('Scripts'))
from device import setup
for m in bpy.data.materials:m.cycles.emission_sampling='NONE'
for w,n,d in [(448,2,False),(1920,4,True),(1920,8,True)]:
 s=setup(w,n,d);s.cycles.max_bounces=0;s.render.image_settings.quality=95
 s.render.filepath=os.getcwd()+f'/Temp/fast{w}_{n}_';s.frame_start=31;s.frame_end=37
 t=time.time();bpy.ops.render.render(animation=True);print('BENCH',w,(time.time()-t)/7,flush=True)
