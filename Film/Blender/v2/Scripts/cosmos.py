def nebula(col):
 nt=s.world.node_tree;nodes=nt.nodes;bg=nodes.get('Background');bg.inputs[1].default_value=.63
 c=nodes.new('ShaderNodeTexCoord');tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=3.3;tex.inputs['Detail'].default_value=8;tex.inputs['Roughness'].default_value=.66
 nt.links.new(c.outputs['Normal'],tex.inputs[0]);r=nodes.new('ShaderNodeValToRGB');e=r.color_ramp.elements
 e[0].position=.22;e[0].color=(.001,.003,.01,1);e[1].position=.78;e[1].color=(*[v*.6 for v in col],1)
 e.new(.46).color=(.008,.014,.04,1);e.new(.62).color=(*[v*.12 for v in col],1)
 nt.links.new(tex.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],bg.inputs[0])
def fold(p,r,c,par=None):
 a=obj('Fold',loc=p,par=par)
 ball((0,.14,0),(r*.9,r*.05,r*.9),mat((.0001,.0003,.001),0,0,1),a,sub=4)
 for j in range(12):
  o=ring((0,.015*j,0),r*(.92+.02*j),r*(.011 if j%3==0 else .002),mat(c,3.3),a,128,(j*5,0,j*3))
 for j in range(7):
  t=j*tau/7;q=line([((.86+i*.005)*r*cos(t+i*.023),.01*i,(.86+i*.005)*r*sin(t+i*.023))for i in range(141)],.008,mat(c,4),a)
 spin(a,(0,(0,-28,0)),(1,(0,56,0)));return a
def vessel():
 metal=mat((.47,.25,.12),0,.68);plate=mat((.74,.56,.36),0,.38);dark=mat((.07,.092,.155),0,.57);glass=mat((.014,.15,.25),.65,.5);lamp=mat(gold,5)
 root=obj('Vessel • lost and found');aft=obj('Separated quarter',par=root)
 ball((0,0,0),(1.62,.75,.72),dark,root,sub=3);ball((.94,0,.07),(.85,.61,.58),plate,root)
 for j in range(7):
  ring((-.98+j*.37,0,0),.71+.19*sin(j*pi/6),.047,metal if j%2 else plate,root,10,(0,0,90))
  ring((-.91+j*.37,0,0),.73+.19*sin(j*pi/6),.012,lamp,root,10,(0,0,90))
 for j in [-1,1]:
  for i in range(9):
   box((-.64+i*.25,.742*j,.11),(.087,.034,.08),lamp if i%2 else mat(cyan,3),root)
  for i in range(3):
   a=obj('Sweep',par=aft if i==2 else root);a.rotation_euler.x=tau*i/3+.34
   v=[(-2.7,j*.22,1.71),(-1.2,j*.24,1.49),(-.11,j*.19,.98),(1.23,j*.25,.7),(2.21,j*.18,1.02),(2.86,j*.08,.72)]
   for k0 in range(len(v)-1):
    rod(v[k0],v[k0+1],.166 if k0<3 else .13,plate,a,.12 if k0<4 else .04,6)
   line([(x,y,.13+z)for x,y,z in v],.023,lamp,a);rod((-1,j*.1,.2),v[1],.14,metal,a,.09,6)
   rod(v[1],(-2.39,j*.12,.69),.12,dark,a,.05)
   ball(v[0],.13,mat(cyan,4),a);ball(v[-1],.086,lamp,a)
 for i in range(3):
  a=obj('Three doors',par=root);a.rotation_euler.x=i*tau/3
  rod((-1.83,0,.48),(-1.08,0,.5),.26,metal,a,.21,8)
  ball((-1.86,0,.48),(.08,.19,.19),mat(cyan,7),a);ring((-1.89,0,.48),.229,.032,plate,a,8,(0,0,90))
 ball((1.61,0,.15),(.42,.5,.43),glass,root)
 ring((1.76,0,.15),.476,.045,lamp,root,8,(0,0,90));return root,aft
