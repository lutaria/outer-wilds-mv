import bpy,os,sys,csv,math,random,time,json,bmesh
from pathlib import Path
from math import sin,cos,pi,radians as rad,sqrt
from mathutils import Vector as V,Quaternion as Q,Matrix as M,Euler
from types import SimpleNamespace
D=Path.cwd();sys.path.insert(0,str(D/'Scripts'))
from cut import shots
from device import setup
P=(D/'../../../Production').resolve()
assets={a[0]:(P/a[5]).resolve() for a in list(csv.reader(open(P/'Assets.csv',encoding='utf-8-sig')))[1:]}
B=bpy.data;C=bpy.context
bpy.context.preferences.filepaths.save_version=0
tau=pi*2
mint=(.10,1,.57);cyan=(.1,.62,1);gold=(1,.52,.16);warm=(1,.22,.045);pale=(1,.86,.59);lilac=(.42,.28,1);ink=(.008,.015,.024);copper=(.42,.16,.06)
def fi(u):return max(1,min(N,round(1+u*(N-1))))
def k(o,prop,val,u):
 setattr(o,prop,val);o.keyframe_insert(data_path=prop,frame=fi(u))
def move(o,*arr):
 for t,p in arr:k(o,'location',V(p),t)
 return o
def size(o,*arr):
 for t,v in arr:k(o,'scale',(v,)*3 if type(v) in (int,float) else v,t)
 return o
def spin(o,*arr):
 for t,v in arr:k(o,'rotation_euler',tuple(map(rad,v)),t)
 return o
def mat(col,pow=0,metal=0,rough=.42,name='Pigment'):
 key=(*col,pow,metal,rough,name)
 if key in mats:return mats[key]
 m=B.materials.new(name);m.use_nodes=True;m.diffuse_color=(*col,1);b=m.node_tree.nodes.get('Principled BSDF');b.inputs[0].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal
 if pow:b.inputs['Emission Color'].default_value=(*col,1);b.inputs['Emission Strength'].default_value=pow
 mats[key]=m;return m
def obj(name,data=None,loc=(0,0,0),par=None):
 o=B.objects.new(name,data);s.collection.objects.link(o);o.parent=par;o.location=loc;return o
def make(name,verts,faces,m,loc=(0,0,0),par=None):
 me=B.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(m);me.update();return obj(name,me,loc,par)
def ball(p,r,m,par=None,name='Ember',sub=2):
 if sub not in orbs:
  b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1);me=B.meshes.new('Icosphere');b.to_mesh(me);b.free();orbs[sub]=me
 me=orbs[sub].copy();me.materials.append(m);o=obj(name,me,p,par);o.scale=(r,)*3 if type(r) in (int,float) else r;return o
def box(p,r,m,par=None,name='Block'):
 v=[(a*r[0],b*r[1],c*r[2]) for a in (-1,1)for b in (-1,1)for c in(-1,1)]
 return make(name,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(1,5,7,3),(0,2,6,4)],m,p,par)
def rod(a,b,w,m,par=None,tip=None,n=10,name='Strut'):
 a=V(a);b=V(b);h=(b-a).length;rr=[w,w if tip is None else tip]
 v=[(rr[j]*cos(i*tau/n),rr[j]*sin(i*tau/n),j*h)for j in range(2)for i in range(n)]
 o=make(name,v,[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,n*2))],m,a,par)
 if h:o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
 return o
def line(points,w,m,par=None,loop=False,name='Filament'):
 d=B.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=1;d.bevel_depth=w;d.bevel_resolution=0;d.use_fill_caps=True;sp=d.splines.new('POLY');sp.points.add(len(points)-1)
 for a,b in zip(sp.points,points):a.co=(*b,1)
 sp.use_cyclic_u=loop;d.materials.append(m)
 return obj(name,d,par=par)
def draw(o,t0,t1):k(o.data,'bevel_factor_end',0.,t0);k(o.data,'bevel_factor_end',1.,t1);return o
def ring(p,r,w,m,par=None,n=72,rot=(0,0,0),name='Orbit'):
 a=line([(cos(i*tau/n)*r,0,sin(i*tau/n)*r)for i in range(n)],w,m,par,True,name);a.location=p;a.rotation_euler=tuple(map(rad,rot));return a
