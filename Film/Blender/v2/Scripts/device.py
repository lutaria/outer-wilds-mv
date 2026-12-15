import bpy,os,time
def setup(width,samp,denoise=True):
 s=bpy.context.scene
 s.render.engine='CYCLES'
 p=bpy.context.preferences.addons['cycles'].preferences
 p.compute_device_type='CUDA';p.refresh_devices()
 for x in p.devices:x.use=x.type=='CUDA'
 print('Render:',[(x.type,x.name,x.use) for x in p.devices],flush=True)
 s.cycles.device='GPU';s.cycles.samples=samp;s.cycles.use_denoising=denoise;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_use_gpu=True;s.cycles.denoising_prefilter='FAST';s.cycles.use_adaptive_sampling=False
 s.cycles.max_bounces=1;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=1;s.cycles.use_animated_seed=False
 s.render.use_persistent_data=True;s.render.use_compositing=False;s.render.resolution_percentage=100
 s.render.resolution_x=width;s.render.resolution_y=width*9//16;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=97
 s.render.fps=30;s.render.fps_base=1
 return s
if __name__=='__main__':
 for w,n,denoise in [(384,1,False),(1280,4,True),(1920,5,True)]:
  s=setup(w,n,denoise);s.render.filepath=os.getcwd()+f'/Temp/bench{w}_';s.frame_start=31;s.frame_end=36
  t=time.time();bpy.ops.render.render(animation=True);print('BENCH',w,(time.time()-t)/6,flush=True)
