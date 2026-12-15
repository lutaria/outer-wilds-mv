from ensemble import performance,roles,entry
def musicstage():
 n=name
 if n=='birth':
  a=rig('Dawn');anim(a,'星雲',(0,0,-38),(.5,0,3),(1,0,30))
  cam((0,.49,2.67),(0,8,2.704),30,(0,-12.1,2.87),(0,8,2.704))
  c=cloud((0,8,2.72),(8.3,6,5.4),1800,.038,mat(gold,3.8));size(c,(0,.001),(.43,.82),(1,1.74))
  return
 aa=rig('Campfire');start=(m['start']-1)/30-221;dur=(N-1)/30;notes=performance()
 for j in range(10):
  for l in range(23):
   u=l/22;t=start+u*dur
   amp=.93+.24*sin(t*(5.21+.141*j)+3*j)+.12*sin(t*13+j)
   pose(aa,'炎'+str(j),u,(sin(t*7+j)*8,6*sin(t*8+2*j),j*3),sc=(1,amp,1))
 for j in range(5):
  for l in range(15):
   u=l/14;t=start+u*dur
   pose(aa,'火粉'+str(j),u,(0,0,46*sin(t*.98+j)),(.08*sin(j+t),0,.24*sin(t*2+j)))
 ballmesh=part(aa,'光球')
 if n not in ['spark','circle']:hide(ballmesh)
 else:
  for j in range(11):
   u=j/10;v=(.003+u**2*.53)if n=='circle' else .53+u**2*1.14
   pose(aa,'光球',u,(0,0,100*u),(0,0,.35*u),sc=v)
  for j,c in enumerate([warm,mint,gold]):
   a=cloud((0,0,0),(.78,.78,1),250,.023,mat(c,4))
   move(a,(0,(0,0,1.44+j*.22)),(.88,(0,0,3.42)),(1,(0,0,3.53)))
   size(a,(0,1.21),(.69,.56),(1,.23));spin(a,(0,(0,0,j*39)),(1,(0,0,140+j*45)))
 flamekey=light((0,-.03,.96),(.99,.38,.115),28,.56)
 energy(flamekey,*[(j/25,55+7*sin((start+j*dur/25)*12)+4*cos((start+j*dur/25)*7))for j in range(26)])
 light((-.91,2.9,3.18),(.17,.45,1),147,1.9,area=True)
 # Sub-degree FK contact offsets measured by vertical rays against drum and keys.
 with open('Animation/StrikeFit.csv',encoding='utf-8-sig')as f:
  fit={(r['Actor'],int(r['OnsetFrame'])):float(r['DegreeAdjustment'])for r in csv.DictReader(f)}
 for j,an in enumerate(roles):
  a=rig(an);beat=notes[an]
  for l in range(18):
   u=l/17;t=u*dur+start;active=1 if t>=entry[j] and t<45.22 else .13
   v=sin(2.3*t+j*.93);w=sin(4.45*t+.78*j);small=an in ['Solanum','Cellist']
   pose(a,'頭',u,(4*v+active*2.3*w+(.47 if j<5 else 5),2.8*sin(t+j),6*sin(t*1.66+j)+3*active*w))
   pose(a,'上半身',u,((.34 if small else 1.22)*v+active*(.1 if small else .9)*w,.36*v,0 if small else 1.7*sin(t*1.72+j)))
   pose(a,'上半身2',u,(.23*w,0,.38*v));pose(a,'肩布',u,(.5*v,0,.6*w));pose(a,'ホース',u,(.6*w,0,.6*v))
   if an=='Cellist':
    for side,sg in [('左',1),('右',-1)]:pose(a,side+'眉',u,(2*v,sg*5*w,0),(0,0,.008*v))
   if an=='Esker':pose(a,'あご',u,(active*(6+w*3),0,0))
  # Evaluate the pickup, contact and release on global beat time, even at cuts.
  def impulse(dt):
   def ease(v):return v*v*(3-2*v)
   if dt < -7 or dt > 5:return 0.
   if dt < -4:return -.48*ease((dt+7)/3)
   if dt < 0:return -.48+1.48*ease((dt+4)/4)
   return 1-ease(dt/5)
  events=[(i,round(x*30),v) for i,(x,d,p,v)in enumerate(beat)if start-.32<x<start+dur+.32]
  if an=='Cellist':continue
  for frame in range(N):
   t=frame/(N-1);at=m['start']-1-221*30+frame
   hands=[]
   for hand in [0,1]:
    vals=[(impulse(at-onset),v)for i,onset,v in events if i%2==hand and -7<=at-onset<=5]
    hands.append(max(vals,key=lambda a:abs(a[0]),default=(0,0)))
   power,vel=max(hands,key=lambda a:abs(a[0]));r=power*vel
   def contact_at(which=None):
    return sum(max(0.,impulse(at-onset))*fit.get((an,onset+6631),0.) for i,onset,v in events if which==None or which==('右' if i%2==0 else '左'))
   if an=='Chert':
    for sd,(swing,v) in zip(['右','左'],hands):
     height=-16*(1-swing) if swing>0 else -16+15*swing*v
     angle=-8.1+height+contact_at(sd)
     pose(a,sd+'ひじ',t,(angle,0,0));pose(a,sd+'手首',t,(angle*.64,0,0))
   if an=='Riebeck':
    pose(a,'右ひじ',t,(r*5,0,-r*2));pose(a,'右手首',t,(r*7,r*5,r*6));pose(a,'右人指１',t,(r*12,0,0))
    pose(a,'左手首',t,(r*1.6,r*1.2,0))
   if an in ['Gabbro','Feldspar']:
    for sd,(swing,v) in zip(['右','左'],hands):
     pose(a,sd+'人指１',t,(swing*v*11,0,0));pose(a,sd+'手首',t,(swing*v*1.3,swing*v*1.2,0))
    pose(a,'楽器',t,(r*.93,0,r*1.2))
   if an=='Esker':
    phrase=start+dur*t
    pose(a,'あご',t,((r*5+4.5+1.2*sin(phrase*5)) if 22.5<phrase<45.2 else 1.,0,0))
   if an=='Solanum':
    pose(a,'右腕',t,(-27,0,0));pose(a,'右ひじ',t,(-40+7*power+contact_at(),0,0))
    pose(a,'右手首',t,(-3+8*power,0,0))
 # Playable stone keys beneath the free hand. The staff is carried by the other hand.
 a=rig('Solanum');ctr=V((-1.9056,.7397,1.0848))
 b=obj('Resonator',loc=ctr+V((.046,-.03,-.1065)));b.rotation_euler.z=rad(48)
 rod((0,0,-ctr.z+.108),(0,0,-.053),.046,mat(copper,0,.57),b)
 for j in range(5):
  box((.092*(j-2),0,0),(.04,.132,.023),mat((.46,.32,.16),.33,.52),b)
  box((.092*(j-2),-.114,.024),(.029,.019,.005),mat(cyan,2.5),b)
 # Bow stays parented to the hand. Bake the translation of the wrist along the bow hair.
 a=rig('Cellist')
 for l in range(22):
  u=l/21;t=start+u*dur
  amp=0 if t<33.84 else min(1,(t-33.84)*4,max(0,(46.2-t)*1.1))
  w=sin((t-33.84)*pi/1.41)*amp
  pose(a,'右ひじ',u,(-4.3*w,2.2*w,-5*w));pose(a,'右手首',u,(3.7*w,-2.2*w,5*w),(.026*w,0,.043*w))
  pose(a,'弓',u,(0,1.8*w,-.72*w));pose(a,'左人指２',u,(w*13,0,0))
 if n in ['banjo','drum','cello']:
  for c in aa.children:
   if '炎' in c.name or '火粉' in c.name:c.visible_camera=False
 if n in ['seat','circle','spark']:
  if n=='seat':cam((.26,-3.23,1.52),(0,0,.62),26,(-.38,-3.93,1.43),(.02,.38,1.18))
  if n=='circle':cam((.21,-4.24,1.46),(0,.61,1.12),25,(.24,-8.14,3.12),(0,0,1.46))
  if n=='spark':
   cam((.24,-8.14,3.12),(0,0,1.46),25,(.14,-3.83,1.73),(0,0,3.73))
   energy(light((0,0,3.4),pale,1,.75),(0,8),(.67,155),(1,930));wave((0,-.31,3.51),3.45,gold,.36,1)
 else:
  target={'banjo':'Riebeck','drum':'Chert','flute':'Gabbro','harp':'Feldspar','whistle':'Esker','keys':'Solanum','cello':'Cellist'}[n]
  a=rig(target);base=a.matrix_world.translation;front=V((-base.x,-base.y,0)).normalized();side=V((-front.y,front.x,0))
  z0,z1,d,mm={'banjo':(.64,.86,2.04,40),'drum':(.45,.53,1.74,41),'flute':(.71,.73,1.79,42),'harp':(.78,.76,1.72,43),'whistle':(1.12,1.19,1.73,48),'keys':(1.12,1.43,2.82,41),'cello':(1.01,1.76,2.84,44)}[n]
  off=.31 if n=='keys' else -.1 if n=='banjo' else .04
  q=base+front*.19+V((0,0,z0))+side*off
  q2=base+front*.12+V((0,0,z1));l=base+front*d+side*.54+V((0,0,z0+.21));l2=base+front*(d+.12)-side*.36+V((0,0,z1+.08))
  if n=='cello':
   for j in range(5):hide(part(aa,'火粉'+str(j)))
   l=base+front*2.21+side*.44+V((0,0,1.16));q=base+front*.54+V((0,0,1.04))
  if n=='keys':q=ctr.lerp(q,.38);l=base+front*2.05-side*.76+V((0,0,1.26))
  l2+=front*(.34 if n in ['banjo','cello','drum','keys']else .12)
  light(base-front*.72+V((0,0,z1+.53)),(.3,.46,1),12,.61)
  cam(l,q,mm,l2,q2,fstop=5)