def cloud(p,ext,num,r,m,par=None,name='Dust',sphere=False):
 vs=[];fs=[]
 for _ in range(num):
  v=V([random.uniform(-1,1)for j in range(3)])
  if sphere:v.normalize()
  x,y,z=[v[j]*ext[j]for j in range(3)];a=r*random.uniform(.22,1)**2;l=len(vs)
  vs.extend([(x+a,y,z),(x-a,y,z),(x,y+a,z),(x,y-a,z),(x,y,z+a),(x,y,z-a)])
  fs.extend([(l+b,l+c,l+d)for b,c in [(0,2),(2,1),(1,3),(3,0)]for d in (4,5)])
 return make(name,vs,fs,m,p,par)
def light(p,c,e,ss=.4,par=None,name='Bounce',area=False):
 d=B.lights.new(name,'AREA'if area else 'POINT');d.color=c;d.energy=e
 if area:d.shape='DISK';d.size=ss
 else:d.shadow_soft_size=ss
 o=obj(name,d,p,par)
 if area:o.rotation_euler=(V((0,0,1))-V(p)).to_track_quat('-Z','Y').to_euler()
 return o
def energy(o,*arr):
 for u,a in arr:k(o.data,'energy',a,u)
def cam(p,q,lens,p2=None,q2=None,roll=0,r2=0,fstop=4,focus=None,shake=0):
 # Curved physical dolly, soft ease-in and out.
 ob=s.camera;ob.animation_data_clear();ob.data.animation_data_clear();ob.parent=None;ob.rotation_mode='QUATERNION';ob.data.lens=lens;ob.data.dof.use_dof=fstop>0;ob.data.dof.aperture_fstop=max(fstop,1);ob.data.dof.focus_object=None;ob.data.clip_start=.018;ob.data.clip_end=350
 prev=None
 for j in range(17):
  u=j/16;t=u*.27+.73*u*u*(3-2*u);a=V(p).lerp(V(p2 or p),t);b=V(q).lerp(V(q2 or q),t)
  a.x+=shake*sin(45*u)*sin(pi*u)**2;a.z+=shake*.72*sin(82*u)*sin(pi*u)**2
  quat=(b-a).to_track_quat('-Z','Y')@Q((0,0,1),rad(roll+(r2-roll)*t+shake*55*sin(32*u)*sin(pi*u)))
  if prev and quat.dot(prev)<0:quat.negate()
  prev=quat.copy();move(ob,(u,a));k(ob,'rotation_quaternion',quat,u);k(ob.data.dof,'focus_distance',(b-a).length if not focus else focus[0]*(1-t)+focus[1]*t,u)
 ob['intent']=m['camera']
def rig(n):return B.objects.get(n+'.Rig') if '.'not in n else B.objects.get(n.replace('.','.Rig.'))
def hide(o):
 if isinstance(o,str):o=rig(o)
 if o:
  for c in [o,*o.children_recursive]:c.hide_render=True;c.hide_set(True)
def only(*names):
 for a in list(s.objects):
  if a.type=='ARMATURE' and a.name.replace('.Rig','') not in names:hide(a)
def clean(a):
 a.animation_data_clear()
 for b in a.pose.bones:b.matrix_basis=M.Identity(4);b.rotation_mode='QUATERNION'
 return a
def place(a,p,yaw=0,scale=1):
 if isinstance(a,str):a=rig(a)
 a.location=p;a.rotation_mode='XYZ';a.rotation_euler=(0,0,rad(yaw));a.scale=(scale,)*3;return a
def add(n,p=(0,0,0),yaw=0,scale=1):
 with B.libraries.load(str(assets[n]),link=False)as (av,into):
  into.collections=[next(x for x in av.collections if x.startswith(n+' | asset'))]
 co=into.collections[0];s.collection.children.link(co)
 a=next(o for o in co.all_objects if o.type=='ARMATURE')
 return place(clean(a),p,yaw,scale)
