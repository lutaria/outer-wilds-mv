def planet(p,r,col,par=None,halo=True):
 a=obj('Ringed home',loc=p,par=par)
 ball((0,0,0),r,mat(col,.27,.18),a,'Planet',4)
 for i in range(17):
  z=(i-8)*.106*r
  ring((0,0,z),sqrt(r*r-z*z)*1.001,r*(.009+.015*(i%3)),mat(tuple(v*(.67+.5*sin(i*17))for v in col),.32),a,96,(90,0,0))
 if halo:
  for i in range(13):ring((0,0,0),r*(1.22+.069*i),r*(.006 if i%3 else .022),mat(pale if i%3 else gold,.57),a,128,(90,0,0))
 a.rotation_euler=(rad(13),rad(-18),rad(5));return a
def flame(p,r):
 a=obj('Dream hearth',loc=p);rod((0,0,0),(0,0,.13*r),.32*r,mat(ink,.04,.48),a,.43*r)
 for j in range(9):
  t=tau*j/9;x=cos(t)*r*.26;y=sin(t)*r*.26
  q=ball((x,y,r*.33),1,mat(mint if j%2 else (.32,1,.24),1.48),a,'Green fire',1)
  for i in range(12):
   u=i/11;h=(.29+sin(j+u*20)*.15)*r;size(q,(u,(r*.135,r*.14,h)));move(q,(u,(x+.046*sin(i),y,r*.15+h*.86)))
 o=light((0,0,.52*r),mint,40,.3,a)
 energy(o,*[(j/12,40*r*(1+.26*sin(j*2.4)))for j in range(13)])
 return a
def shield(opening):
 for j in range(7):
  t=.03+.044*abs(j-3)
  b='門'+str(j+1)
  anim('Gate',b,(t,0,0,0 if opening else 86),(.60+t,0,0,86 if opening else 0))
def knell(free):
 a=place('Vault',(0,.85,0),0,1.55);hide('Gate')
 # Remove fixed dummy panel behind the two practical doors in the working mesh.
 me=part(a,'全ての親').data;bm=bmesh.new();bm.from_mesh(me)
 bmesh.ops.delete(bm,geom=[f for f in bm.faces if abs(f.calc_center_median().x)<.756 and .31<f.calc_center_median().z<2.12],context='FACES')
 bm.to_mesh(me);bm.free()
 d=place('Prisoner' ,(0,.95,.46),4,.92);hide('Resident')
 body(d,[(0,24 if free else -2,12,0,2),(.43,13 if free else 9,-8,-3,5),(1,0 if free else 28,0,2,7)])
 brow(d,(0,-.6),(.65,.1),(1,.6 if free else -1))
 if name=='alone':
  a=rig('Resident');a.hide_render=False
  for c in a.children_recursive:c.hide_render=False;c.hide_set(False)
  place(a,(-1.28,-.92,0),18,.91)
  body(a,[(0,1,-22,4,2),(.2,0,-3,1,0),(.46,14,7,-2,6),(.81,32,4,4,13),(1,32,3,3,13)])
  brow(a,(0,.15),(.5,-.1),(.87,-.96))
  anim(a,'左ひじ',(0,-29),(.34,-37),(.66,-17),(.94,-7))
  for side in ['左','右']:
   for u,z in [(0,1),(.41,1),(.53,.45),(.62,.066),(1,.066)]:k(a.pose.bones[side+'目'],'scale',(1,z,1),u)
  g=add('Resident',(1.39,-.51,.01),-24,.88)
  body(g,[(0,7,3,-2),(.44,27,4,2,10),(.77,32,-4,1,14),(1,31,-4,1,14)])
  for side in ['左','右']:
   for u,z in [(0,1),(.23,1),(.4,.066),(1,.066)]:k(g.pose.bones[side+'目'],'scale',(1,z,1),u)
  flame((-.07,-1.66,.016),1.23)
  energy(light((-.16,-1.61,1.15),mint,0,.52),(0,.4),(.6,19),(1,45))
  cam((.03,-6.19,2.08),(0,.22,1.81),36,(-.34,-5.23,1.36),(-.21,-.85,1.16),fstop=6.8)
  return
 for sg,b in [(-1,'右扉'),(1,'左扉')]:
  for t,op in [(0,1),(.08,1),(.44,0),(1,0)]:pose('Vault',b,1-t if free else t,pos=(.64*sg*op,0,0))
 for i in range(3):
  j=2-i;t=.43+.161*i;b='封印'+str(j+1);sg=1 if j!=1 else -1
  for tt,op,ang in [(0,1,1),(.42,.32,1),(.8,0,.2),(1,0,0)]:
   u=t+.14*tt;pose('Vault',b,1-u if free else u,(0,-90*sg*ang,0),(.93*sg*op,-.045*op,0))
  c=light((0,-.56,1.55*(.731+j*.494)),mint,0,.23)
  u=t+.1;u=1-u if free else u;energy(c,(u-.06,0),(u,12),(u+.055,.08))
 light((.19,.21,2.6),mint,16,.27);light((-.6,1.9,2.3),gold,30,.34)
 if free:
  h=add('HatchlingSuit',(-1.15,-1.35,.01),148,1);body(h,[(0,12,10,0),(.57,-7,-9,1),(1,-15,-3,1)],arms=28)
  anim(h,'右腕',(0,-24),(.43,-56,9,7),(1,-13))
  cam((.45,-6.08,2.04),(0,0,1.91),40,(.08,-4.07,2.18),(0,.35,2.28))
 else:
  for sg in [-1,1]:
   g=add('Resident',(sg*1.58,-.91,0),sg*-122,.94);body(g,[(0,-9,0,1),(.34+sg*.04,10,-9*sg,2),(.71,0,8*sg,-3),(1,14,5*sg,1)],sg,23)
  cam((.06,-4.12,2.21),(0,.4,2.23),39,(.12,-6.11,1.91),(0,0,1.95))
