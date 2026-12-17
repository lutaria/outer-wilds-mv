"""Conform one 24p native sequence and add only typography/coordinate plates afterwards."""
from prep import *
import subprocess as sp,shutil,xml.etree.ElementTree as ET,os
import numpy as np,copy
sys.path.insert(0,str(W/'Scripts/deps'))
from PIL import Image
import cairosvg
from io import BytesIO
D=json.loads((E/'Finish.json').read_text());O=W/'Output';REELS=E/'Reels';REELS.mkdir(exist_ok=True)
def run(*args):
 sp.run(['ffmpeg','-nostdin','-y','-hide_banner','-loglevel','error','-filter_threads','3','-filter_complex_threads','3',*map(str,args)],check=True)
def stats(path):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=index,width,height,codec_name,r_frame_rate,nb_frames,duration,profile,channels,sample_rate:stream_disposition=default','-of','json',str(path)]))['streams']
def subtime(t):
 z=round(t*100);return f'{z//360000}:{z//6000%60:02d}:{z//100%60:02d}.{z%100:02d}'
def titles():
 s="""[Script Info]
Title: 信号抵达之后
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Main,Noto Sans SC,38,&H00E7F6FF,&H00E7F6FF,&H76160E08,&H750D0D07,0,0,0,0,100,100,1.3,0,1,1.8,2.1,7,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
 for a,b,x,y,fs,t in D['titles']:
  s+='Dialogue: 0,'+subtime(a)+','+subtime(b)+',Main,,0,0,0,,{\\pos(%s,%s)\\fs%s\\fad(260,330)\\blur0.38}'%(x,y,fs)+t+'\n'
 (E/'Titles.ass').write_text(s,encoding='utf-8-sig')
def glyphs():
 svg=(W.parents[2]/'Reference/Shot-References/Nomai-Coordinates.svg').read_bytes()
 assert hashlib.sha256(svg).hexdigest()=='99074c6835bc98928b610627265707ab4f9b0557d76a9fcc5c94f2ea2c0f4566'
 out=[]
 for item in D['coordinates']:
  for j in range(3):
   tree=ET.fromstring(svg)
   g=tree[0]
   assert len(g)==3
   for i,obj in enumerate(list(g)):
    if i!=j:g.remove(obj)
   # Rasterize the original three geometries with a restrained luminous edge matching the brass bezel.
   tree.remove(g)
   for width,color,opacity in D['readout']:
    layer=copy.deepcopy(g)
    layer.set('stroke',color);layer.set('stroke-opacity',str(opacity));layer.set('stroke-width',str(width))
    if width>.125:layer.set('stroke-linejoin','round');layer.set('stroke-linecap','round')
    tree.append(layer)
   w=round(item['width']*1920);h=round(w*.4)
   name=E/f"{item['shot']}-coord{j+1}.png"
   cairosvg.svg2png(bytestring=ET.tostring(tree),output_width=w,output_height=h,write_to=str(name))
   x,y=item['center'];out.append((name,round(x*1920-w/2),round(y*1080-h/2),item['steps'][j],item['until']))
 return out
def validate(rws):
 for i,row in enumerate(rws):
  assert row['raw'] and (W/row['raw']).is_file(),row['shot']
  manifest=json.loads((W/row['run']).read_text())
  assert any(c['seed']==int(row['seed']) and c['file']==Path(row['raw']).name for c in manifest['clips'])
  assert 0<=int(row['in_src'])<int(row['out_src'])<=120
  assert int(row['out_src'])-int(row['in_src'])==int(row['out24'])-int(row['in24'])
  assert int(row['in24'])==(int(rws[i-1]['out24']) if i else 0)
  assert int(row['first30'])==(int(rws[i-1]['last30'])+1 if i else 1)
 assert int(rws[-1]['out24'])==D['total24'] and int(rws[-1]['last30'])==D['total30']
def local_grade(r):
 # Dim only the light of the second and third already moving seal until each latch engages.
 # Source and geometry remain untouched. Parameters are in clip-local native frames.
 filters=[]
 for area in D.get('localized',{}).get(r['shot'],[]):
  x,y=area['center'];a,b=area['fade_in'],area['show']
  fields=[]
  for ch,base in [('lum',16),('cb',128),('cr',128)]:
   radius=f'(pow((X/SW-{x})/58,2)+pow((Y/SH-{y})/56,2))'
   mask=f'clip((1-{radius})*1.65,0,1)*clip((N-{a})*.5,0,1)*clip(({b}-N)*.5,0,1)'
   if ch=='lum':
    fields.append(f"lum='lum(X,Y)-max(0,lum(X,Y)-50)*0.944*{mask}'")
   else:
    fields.append(f"{ch}='{base}+({ch}(X,Y)-{base})*(1-0.86*{mask})'")
  filters.append('geq='+':'.join(fields)+":enable='between(n,%d,%d)'"%(a,b))
 # Stagger the extinction of the practical lights on the reverse angle.
 for area in D.get('relight',{}).get(r['shot'],[]):
  x,y=area['center'];b=area['dim']
  fields=[]
  for ch,gain in [('lum',154),('cb',4),('cr',-65)]:
   radius=f'(pow((X/SW-{x}+.5*max(0,N-19))/11,2)+pow((Y/SH-{y}+.13*(N-12))/11,2))'
   mask=f'(.77*exp(-1.4*{radius})+.23*exp(-.24*{radius}))*clip((N-11)*.5,0,1)*clip(({b}-N)*.5,0,1)'
   fields.append(f"{ch}='{ch}(X,Y)+({gain})*{mask}'")
  filters.append('geq='+':'.join(fields)+":enable='between(n,12,%d)'"%b)
 return ''.join(f+',' for f in filters)
def reel(r,dst=None,force=False):
 p=dst or REELS/(r['shot']+'.mkv');s=p.with_suffix('.sha256')
 vf='trim=start_frame='+r['in_src']+':end_frame='+r['out_src']+',settb=expr=1/24,setpts=N,'+local_grade(r)+D[r['fit']]+',setsar=1,'+D['grade'][r['color']]+',format=yuv420p'
 sha=hashlib.sha256((W/r['raw']).read_bytes()+vf.encode()).hexdigest()
 if not force and p.exists() and s.exists() and s.read_text()==sha:return p
 run('-i',W/r['raw'],'-map','0:v:0','-an','-vf',vf,'-c:v','ffv1','-level','3','-threads','3','-r','24',p)
 s.write_text(sha);return p
def assembly(rws):
 parts=[reel(r) for r in rws]
 con=E/'sequence.ffconcat'
 con.write_text('ffconcat version 1.0\n'+''.join("file '"+str(p.relative_to(E))+"'\nduration %.10f\n"%((int(r['out24'])-int(r['in24']))/24) for p,r in zip(parts,rws)))
 run('-f','concat','-safe','0','-i',con,'-map','0:v:0','-an','-vf','settb=expr=1/24,setpts=N','-c:v','ffv1','-threads','3','-r','24',E/'Master24.mkv')
def composite(preview=False):
 titles();items=glyphs()
 inputs=['-i',E/'Master24.mkv']
 for p,*_ in items:inputs+=['-i',p]
 inputs+=['-i',W/'Audio/Mix.wav']
 chain='[0:v]settb=expr=1/24,setpts=N,'+D['master']+'[v0];'
 for j,(p,x,y,a,b) in enumerate(items):
  chain+=f"[v{j}][{j+1}:v]overlay=x={x}:y={y}:eof_action=repeat:enable='gte(n,{int(np.ceil(a*24-1.e-6))})*lt(n,{int(np.ceil(b*24-1.e-6))})'[v{j+1}];"
 chain+=f"[v{len(items)}]ass=filename='{E/'Titles.ass'}'"
 chain+=',scale=1280:720:flags=lanczos,format=yuv420p[master]' if preview else ',settb=expr=1/24,setpts=N,fps=fps=30:start_time=0:round=near:eof_action=round,format=yuv420p[master]'
 (E/('preview.ffgraph' if preview else 'final.ffgraph')).write_text(chain)
 out=Q/'Motion-review.mp4' if preview else O/'out-wilds-mv-v2.mp4'
 run(*inputs,'-filter_complex',chain,'-map','[master]','-map',f'{len(items)+1}:a:0','-t','280','-c:v','libx264','-profile:v','high','-preset','fast' if preview else 'medium','-crf','17' if preview else '15','-threads','5','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-fps_mode','cfr','-c:a','aac','-profile:a','aac_low','-b:a','256k','-ar','48000','-ac','2','-disposition:a:0','default','-metadata','title=信号抵达之后','-movflags','+faststart',out)
 v,a=stats(out);assert int(v['nb_frames'])==(6720 if preview else 8400) and a['profile']=='LC' and a['disposition']['default']==1
 if not preview:
  run('-i',out,'-i',W/'Audio/Mix.wav','-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','pcm_s16le','-disposition:a:0','default','-movflags','+faststart',O/'out-wilds-mv-v2-PCM.mov')
  run('-i',W/'Audio/Mix.wav','-c:a','libmp3lame','-b:a','320k','-metadata','title=信号抵达之后','-metadata','artist=Andrew Prahlow · MikoWorks · 非官方改编',O/'out-wilds-mv-v2.mp3')
  (O/'Stills').mkdir(exist_ok=True)
  for n,t in [('Home',2.2),('Letter',162.3),('Coordinates',206.21),('Eye',215),('Encore',242.8),('Light',268)]:
   run('-ss',t,'-i',out,'-frames:v','1','-update','1',O/'Stills'/(n+'.png'))
def retest(rws,sid):
 r=next(x for x in rws if x['shot']==sid);p=reel(r,Q/('reload-'+sid+'.mkv'),True)
 def hashes(v):
  return sp.check_output(['ffmpeg','-loglevel','error','-i',str(v),'-map','0:v:0','-f','framemd5','-'])
 z=hashes(p)
 reference=Q/(sid+'-reload.framemd5')
 cached=REELS/(sid+'.mkv')
 if cached.exists():
  assert z==hashes(cached)
 elif reference.is_file():
  assert z==reference.read_bytes()
 else:
  assert z==hashes(reel(r))
 reference.write_bytes(z)
 print('identical decoded 24p reel',sid,hashlib.sha256(z).hexdigest())
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='titles':titles();print(glyphs());sys.exit()
 rws=rows(E/'Cuts.csv');validate(rws)
 if cmd in ('assemble','review','publish'):assembly(rws)
 if cmd in ('review','publish'):composite(cmd=='review')
 if cmd=='reload':retest(rws,sys.argv[2])