def pose(a,name,u,xyz=(0,0,0),pos=None,sc=None):
 if isinstance(a,str):a=rig(a)
 b=a.pose.bones.get(name)
 if not b:return
 r=b.bone.matrix_local.to_quaternion();q=r.inverted()@Euler(tuple(map(rad,xyz)),'XYZ').to_quaternion()@r
 if q.w<0:q.negate()
 k(b,'rotation_quaternion',q,u)
 if pos is not None:k(b,'location',r.inverted()@V(pos),u)
 if sc is not None:k(b,'scale',(sc,)*3 if isinstance(sc,(float,int))else sc,u)
def part(a,b):return next(c for c in a.children if b in c.name)
def head(a,seq):
 for u,p,y,r in seq:
  pose(a,'頭',u,(p*.74,r,y*.78));pose(a,'首',max(0,u-.022),(p*.26,0,y*.22))
def anim(a,b,*arr):
 for t,*q in arr:pose(a,b,t,tuple(q)+(0,)*(3-len(q)))
def body(a,seq,phase=0,arms=0):
 if isinstance(a,str):a=rig(a)
 head(a,[r[:4]for r in seq]);small=a.name.startswith(('Solanum','Cellist'))
 for r in seq:
  u,p,y,b=r[:4];f=r[4]if len(r)>4 else .24*p
  pose(a,'上半身',u,(f if not small else 0,0,.23*y if not small else 0));pose(a,'上半身2',u,((.37*f if not small else .09*f),b*.14,y*.08 if not small else 0))
 for j in range(9):
  u=j/8;t=(u*N/30+phase);w=sin(t*2.27+.18*sin(t*4));v=sin(t*1.47+.22)
  pose(a,'グルーブ',u,(0,0,0),(.003*v,0,.004*w if not small else .001*w))
  for side,sign in [('左',1),('右',-1)]:
   if not small:pose(a,side+'肩',u,(.8*v,sign*.95*w,sign*1.6*v))
   if arms:pose(a,side+'ひじ',u,(-arms*(.55+.3*w*sign),sign*2*v,sign*3*v))
   for eye in [side+'目',side+'下目']:pose(a,eye,u,(v*3,0,w*5))
  pose(a,'肩布',u,(1.4*w,v,1.2*w));pose(a,'ホース',u,(1.4*w,0,1.2*v));pose(a,'前垂れ',u,(1.1*w,v,0))
 return a
def fingers(a,side,*arr):
 for j,n in enumerate('人中薬小親'):
  for i in [1,2]:
   for u,v in arr:pose(a,side+n+'指'+'０１２'[i],min(1,u+.007*j),(v*(1 if i==2 else .48),0,(1 if side=='右' else -1)*v*.16))
def brow(a,*arr):
 for sg,side in [(-1,'右'),(1,'左')]:
  for u,h in arr:pose(a,side+'眉',u,(h*5,sg*h*13,sg*h*4),(0,-.006*h,.027*h))
def blink(a,t,length=.10):
 for side in ['右','左']:
  for eye in [side+'目',side+'下目']:
   for u,z in [(t-length/2,1),(t,.11),(t+length/2,1)]:
    b=a.pose.bones.get(eye)
    if b:k(b,'scale',(1,z,1),u)
def worldpt(a,b,local=(0,0,0)):
 bb=a.pose.bones[b];return a.matrix_world@bb.matrix@bb.bone.matrix_local.inverted()@(bb.bone.head_local+V(local))
def update(u):
 s.frame_set(fi(u));C.view_layer.update()
def wave(p,r,col=mint,beg=.1,end=.98,count=3,axis=(0,0,0),par=None):
 for j in range(count):
  u=beg+(end-beg)*j/(count+2);o=ring(p,r,.009*r,mat(col,5),par,rot=axis)
  size(o,(0,.001),(u,.001),(end,.88-j*.12));k(o.data,'bevel_depth',.011*r,u);k(o.data,'bevel_depth',.0002,end)
def emblem(p,r,par=None,col=mint):
 a=obj('The signal',loc=p,par=par);gl=mat(col,6);ring((0,0,0),.24*r,.026*r,gl,a,n=13)
 for j in range(12):
  t=j*tau/12;vec=lambda l,d=0:(l*r*cos(t+d),0,l*r*sin(t+d))
  q=[vec(.22),vec(.43,.13),vec(.65,-.06),vec(.79,.12),vec(.98,-.04)]
  line(q,.014*r,gl,a);line([q[2],vec(.72,-.19),vec(.93,-.26)],.009*r,gl,a)
 return a
