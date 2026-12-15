import bpy,sys,time,os
from pathlib import Path
sys.path.insert(0,os.path.abspath('Scripts'))
from device import setup
from cut import shots
D=Path.cwd()
args=sys.argv[sys.argv.index('--')+1:];mode=args.pop(0)
for name in args:
 path=D/f'Scenes/{name}.blend'
 if not path.exists():raise FileNotFoundError(path)
 m=shots[name];N=m['n'];t=time.time()
 bpy.ops.wm.open_mainfile(filepath=str(path))
 w,n,d={'board':(640,4,True),'pre':(480,2,True),'raw':(1920,bpy.context.scene.cycles.samples,True),'look':(1120,7,True)}[mode]
 s=setup(w,n,d);s.cycles.max_bounces=1 if name=="water" else 0;s.render.image_settings.quality=96 if mode!='pre' else 87
 if mode in ['board','look']:
  for x in map(float,os.environ.get('AT','0.52').split(',')):
   fr=round(x*(N-1))+1;s.frame_set(fr);s.render.filepath=str(D/f'QA/{mode}/{m["id"]}_{name}_{fr:03}.jpg');bpy.ops.render.render(write_still=True)
 else:
  out=D/f'Renders/{mode}/{name}';out.mkdir(parents=True,exist_ok=True)
  s.render.filepath=str(out)+'/'
  s.render.use_overwrite=False;s.render.use_placeholder=False
  if not all((out/f'{j:04}.jpg').exists()for j in range(1,N+1)):bpy.ops.render.render(animation=True)
 print('FINISHED',name,mode,round(time.time()-t,3),N,flush=True)