def owls():
 n=name;p=rig('Prisoner');g=rig('Resident');h=rig('HatchlingSuit')
 if n=='water':
  only();stars();water=mat((.023,.083,.085),.03,.96,.065)
  box((0,0,-.21),(60,60,.2),water)
  a=planet((-2,12,5.9),4,(.052,.42,.39));spin(a,(0,(10,-15,2)),(1,(13,-18,6)))
  # A dim inverted planet and concentric ellipses form a lake reflection.
  light((-5,1,12),pale,4400,6,area=True)
  for i in range(37):
   y=random.uniform(-4,11);x=random.uniform(-8,8);o=ball((x,y,0),(random.uniform(.1,1.55),.012,.016),mat(mint if i%3 else gold,.27),sub=1)
   move(o,(0,(x,y,0)),(1,(x+random.uniform(-.85,.85),y+.52,.01)))
  for i in range(4):
   q=ring((-1,2,.015),1,.013,mat(mint,.7),rot=(90,0,0));size(q,(0,.15+i*.42),(1,1.6+i*.46))
  for i in range(40):
   x=random.choice([-1,1])*random.uniform(4.7,12);y=random.uniform(-3,9);ball((x,y,-.08),(1,.72,random.uniform(.4,1.3)),mat((.018,.058,.053)),sub=1)
  cam((.1,-6.2,2.77),(-.7,3,-.15),29,(1,-8,2.15),(0,6,3.9),fstop=0)
 elif n=='scope':
  for j,a in enumerate([g,rig('Resident.001'),rig('Resident.002')]):
   body(a,[(0,11,0,-2,1),(.22+j*.11,19,8,0,7),(.55+j*.1,-4,11,-5,-2),(1,-17,-10,2,-4)],j*.45,15);blink(a,.36+.11*j)
  anim('Farwatch','仰角',(0,0,-4),(.43,0,-10),(1,0,-16));cam((1.6,-4.1,1.63),(-.29,0,1.48),41,(.24,-2.51,1.51),(-.52,-.03,1.87))
  light((-.08,-.45,1.91),mint,6,.19)
 elif n=='cut':
  only('Cradle');a=rig('Cradle');move(a,(0,(0,0,-1.1)),(1,(0,0,-1.1)))
  for i in range(90):
   x=random.uniform(-10,10);y=random.uniform(-2,9);r=random.uniform(.085,.29);h0=random.uniform(.14,.38)
   rod((x,y,0),(x,y,h0),1.35*r,mat((.135,.067,.04)),tip=r,n=8)
   rod((x,y,h0),(x,y,h0+.01),r,mat((.56,.24,.086)),n=8)
  box((0,0,-.06),(15,14,.06),mat((.06,.076,.052)))
  o=obj('Last pine',loc=(.63,2,0));rod((0,0,0),(0,0,4),.19,mat(copper),o,.07)
  for j in range(4):rod((0,0,1.3+j*.6),(0,0,2.85+j*.54),1-j*.17,mat((.017,.11,.071)),o,.01,n=7)
  spin(o,(0,(0,4,0)),(.28,(0,13,0)),(.75,(0,82,0)),(.82,(0,76,0)),(1,(0,80,0)))
  pose(a,'環状船',0,pos=(-3,-2,-3));pose(a,'環状船',1,pos=(-1,1,1));cam((-2,-4.9,1.08),(.1,2,1.68),28,(2.2,-4.4,.64),(2.4,4,2.29));light((3,-1,7),gold,770,3,area=True)
 elif n=='sail':
  a=planet((-11,13,-1),7,(.1,.43,.39));anim('Stranger','外周',(0,0,-18),(1,0,26))
  cam((6,-15.3,2.1),(-.1,0,0),36,(11.5,-28,6.1),(-3.9,2,0),roll=-6)
  move(cloud((0,0,0),(4,2,4),420,.03,mat(mint,2)),(0,(0,1,0)),(1,(-3,10,1)))
 elif n in ['jail','free','alone']:knell(n=='free')
 elif n in ['block','open','stop','echo']:
  hide('Vault')
  if n=='stop':
   hide(p);place(g,(.92,-.11,0),-61,.91)
   body(g,[(0,4,-18,0),(.34,14,-9,-3,12),(.61,17,4,4,15),(1,2,7,2,0)])
   anim(g,'左腕',(0,9),(.3,-24),(.57,-4),(.8,6));anim(g,'左ひじ',(0,21),(.31,-25),(.54,4),(1,20))
   cam((-.54,-2.94,1.52),(.36,.05,1.33),33,(.19,-2.48,1.41),(.28,.15,1.47),shake=.009)
  else:
   hide(g);hide(p);cam((.25,-2.51,1.25),(0,.34,1.067),47,(0,-1.3,1.08),(0,.34,1.067))
  opening=n in ('open','echo');shield(opening)
  wave((0,.202,1.071),.78,mint,.21 if opening else 0,.99 if opening else .6)
  a=emblem((0,.28,1.07),.245)
  size(a,(0,.001 if opening else 1),(.3,.01 if opening else .9),(.74,1 if opening else .001),(1,1.1 if opening else .001))
  c=light((0,.05,1.1),mint,0,.28);energy(c,(0,0 if opening else 25),(.57,9),(1,44 if opening else 0))
 elif n=='dream':
  pose('River','波紋',0,pos=(0,-.45,0));pose('River','波紋',1,pos=(0,1,0))
  cam((.22,-8.84,1.89),(0,7,2.31),18,(.72,-5.54,2.34),(.6,9,8.7))
  move(cloud((0,0,0),(7,9,7),450,.023,mat(mint,3)),(0,(0,0,3)),(1,(.3,0,4.2)))
 elif n=='omen':
  only('Chamber','Resident');place(g,(-.65,0,0),46,.94)
  body(g,[(0,6,13,0,4),(.36,13,8,4,8),(.62,-9,-10,-5,-12),(1,-1,7,-8,-7)])
  anim(g,'左ひじ',(0,4),(.5,-8),(.73,-72),(1,-48));brow(g,(0,0),(.59,1),(1,-.5))
  a=emblem((.56,-.1,1.76),.31);spin(a,(0,(0,0,0)),(1,(0,47,0)))
  for j in range(5):
   t=j*tau/5;q=ball((.56+.62*cos(t),-.22,1.76+.62*sin(t)),.094,mat(gold,2.1))
   size(q,(.22+j*.084,.108),(.42+j*.084,.001))
  wave((.56,-.26,1.76),1.6,pale,.26,.97)
  energy(light((.58,-.6,1.76),mint,0,.5),(0,3),(.55,108),(.94,1))
  cam((.87,-3.41,2.28),(0,0,1.69),42,(.64,-2.94,1.95),(-.06,-.05,1.72))
 elif n in ['sleep','wake']:
  only('Resident','Chamber','Prisoner');place(p,(.58,-.07,0),-26);place(g,(-.78,.15,0),31)
  body(g,[(0,-7,8,0),(.42,25,-7,4,8),(1,32,-8,6,13)] if n=='sleep'else [(0,32,-8,6,13),(1,33,-8,5,13)])
  body(p,[(0,0,1,0),(.55,12,2,-3),(1,29,8,-7,11)]if n=='sleep'else [(0,29,8,-7,11),(.27,26,5,-7,10),(.45,2,-1,1,-1),(.83,5,-22,1,2),(1,3,-24,0,1)])
  for a in [g,p]:
   for side in ['左','右']:
    b=a.pose.bones[side+'目']
    for u,z in ([(0,1),(.64,.08),(1,.08)]if n=='sleep'else [(0,.08),(.24,.08),(.38,1 if a==p else .08),(1,1 if a==p else .08)]):k(b,'scale',(1,z,1),u)
  flame((-.13,-1.24,.01),1.06)
  if n=='sleep':cam((-1.4,-4.05,1.4),(0,-.43,1.42),29,(.2,-3.97,1.48),(0,-.43,1.35))
  else:
   cam((-.26,-2.47,2.19),(.41,-.41,1.928),64,(-.48,-2.04,2.12),(.41,-.32,2.137),fstop=5);brow(p,(0,-1),(.46,1),(1,-.35))
 elif n=='choice':
  hide(g);hide('Vault');place(p,(-.79,-.04,0),53,.95)
  body(p,[(0,-3,19,2,-1),(.21,15,6,-6,5),(.49,11,-4,0,3),(.68,17,-2,4,8),(.92,6,13,0,1),(1,4,14,0,0)])
  anim(p,'左腕',(0,12),(.32,-8),(.47,1),(.68,-20),(.81,-12),(1,-5))
  anim(p,'左ひじ',(0,7),(.34,-12),(.52,-6),(.71,-12),(.80,1),(1,7))
  fingers(p,'左',(0,8),(.3,-19),(.46,-4),(.68,-25),(.79,6),(1,8));brow(p,(0,.3),(.39,-.88),(.62,.28),(.8,-.5))
  update(.72);t=worldpt(p,'左人指２',(.01,-.041,-.062))
  rod((t.x,t.y,.015),t-V((0,0,.08)),.075,mat(copper,0,.65));rod(t-V((0,0,.18)),t-V((0,0,.06)),.14,mat(ink,0,.55),tip=.1)
  button=ball(t-V((0,0,.05)),(.108,.108,.05),mat(mint,2.2))
  move(button,(.7,t-V((0,0,.05))),(.8,t-V((0,0,.158))),(1,t-V((0,0,.158))))
  light(t+V((0,-.2,.16)),mint,4,.13)
  cam((.72,-2.44,2.22),(-.57,-.2,1.978),50,(.71,-1.96,1.51),t+V((0,0,-.042)),fstop=5)
 else:memory(n,p,h)