def briar():
 random.seed(127)
 m0=mat((.033,.045,.059),0,.14);m1=mat((.125,.14,.179),0,.38);m2=mat((.11,.058,.072))
 for j in range(13):
  t=j*tau/13+.13;ct=cos(t);st=sin(t)
  v=[]
  for i in range(7):
   r=1.54+1.86*i;v.append((2.3+r*cos(t+.4*sin(i*.83)),random.uniform(.72,4.2),r*sin(t+.33*sin(i))))
  if j%3==0:v[0]=(2+1.2*ct,-.49,1.55*st)
  for i in range(6):
   a,b=V(v[i]),V(v[i+1]);w=.22+i*.096
   rod(a,b,w,m0 if j%3 else m1,tip=w+.11,n=7);ball(a,w*1.08,m0,sub=1)
   for k0 in range(4):
    x=a.lerp(b,k0*.25);sg=(-1)**k0
    rod(x,x+V((-st*sg,-random.random(),ct*sg))*random.uniform(.48,1.65),w*.54,m2,tip=.006,n=6)
   if not i%2:line([a+V((0,-w,0)),b+V((0,-w,0))],.014,mat((.67,.1,.04),1.3))
 for x,y,z in [(-2.6,-2,-4),(4,-1.7,-4.1),(1.2,-2.7,3.2)]:
  rod((x,y,z),(x+.5,y,-.5*z),.52,m0,tip=.005)
  for j in range(6):rod((x+.06*j,y,z-j*.14*z),(x+(-1)**j*.87,y-.1,z-j*.14*z-.135*z),.18,m1,tip=.002,n=5)
 cloud((1,0,0),(11,5,8),750,.038,mat((.42,.53,.67),.5))
def blast(p,c,time0=.5):
 a=obj('Blast',loc=p);cloud((0,0,0),(6,2.2,4.7),1100,.078,mat(c,3.4),a)
 size(a,(0,.001),(time0,.001),(time0+.14,.57),(1,1.67))
 wave(p,5.4,c,time0,.98);energy(light(p,c,0,1),(time0-.02,0),(time0+.06,1380),(time0+.23,68),(1,4))
