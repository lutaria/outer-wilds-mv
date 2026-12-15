"""Create/reopen a Blender 4.5 VSE project. Files are project-relative."""
import bpy,sys,os,json,math,csv
from pathlib import Path
d=Path.cwd()
sys.path.insert(0,str(d/'Scripts'))
from cut import shots,F
test='--test' in sys.argv
res=(480,270) if test else (1920,1080)
mp=d/('QA/Previs.blend' if test else 'out-wilds-mv-v2.blend')
folder=d/'Renders'/('pre' if test else 'grade')
audio=d/'Audio/Answer.wav'
def relative(filepath):return '//'+os.path.relpath(str(filepath),str(mp.parent))
if '--check' not in sys.argv:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.preferences.filepaths.save_version=0
 s=bpy.context.scene;s.name='信号抵达之后  /  Return Wave'
 s.frame_start=1;s.frame_end=F;s.render.fps=30;s.render.fps_base=1;s.render.resolution_x,s.render.resolution_y=res;s.render.resolution_percentage=100
 s.view_settings.view_transform='Standard';s.view_settings.look='None';s.view_settings.exposure=0;s.view_settings.gamma=1
 s.render.use_sequencer=True;s.render.use_compositing=False;s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.constant_rate_factor='PERC_LOSSLESS';s.render.ffmpeg.audio_codec='AAC';s.render.ffmpeg.audio_channels='STEREO';s.render.ffmpeg.audio_mixrate=48000;s.render.ffmpeg.audio_bitrate=256;s.render.filepath=relative(d/'Output'/'VSE_review')
 seq=s.sequence_editor_create()
 for n,m in shots.items():
  src=folder/n;files=sorted(src.glob('*.jpg'))
  assert [f.name for f in files]==[f'{i:04}.jpg'for i in range(1,m['n']+1)],n
  z=seq.strips.new_image(m['id']+' · '+n,str(files[0]),channel=2,frame_start=m['start'])
  for f in files[1:]:z.elements.append(f.name)
  z.directory=relative(src)+'/';z.frame_final_duration=m['n'];z.channel=2;z.color_tag='COLOR_%02d'%m['ch']
  z['source']=relative(d/f'Scenes/{n}.blend');z['direction']=m['action'];z['camera']=m['camera']
  s.timeline_markers.new(m['id']+' '+n,frame=m['start'])
  assert z.frame_final_end==m['end']+1,(n,z.frame_final_end)
 a=seq.strips.new_sound('ANSWER  •  48 kHz',str(audio),channel=1,frame_start=1);a.sound.filepath=relative(audio);a.volume=1;a.show_waveform=True
 s.sync_mode='AUDIO_SYNC';s.frame_set(1)
 if 'Video Editing' in bpy.data.workspaces:bpy.context.window.workspace=bpy.data.workspaces['Video Editing']
 else:
  largest=max(bpy.context.screen.areas,key=lambda a:a.width*a.height);largest.type='SEQUENCE_EDITOR';largest.spaces.active.view_type='SEQUENCER_PREVIEW'
 bpy.ops.wm.save_as_mainfile(filepath=str(mp),relative_remap=False,compress=True)
 # Blender keeps a second audio path on the strip. Set both relative to the saved file.
 bpy.ops.file.make_paths_relative()
 bpy.ops.wm.save_as_mainfile(filepath=str(mp),relative_remap=False,compress=True)
bpy.ops.wm.open_mainfile(filepath=str(mp))
paths=bpy.utils.blend_paths(absolute=False,packed=False)
assert paths.count(relative(audio))==2 and all(f.startswith('//') and Path(bpy.path.abspath(f)).is_file() for f in paths)
s=bpy.context.scene;se=s.sequence_editor;aa=list(se.strips);errs=[];allframes=0
for n,m in shots.items():
 z=se.strips.get(m['id']+' · '+n)
 assert z and z.frame_final_start==m['start'] and z.frame_final_end==m['end']+1 and z.frame_final_duration==m['n'] and z.channel==2 and not z.mute,n
 assert Path(bpy.path.abspath(z['source'])).is_file()
 assert len(z.elements)==m['n']
 for i,el in enumerate(z.elements):
  fp=Path(bpy.path.abspath(z.directory))/el.filename
  if not fp.is_file() or el.filename!=f'{i+1:04}.jpg':errs.append([n,i])
  allframes+=1
a=next(q for q in aa if q.type=='SOUND')
assert Path(bpy.path.abspath(a.sound.filepath)).samefile(audio)
assert a.frame_final_start==1 and a.frame_final_end==F+1 and not a.mute and a.volume==1
assert not errs and allframes==F and len(aa)==73
data={'blender':bpy.app.version_string,'file':str(mp.name),'strips':len(aa),'images':allframes,'errors':errs,'audio':a.sound.filepath,'sound_in':a.frame_final_start,'sound_end_exclusive':a.frame_final_end,'fps':s.render.fps,'resolution':res,'markers':len(s.timeline_markers)}
print('VALID',data,flush=True)
json.dump(data,open(d/('QA/MasterTest.json' if test else 'QA/Master.json'),'w'),indent=1)
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.resolution_percentage=100
for f in [24,1441,5186,6127,7675,8236]:
 s.frame_set(f);s.render.filepath=str(d/'QA'/('editor_pre' if test else 'editor')/f'{f}.png');bpy.ops.render.render(write_still=True)
