import bpy,sys,os,math,itertools
from mathutils import Vector as V,Euler
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;P=bpy.data.objects['Prisoner.Rig'];a=P.matrix_world.inverted()
def bone(w):return P.pose.bones[w]
def get(index):return next(o for o in P.children if o.name.startswith('Part.'+index+' '))
def coords(i,dg):
 o=get(i).evaluated_get(dg);m=a@o.matrix_world
 return [m@w.co for w in o.data.vertices],[tuple(f.vertices)for f in o.data.polygons]
def mesh(i,dg):
 p,fs=coords(i,dg)
 return BVHTree.FromPolygons(p,fs),p
def nice(v):return tuple(round(z,3)for z in v)
def overlap(tree,dg,indices):
 k=0;distance=999
 for i in indices:
  f,pts=mesh(i,dg);q=tree.overlap(f);k+=len(q)
  distance=min(distance,min(tree.find_nearest(pt)[3]for pt in pts))
 return k,round(distance,4)
def targets():
 b=bone('左手首')
 return nice(b.head),nice(bone('左ひじ').head),nice(bone('左中指１').tail)
def local_angle(q):
 b=bone(q);rp=b.bone.matrix_local.to_quaternion();return [round(math.degrees(x),2)for x in (rp@b.rotation_quaternion@rp.inverted()).to_euler('XYZ')]
def report(fr):
 s.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
 cape,p=mesh('12',dg);body,w=mesh('05',dg);hand=['43','44','46','48','50','52']
 print('SHAWL',fr,targets(),local_angle('左腕'),local_angle('左ひじ'), 'handCape',overlap(cape,dg,hand),'armCape',overlap(cape,dg,['42']),'handChest',overlap(body,dg,hand))
 if fr==135:
  print('BOUNDS',[(z,round(min([v.y for v in p if abs(v.z-z)<.05 and v.x<.41 and v.x>0]or[99]),3),round(min([v.y for v in w if abs(v.z-z)<.05 and v.x<.41 and v.x>0]or[99]),3))for z in [1.05,1.15,1.25,1.35,1.45,1.55,1.65,1.75]])
for fr in range(1,181)if "--all" in sys.argv else [1,46,77,94,110,118,126,135,144,151,160,171,180]:report(fr)