def cosmos():
 n=name;nebula((.19,.44,.76) if n in ['listen','signal','ice','loop']else (.42,.18,.64))
 light((-4,-6,6),pale,1240,5,area=True);light((4,3,3),cyan,1340,4,area=True)
 if n=='listen':
  a=emblem((0,0,0),1.25);spin(a,(0,(0,6,0)),(1,(0,27,0)))
  wave((0,.08,0),3.4,mint,.03,.98,4)
  for j in range(3):ring((0,-.18,0),2.04+j*.07,.032,mat(copper,.12,.58),n=64)
  cam((.03,-6.22,.1),(0,0,0),41,(0,-4.61,0),(0,0,0))
 elif n=='signal':
  a=emblem((-3,1,.1),.94)
  for j in range(5):
   q=ring((-.4+j*.082,0,0),1.82-j*.18,.057,mat((.13,.34,.28),.67,.47),rot=(0,0,66))
   spin(q,(0,(0,0,66)),(.61,(0,44,87)),(1,(0,0,66)))
  for j in range(3):
   u=j*.096
   o=ring((-3,0,0),.53,.025,mat(mint,6),rot=(0,0,74));move(o,(u,(-3,0,0)),(u+.72,(5,0,0)));size(o,(u,.06),(u+.31,1),(u+.72,1.53))
  v=ball((-3,0,0),(.46,.073,.073),mat(pale,7));move(v,(0,(-3,0,0)),(.78,(5,0,0)),(1,(8,0,0)))
  cam((-3,-9,1.18),(-.6,.2,0),37,(1.9,-8.1,.81),(2,.1,0))
 elif n in ['warp','crash','wreck','arrive']:
  v,a=vessel()
  if n=='warp':
   q=fold((2.75,0,0),3.35,gold);q.rotation_euler.z=rad(55)
   spin(q,(0,(0,-12,57)),(1,(0,92,57)))
   move(v,(0,(-3.67,-.64,0)),(.43,(-1.63,-.37,.16)),(1,(4.4,1,.12)))
   size(v,(0,1),(.56,1),(.93,.016),(1,.001))
   cam((-5,-11.5,3.45),(-.8,.25,0),33,(-1,-8.1,.17),(2.6,0,0),roll=-9)
  elif n=='arrive':
   hide(a)
   q=fold((1.9,6,1.03),4.44,lilac);emblem((1.95,5.51,1.07),2.68,col=(.42,.39,1))
   move(v,(0,(-3.11,-1.3,-.64)),(1,(.25,.15,-.23)));spin(v,(0,(12,0,0)),(1,(22,-8,48)))
   for j in range(7):
    t=j*tau/7;line([(1.92+cos(t+.12*sin(i*73))*(3+i*.55),5,1+sin(t+.12*sin(i*73))*(3+i*.55))for i in range(13)],.024,mat(lilac,4))
   cam((-3.24,-8.1,1.98),(0,1,.3),33,(-6.1,-13.5,3.3),(.54,3,.62))
  else:
   briar()
   if n=='crash':
    move(v,(0,(-6,-.14,.16)),(.44,(.61,-.12,.08)),(.54,(.18,-.26,-.07)),(1,(.37,-.21,-.33)))
    spin(v,(0,(13,-3,1)),(.45,(3,4,0)),(.64,(-16,17,-7)),(1,(-19,22,-9)))
    move(a,(.42,(0,0,0)),(.56,(-.17,-.55,.71)),(1,(-1.52,-1.72,2.13)));spin(a,(.42,(0,0,0)),(1,(-53,24,9)))
    blast((1.53,-1,.014),warm,.43)
    cam((-4.4,-12.62,1.42),(-1.2,0,0),35,(.4,-9.13,.9),(.45,0,.35),roll=-4,r2=11,shake=.064)
   else:
    v.location=(.37,-.21,-.33);v.rotation_euler=tuple(map(rad,(-19,22,-9)));a.location=(-1.52,-1.72,2.13);a.rotation_euler=tuple(map(rad,(-53,24,9)))
    for o in s.objects:
     if o.type=='LIGHT':o.data.energy*=.27
    light((-.51,-3.2,.5),lilac,54,1)
    cam((-3,-15,1.8),(.45,0,.35),35,(.4,-7.63,.75),(.56,0,.2),roll=11,r2=3)
 elif n in ['pods','towns']:
  for j in [-1,1]:
   a=planet((3.25*j,.42,-.61),1.42,(.075,.26,.51)if j<0 else (.55,.16,.04),halo=False)
   if j<0:
    for k0 in range(30):
     t=random.random()*tau;ball((1.38*cos(t),-.1,1.39*sin(t)),(.26,.41,.25),mat((.16,.19,.28)),a,sub=1)
   if n=='towns':
    for i in range(9):
     t=(i-4)*.18;v=obj('A new home',loc=(1.29*sin(t),-.48,1.29*cos(t)),par=a);v.rotation_euler.y=t
     z=.33+random.random()*.65;rod((0,0,0),(0,0,z),.108,mat(copper,0,.37),v,.155,n=6)
     rod((0,0,z),(0,0,z+.16),.184,mat(gold,.67,.43),v,.013,n=6)
     for k0 in range(3):box((0,-.132,.17+.12*k0),(.038,.014,.044),mat(gold,3),v)
     size(v,(0,.01),(.01+i*.04,.01),(.4+i*.047,1))
  if n=='pods':
   v,a=vessel();v.location=(0,.5,2.18);v.scale=(.34,)*3
   for j in [-1,0,1]:
    pp=[(j*(.24+2.61*x**.71),-.62,1.83-2*x+(sin(pi*x)*.24 if j else 0)) for x in [i/36 for i in range(37)]]
    t=.05+abs(j)*.1
    if not j:pp=pp[:19]
    o=draw(line(pp,.023,mat(gold if j else warm,3)),t,.87 if j else .46)
    capsule=obj('Escape pod')
    ball((0,0,0),(.13,.15,.19),mat(pale,.68,.32),capsule);ring((0,0,0),.165,.019,mat(cyan,4),capsule)
    for i,p in enumerate(pp):move(capsule,(t+i/(len(pp)-1)*(.72 if j else .41),p))
    if not j:size(capsule,(.43,1),(.54,.001));k(o.data,'bevel_depth',.025,.38);k(o.data,'bevel_depth',.0001,.63)
   cam((.2,-8.7,2.3),(0,0,1.05),38,(0,-12.43,1),(0,0,.4))
  else:
   draw(line([(-3.16+6.32*i/56,0,1.23+.63*sin(pi*i/56))for i in range(57)],.011,mat(gold,4)),.41,.92)
   cam((.2,-12.43,1),(0,0,.4),38,(-1.3,-8.96,.86),(-.76,0,.41))
 elif n in ['solar','nova']:
  a=obj('Natural star',loc=(2,4,0))
  ball((0,0,0),2.86,mat((1,.26,.035),3.8 if n=='solar' else 1.72),a,sub=4)
  for i in range(43):
   ring((0,0,0),2.83+random.uniform(.01,.31),.013,mat(warm,1.9),a,93,(random.randint(-22,22),random.randint(-55,55),random.randint(-27,27)))
  spin(a,(0,(0,0,0)),(1,(0,41,17)))
  if n=='solar':
   o=obj('Sun station',loc=(-2.79,-.49,.18));spin(o,(0,(12,18,-26)),(1,(7,34,-7)))
   for j in [-1,1]:
    ball((j*.7,0,0),(.45,.5,.53),mat(copper,0,.43),o);ring((j*.7,0,0),.62,.062,mat(gold,.7),o,n=8)
    for i in [-1,1]:box((.72*j,0,.88*i),(.26,.08,.42),mat((.12,.07,.19),0,.46),o)
   rod((-.59,0,0),(.59,0,0),.14,mat(pale,.25,.44),o)
   q=draw(line([(-2.79,-.51,.15),(-.1,1.43,.24)],.038,mat(cyan,5)),.08,.38);k(q.data,'bevel_depth',.046,.56);k(q.data,'bevel_depth',.0001,.63);wave((-.1,1.43,.24),.83,cyan,.37,.67,2);energy(light((-2,-.91,.56),cyan,0,.38),(.09,0),(.27,15),(.55,8),(.61,0))
   cam((-1.28,-9.8,1.14),(-.55,1,0),38,(-.62,-9.2,.21),(-.36,1,0))
  else:
   size(a,(0,1.23),(.37,1.33),(.58,.28),(.94,.01))
   q=ball((2,4,0),1,mat((.19,.56,1),6),sub=4);size(q,(0,.001),(.55,.001),(.805,2.89),(.949,5.63),(1,8.4))
   wave((2,3,0),15,cyan,.57,1,5);cam((-2,-8,1),(2,4,0),37,(0,-10,0),(2,4,0))
 elif n=='ice':
  for j in range(9):
   tail=cloud((0,0,0),(2.3,.3,.23+.051*j),196,.029,mat(cyan,.93),name='Ice tail')
   move(tail,(0,(-2.73,.26,.85)),(1,(-7.7,1.5,2.39)))
  a=obj('Interloper');spin(a,(0,(10,0,0)),(1,(34,-30,11)))
  for i in range(49):
   v=V([random.uniform(-1,1)for _ in range(3)]).normalized()
   b=ball(v*1.21,(.63,.64,random.uniform(.65,1.14)),mat(random.choice([(.08,.26,.38),(.21,.5,.69),(.57,.72,.83)]),.11,.28),a,sub=1)
   move(b,(0,v*1.21),(.39,v*1.21),(.61,v*1.48),(1,v*random.uniform(3.2,7.6)))
  ball((0,0,0),1.21,mat(mint,6),a,sub=3)
  for j in range(8):
   t=j*tau/8;draw(line([(1.87*cos(t+.087*sin(i*19))*i/14,-1.91+.98*(i/14)**2,1.87*sin(t+.087*sin(i*19))*i/14)for i in range(15)],.022,mat(mint,7)),.1,.48)
  blast((0,-1,0),mint,.53);cam((2,-10,.9),(0,0,0),37,(0,-4,.3),(0,0,0),shake=.014)
 elif n=='loop':
  origin=(-3.1,0,-.42);planet(origin,.56,(.018,.31,.26),halo=False)
  for j in range(61):
   t=random.uniform(-.57,.72);L=random.uniform(3.74,8.2);b=random.uniform(-1.17,1.17)
   pts=[(origin[0]+L*i/30*cos(t),0,origin[2]+L*i/30*sin(t)+b*sin(pi*i/30))for i in range(31)]
   draw(line(pts,.008,mat((.47,.26,.086),1.34)),.016+j*.011,.22+j*.011)
  pp=[(-3.1+i*.18,-.36,-.42+i*.044+.41*sin(pi*i/36))for i in range(37)]
  draw(line(pp,.028,mat(gold,6)),.58,.85);spot=ball(pp[0],.101,mat(pale,8))
  for j,p in enumerate(pp):move(spot,(.58+.27*j/36,p))
  wave(pp[-1],1.8,cyan,.84,1);emblem(pp[-1],.45,col=cyan)
  cam((0,-11.4,.64),(.01,0,0),36,(.52,-9.52,.43),(.31,0,.19))
