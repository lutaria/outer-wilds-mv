"""Matching polish for the last contact pass, baked in the scene builds."""
def handle(b):
 # A bracket fastened to both edges lets a thick glove engage without touching the crystals.
 brass=mat((.71,.42,.18),.12,.58);leather=mat((.157,.063,.033),0,.35)
 for x in [-.158,.158]:
  rod((x,0,.35),(x,-.111,.35),.016,brass,b,n=8,name='Grip pin')
  ball((x,-.111,.35),.026,brass,b,'Grip rivet')
 rod((-.158,-.11,.35),(.158,-.11,.35),.031,leather,b,n=10,name='Folding grip')
 for x in [-.13,-.094,.094,.13]:rod((x-.008,-.11,.35),(x+.008,-.11,.35),.034,brass,b,n=10,name='Grip band')
def bowstroke():
 a=rig('Cellist');z=part(a,'弓');me=z.data
 idx=next(i for i,mt in enumerate(me.materials)if mt.name.startswith('Ivory'))
 # Straighten the three hair sections while preserving the curved wooden stick.
 for j in set(j for f in me.polygons if f.material_index==idx for j in f.vertices):
  v=me.vertices[j];c=v.co.copy();mids=[V((-.21,-.684,.853)),V((.004,-.7045,1.1)),V((.235,-.6635,1.64))]
  mid=min(mids,key=lambda q:(q-c).length)
  off=mid-V((-.128,-.70,.968));length=off.dot(V((.49,0,.872)))
  v.co=V((-.128,-.687,.968))+length*V((.49,0,.872))+c-mid
 me.update()
 animset=a.animation_data.action
 for fc in list(animset.fcurves):
  if any('["'+bn+'"]' in fc.data_path for bn in ['右ひじ','右手首','弓','右腕']):animset.fcurves.remove(fc)
 for j in range(32):
  u=j/31;t=(m['start']-1)/30-221+(N-1)*u/30
  w=sin((t-33.84)*pi/1.41)*min(1,max(0,(46.2-t)*1.05));stroke=-.019+.113*w
  target=V((-.222,-.545,.845))+V((.969,0,-.247))*stroke
  reach(a,'右',u,a.matrix_world@target,None,(-.6,.17,-.81))
  W=a.pose.bones['右手首'];rp=W.bone.matrix_local.to_quaternion();base=W.parent.matrix.to_quaternion()@W.parent.bone.matrix_local.to_quaternion().inverted()
  q=rp.inverted()@base.inverted()@rp
  if q.w<0:q.negate()
  k(W,'rotation_quaternion',q,u);pose(a,'弓',u,(0,75,0))
def finish_contact():
 if name in ('take','fit','input','fly'):handle(rig('Binary'))
 if name=='input':
  # Conductor under the index finger; cursor follows up across the three cells.
  ob=ball((-.468,.062,1.156),.062,mat(gold,1.28),name='Touch stylus')
  for u,pt in [(0,(-.468,.034,1.156)),(.15,(-.468,.034,1.156)),(.23,(-.466,.041,1.156)),(.38,(-.459,.061,1.15)),(.68,(-.49,.06,1.13))]:move(ob,(u,pt))
  size(ob,(0,.054),(.2,.054),(.4,.027),(.54,.001))
 if name in ('cello','circle','spark'):bowstroke()