def stars():
 s.world=B.worlds.new('Interstellar');s.world.use_nodes=True;b=s.world.node_tree.nodes.get('Background');b.inputs[0].default_value=(.004,.009,.028,1);b.inputs[1].default_value=.44
 for i,c in enumerate([(.45,.64,1),(.86,.9,1),(1,.55,.19)]):cloud((0,0,0),(58,58,58),[7300,3100,1600][i],[.037,.078,.062][i],mat(c,3.3),sphere=True,name='Starfield')
def init():
 global s,mats,orbs,original
 src=m['src'];mats={};orbs={};random.seed(int(m['id'])*391)
 if src=='space':
  bpy.ops.wm.read_factory_settings(use_empty=True);s=C.scene;s.camera=obj('Lens',B.cameras.new('Lens'));stars()
 else:
  if src.startswith('S0'):
   import shutil
   file=D/f'Working/{src}.blend'
   if not file.exists():
    file.parent.mkdir(exist_ok=True)
    shutil.copy2(P/'Scenes'/file.name,file)
  else:file=assets[src]
  bpy.ops.wm.open_mainfile(filepath=str(file))
  s=C.scene
  for o in s.objects:
   if o.type=='ARMATURE':clean(o)
 s.timeline_markers.clear();s.frame_start=1;s.frame_end=N;s.render.fps=30;s.render.fps_base=1;s.name=m['id']+' · '+name;s['cut_in']=m['start'];s['cut_out']=m['end'];s['action']=m['action']
 s.use_nodes=False;s.render.use_compositing=False;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.2
 original=[o for o in s.objects if o.type=='LIGHT']
 for o in original:
  if src.startswith('S0'):
   o.data.energy*=.19 if o.name.startswith(('Cast','Ensemble')) else (.16 if m['ch'] in [2,7] else .44)
 if src.startswith('S0'):
  col={1:cyan,2:mint,3:lilac,4:gold,5:warm,6:lilac,7:mint,8:lilac,9:warm}[m['ch']]
  light((1.5,1.9,3.65),col,210 if m['ch']!=9 else 74,2,name='Edge',area=True)
  light((-2.1,-2.2,2.9),pale if m['ch']not in (2,7)else (.54,.92,.87),76 if m['ch']!=9 else 28,2,name='Key',area=True)
  move(cloud((0,0,1.6),(3.5,2.8,2.2),180,.008,mat(col,1.5)),(0,(-.1,0,1.4)),(1,(.26,.13,1.72)))
 update(0)
def save():
 for o in B.materials:o.cycles.emission_sampling='NONE'
 for o in list(s.objects):
  if o.type=='ARMATURE' and not o.hide_render and o.animation_data and o.animation_data.action:o.animation_data.action.name=name+' | '+o.name
 for act in B.actions:
  if not act.users: B.actions.remove(act)
  else:
   for f in act.fcurves:
    for q in f.keyframe_points:
     if q.interpolation=='BEZIER':q.handle_left_type='AUTO_CLAMPED';q.handle_right_type='AUTO_CLAMPED'
 s.render.filepath='//../Renders/raw/'+name+'/';s.render.use_file_extension=True
 setup(1920,6,True);s.cycles.max_bounces=1 if name=="water" else 0;s.render.image_settings.quality=96
 s.frame_set(1);C.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(D/f'Scenes/{name}.blend'),compress=True)
 print('DONE',name,N,flush=True)
for module in ['owls','cosmos','crew','musicstage','refine']:
 if (D/f'Scripts/{module}.py').exists():exec((D/f'Scripts/{module}.py').read_text())
for name in sys.argv[sys.argv.index('--')+1:]:
 m=shots[name];N=m['n'];init()
 if m['src']=='space':cosmos()
 elif m['src'] in ['S01','S02','Stranger','River','S07']:owls()
 elif m['ch']==9:musicstage()
 else:crew()
 finish_contact()
 save()