def reach(a,side,u,dest,aim=(0,-1,0),bend=None):
 # Solve two arm links and bake the result into three FK rotations.
 update(u);left=1 if side=='左' else -1
 A,E,W=[a.pose.bones[side+b]for b in ['腕','ひじ','手首']]
 v=A.head.copy();goal=a.matrix_world.inverted()@V(dest)
 b0,b1,b2=[b.bone.head_local for b in (A,E,W)]
 r0=b1-b0;r1=b2-b1;L=r0.length;R=r1.length
 d=goal-v;x=min(L+R-.001,max(abs(L-R)+.001,d.length));d.normalize()
 t=(x*x+L*L-R*R)/(2*x);pole=V(bend if bend else (left*.55,.62,-1));pole=(pole-d*d.dot(pole)).normalized()
 elbow=v+d*t+pole*sqrt(max(0,L*L-t*t));goal=v+d*x
 def align(b,original,wanted):
  rest=b.bone.matrix_local.to_quaternion()
  base=(b.parent.matrix.to_quaternion()@b.parent.bone.matrix_local.to_quaternion().inverted())
  q=rest.inverted()@base.inverted()@((base@original).rotation_difference(wanted)@base)@rest
  if q.w<0:q.negate()
  k(b,'rotation_quaternion',q,u);C.view_layer.update()
 align(A,r0,elbow-v);align(E,r1,goal-elbow)
 digit=a.pose.bones.get(side+'人指１')
 if digit and aim:
  align(W,digit.bone.head_local-b2,a.matrix_world.inverted().to_3x3()@V(aim))
 return a.matrix_world@W.head
