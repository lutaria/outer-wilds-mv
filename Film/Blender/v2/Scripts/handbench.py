import bpy,math,sys
from mathutils import Euler
b=bpy.data.objects
def pose(a,n,d):
 bone=a.pose.bones[n];q=bone.bone.matrix_local.to_quaternion()
 bone.rotation_quaternion=q.inverted()@Euler(tuple(map(math.radians,(d,0,0))),'XYZ').to_quaternion()@q
def points(o,mx):
 o=o.evaluated_get(bpy.context.evaluated_depsgraph_get());mat=mx@o.matrix_world;return [mat@v.co for v in o.data.vertices]
for n in ['Solanum','Chert']:
 a=b[n+'.Rig']
 f=[o for o in a.children if o.type=='MESH'and any(x in o.name for x in ['右'+z for z in ['手首','人指','親指','中指','薬指','小指']])]
 for x in ([-34,-35,-36,-37,-38]if n=='Solanum' else[-16,-9,-3,-2,-1,0,1]):
  pose(a,'右ひじ',x);pose(a,'右手首',0 if n=='Solanum' else .65*x)
  bpy.context.view_layer.update()
  if n=='Solanum':mx=b['Resonator'].matrix_world.inverted();h=.023
  else:
   mx=a.matrix_world.inverted();body=next(o for o in a.children if o.type=='MESH'and '楽器'in o.name)
   h=max(v.z for v in points(body,mx))
  print(n,x,'z/min',[(o.name.split(' ')[1],round(min(v.z-h for v in points(o,mx))*1000,1)) for o in f])
