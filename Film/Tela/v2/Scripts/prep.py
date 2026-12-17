"""Generate picture notes, cuts and the one-pair-only rendering scripts' inputs."""
from pathlib import Path
import csv,json,hashlib,sys
from PIL import Image
W=Path(__file__).resolve().parents[1];E=W/'Edit';P=W/'Prompts';K=W/'Keyframes';Q=W/'QA'
plan=json.loads((E/'plan.json').read_text())
def write(path,rows):
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  wr=csv.DictWriter(f,fieldnames=rows[0].keys());wr.writeheader();wr.writerows(rows)
def rows(p):
 with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
cues=rows(W/'Audio/Cues.csv')
def tc(t):return '%02d:%02d:%06.3f'%(int(t)//3600,int(t)//60%60,t%60)
def frame(t,fps=30):return int(t*fps+.5)
def cue(t):return ' / '.join(c['重拍与动作_s'] for c in cues if float(c['in_s'])<=t<float(c['out_s']) or t==280==float(c['out_s']))
def prompt(c,index):
 a,b=c['a'],c['b'];left=(5-b+a)/2
 overlap='Carry the exact velocity already in progress through Picture 1. ' if c['join'] else ''
 end='Maintain speed through the second pose and continue until the end.' if index<79 and plan['cuts'][index+1]['join'] else 'Follow through into a natural settling breath in the handle, with subtle movement to the last frame.'
 action={
 'locks':'The figure remains inside. The guards swing the door shut. Snap the three bars across it distinctly from top to bottom at 2.55, 3.20, 3.95s. Exactly three discs, never more.',
 'unlocks':'Lift three seals in sequence from bottom to top at 1.3, 2.5 and 3.65s and let the door drift open.',
 'keys':'Depress the three selectors once each in order from left to right at 1.12, 2.26 and 3.49s. Keep the glass blank, planar and unoccluded.',
 'ghost':'The stylus slips suddenly at 2.03 s as vapor crosses. Follow through as dust settles.',
 'launch':'New launch direction, accelerate the probe quickly with one clean recoil. Keep previous faint traces and fixed horizon.',
 'sigh':'Long exhalation, breath breaks into a tiny tremor then resolves. Feathers trail the movement.',
 'answer':'Lift brows, relax long fingers, inhale until shoulders quiver with recognition. Keep that grip anchored on the lantern.',
 'warp':'One uninterrupted acceleration to the vanishing point, reactive light washes over everything.',
 'signal':'Only one isolated mint ripple with three beads escapes. Let the rest go dark.'}.get(c['sound'],'')
 if c['name']=='answer' and not c['join']:action='Pause in disbelief. First gaze, then eyelids and brow plumes rise, then fingers ease, lift the head through the end pose, keeping the handle stable.'
 if c['sound']=='fire':action='Play in time at 85.52 BPM. Attacks within this take at '+', '.join('%.2fs'%(left+220+i*22.45/32-a) for i in range(64) if a<=220+i*22.45/32<b)+'. Hands contact their own instruments. Independent phrasing, relaxed fingers and breathing, brush strings on each bow reversal.'
 identity=''
 if c['name'] in 'wake lever door vault offer answer release regard bow circle duet wide'.split():identity='The prisoner alone has a short broken antler on viewer left when frontal, full antler screen right, pale eyes, delicate brow plumes, red mantle. '
 if c['name'] in ['moon','question','look']:identity='Staff planted screen right in her own left hand; three diamond eyepieces. Visitor keeps opaque gold visor. '
 return (f'<Picture 1> and <Picture 2> are successive states of one continuous low-poly cinematic 3D performance. Pass the first pose at {left:.4f} s and second at {left+b-a:.4f} s of this five-second shot. '+identity+c['set']+'. '+overlap+'Start: '+c['from']+'. Move in depth to: '+c['to']+'. '+action+' Camera and light: '+c['camera']+'. Maintain coherent geometry and count. Gaze leads motion, shift weight before contact, fabric follows, light reflects physically. '+end+' No cuts, morph, montage, text, new figures, dialogue or music.').replace('  ',' ')
def main():
 krows=[];cutrows=[]
 for k in plan['frame']:
  t=k['time'];key=k['key']
  krows.append(dict(key=key,image='Keyframes/'+key+'.png',shot=k['shot'],at=tc(t),seconds=t,music=cue(t),scene=k['title'],pose_gaze_contact=k['pose'],space=k['set'],light_camera_velocity=k['camera'],ref_log='Prompts/'+key+'.json'))
 for i,c in enumerate(plan['cuts']):
  a,b=c['a'],c['b'];duration=b-a;assert 2<=duration<=4.5
  assert frame(a,24)==a*24 and frame(b,24)==b*24
  k1,k2=c['k1'],c['k2'];p=P/(k1+'-'+k2+'.txt');p.write_text(prompt(c,i)+'\n')
  start=round((5-duration)*12)
  cutrows.append(dict(shot=c['shot'],action=c['title'],k1=k1,k2=k2,start=tc(a),end=tc(b),in24=frame(a,24),out24=frame(b,24),first30=frame(a)+1,last30=frame(b),transition='连续过姿态' if c['join'] else '直切' if i else '开场',direction=c['camera'],contact=c['to'],foley=c['sound'],prompt=str(p.relative_to(W)),in_src=start,out_src=start+frame(duration,24),raw='',seed='',run='',decision='',color='base',fit='crop',audio='仅 Mix.wav，静弃原片声音'))
 write(E/'Keyframes.csv',krows);write(E/'Assembly.csv',cutrows)
 if not (E/'Cuts.csv').exists():write(E/'Cuts.csv',cutrows)
 assert all(x['out24']==y['in24'] and x['last30']+1==y['first30'] for x,y in zip(cutrows,cutrows[1:]))
 assert cutrows[-1]['last30']==8400 and cutrows[-1]['out24']==6720
 print(len(krows),'keys',len(cutrows),'cuts',sum(c['out24']-c['in24'] for c in cutrows),'native frames')
def verify():
 seen=set();out=[]
 for k in rows(E/'Keyframes.csv'):
  p=W/k['image'];obj=json.loads((W/k['ref_log']).read_text())
  assert all((W/ref).is_file() for ref in obj['referenced_image_paths'])
  with Image.open(p) as im:
   assert im.format=='PNG' and abs(im.width/im.height-16/9)<.075,(p,im.size)
   dims=im.size;im.verify()
  sha=hashlib.sha256(p.read_bytes()).hexdigest()
  assert sha not in seen,p
  seen.add(sha);out.append(dict(key=k['key'],size=str(dims),sha256=sha))
 for r in rows(E/'Cuts.csv'):
  assert r['k1']!=r['k2'] and (W/r['prompt']).is_file()
 write(Q/'keycheck.csv',out)
if __name__=='__main__':
 if '--verify' in sys.argv:verify()
 else:main()