def memory(n,p,h):
 for ma in part(rig('Crypt'),'全ての親').data.materials:
  for bs in ma.node_tree.nodes:
   if bs.type=='BSDF_PRINCIPLED':bs.inputs['Emission Strength'].default_value*=.12 if n!='release' else .035
 a=rig('Projector');place(h,(-.83,-.11,0),69);place(p,(.89,.14,0),-54)
 if n=='enter':
  hide(p);hide(a);place(h,(-.51,0,0),31)
  body(h,[(0,0,15,1),(.48,16,-1,-4,6),(1,30,-7,2,16)],1,23)
  place('Beacon',(.21,-.5,.42),0,1.6);flame((.26,-.49,.41),.88)
  cam((1.4,-2.91,1.92),(-.26,-.21,1.29),52,(.68,-1.56,1.44),(-.08,-.42,1.15));energy(light((0,-.77,1.28),mint,0,.27),(0,1),(.66,18),(1,136));return
 anim(a,'映写輪',(0,0,0),(.18,0,-38),(.27,0,-52),(.61,0,-103),(.77,0,-113),(1,0,-154))
 anim(a,'残光',(0,0,0),(1,0,159))
 light((1.92,.83,2.26),warm,37,.72);light((.42,-.62,1.08),mint,7,.32)
 f=light((.21,-.67,1.66),gold,0,.39)
 if n=='meet':
  body(p,[(0,18,9,0,9),(.35,8,-5,1,3),(.76,17,-6,-4,6),(1,14,-5,-4,5)]);brow(p,(0,-.4),(.42,.63),(1,-.16))
  body(h,[(0,-9,5,2),(.44,14,-1,-3,6),(.76,3,4,1),(1,-13,4,1)],.5)
  anim(h,'右腕',(0,-5),(.44,-31,-2,7),(.91,-50,-4,10));anim(h,'右ひじ',(0,-8),(.5,-30),(.92,-38))
  cam((-1.2,-5.01,1.17),(0,-.2,1.42),35,(.06,-3.78,1.47),(0,-.2,1.49));return
 if n=='doubt':
  body(p,[(0,15,-9,-3,4),(.22,24,-5,2,7),(.38,2,4,-6,-5),(.54,6,9,-4,-4),(.81,13,-12,4,6),(1,7,-9,2,4)])
  blink(p,.32,.063);brow(p,(0,-.5),(.28,.25),(.4,1.1),(.65,.63),(.9,-.2))
  anim(p,'左腕',(0,-20),(.25,-24),(.41,11),(.75,7),(1,-7));anim(p,'左ひじ',(0,-16),(.31,-22),(.45,-48),(.74,-41),(1,-29))
  fingers(p,'左',(0,-6),(.34,-24),(.5,29),(1,6))
  energy(f,(0,.8),(.25,7),(.4,18),(.91,4))
  cam((-.98,-2.03,1.93),(.69,-.14,1.91),58,(-.69,-1.55,2.04),(.69,-.06,2.16),fstop=5.6)
 elif n=='release':
  # Tailor the inner sleeve so that it stays behind the embroidered shoulder.
  inner=part(p,'左腕').data
  for vertex in inner.vertices:
   v=vertex.co
   u=max(0,min(1,(v.z-1.22)/.46))
   v.x-=(.035+.025*u)
   v.y+=.060+.020*u
  inner.update()
  body(p,[(0,10,-13,4,4),(.13,3,-14,0,-3),(.27,-17,4,-5,-7),(.42,-21,8,-9,-7),(.55,-17,4,1,-4),(.67,11,-3,7,7),(.78,28,-12,8,15),(.87,25,-7,3,11),(1,17,-11,2,8)])
  brow(p,(0,.25),(.18,1.2),(.45,1),(.61,.11),(.74,-1),(.98,-.32));blink(p,.71,.18)
  anim(p,'左腕',(0,-16),(.24,-35,-14,-9),(.42,-25,-19,-14),(.69,-23,-1,0),(.81,-21,0,1),(1,-16,-3,3))
  anim(p,'左ひじ',(0,-9),(.23,-36),(.46,-18),(.71,-44,1,-10),(.82,-43,2,-11),(1,-19))
  anim(p,'左手首',(0,12),(.4,-19,-9,-19),(.75,-32,7,-25),(1,2))
  anim(p,'右ひじ',(0,5),(.36,-8),(.66,7),(.85,-13),(1,0))
  fingers(p,'左',(0,9),(.31,-26),(.51,-9),(.76,31),(1,-3));anim(p,'提灯',(0,0),(.43,12),(.73,-15),(1,0))
  body(h,[(0,-10,7,3),(.44,-21,3,-4),(.84,1,1,4),(1,-4,2,2)],1,18)
  for j,c in enumerate([mint,gold,warm]):
   v=obj('Memory constellation',loc=(.14,-.43,1.4))
   cloud((0,0,0),(2.4,2,1.6),220,.014,mat(c,4),v);size(v,(0,.01),(.12+.043*j,.06),(.56,1.03),(1,2.1));spin(v,(0,(0,0,0)),(1,(35,82,10)))
   energy(light((.73*j-.6,-.42,1.85),c,0,.42),(0,1),(.15*j+.24,17),(.75,6),(1,.2))
  energy(f,(0,2),(.32,11),(.66,4),(1,1))
  cam((-1.03,-2.43,1.87),(.65,-.21,1.87),52,(.22,-2.86,1.77),(.57,-.08,1.745),fstop=5.6)
 elif n=='peace':
  body(p,[(0,24,-2,5,10),(.21,18,-7,1,6),(.54,11,-18,-3,4),(.74,20,-16,-4,9),(.9,12,-16,-1,4),(1,11,-16,0,4)])
  brow(p,(0,-.83),(.28,.09),(.56,.52),(.78,-.12),(1,.28));blink(p,.69,.07)
  body(h,[(0,4,9,2),(.31,-11,8,-3),(.51,-15,11,0),(.82,-1,9,5),(1,-12,9,0)],.6)
  anim(h,'右腕',(0,-53,2,12),(.36,-39,0,6),(.82,-11),(1,-9))
  anim(h,'右ひじ',(0,-36),(.61,-25),(1,-12))
  anim(p,'左ひじ',(0,-25),(.32,-10),(.68,7),(1,4));fingers(p,'左',(0,24),(.4,-4),(1,4))
  energy(f,(0,11),(.53,1),(1,.06));cam((.21,-2.69,1.68),(0,-.12,1.7),39,(-1.13,-4.88,1.62),(0,0,1.46))
 else:
  palms=n=='palms'
  body(p,[(0,12,-12,3,5),(.44,21,-4,4,7),(1,19,-7,1,8)])
  body(h,[(0,-7,11,-1),(.35,12,-9,3,4),(1,3,-3,-3,5)])
  if palms:place(h,(-.68,-.11,0),73)
  for u,x,z in [(0,-.31,1.12),(.23,-.27,1.22),(.58,-.13,1.32),(.83,-.095,1.33),(1,-.12,1.29)]:
   reach(h,'右',u,(x-.09,-.33,z),(1,0,.25));reach(p,'左',u,(.45 if not palms else .34-.14*sin(u*2),-.29,1.16+.22*u),(-1,0,.25))
  fingers(h,'右',(0,14),(.52,-5),(1,6));fingers(p,'左',(0,12),(.61,-15),(1,8))
  star=ball((0,0,0),.03,mat(pale,15),name='Only one answer');e=emblem((0,0,0),.129,star,gold);e.scale=(24,)*3
  for u in [0,.25,.55,.83,1]:
   update(u);xh=worldpt(h,'右人指２');xp=worldpt(p,'左人指２')
   move(star,(u,xh.lerp(xp,.45 if palms else .17)+V((0,-.044,.085+.13*sin(pi*u)))))
  size(star,(0,.052 if palms else .004),(.52,.036),(.92,.008 if palms else .088),(1,.001 if palms else .081))
  energy(f,(0,7 if palms else .63),(.54,11),(1,.5 if palms else 22))
  if palms:cam((-.38,-2.01,2.21),(.06,-.38,1.34),54,(.09,-1.79,1.67),(-.01,-.32,1.36))
  else:cam((.81,-2.3,1.42),(-.12,-.26,1.05),43,(.14,-1.95,1.66),(0,-.31,1.39))
