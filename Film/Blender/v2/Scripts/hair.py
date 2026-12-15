import bpy
from mathutils import Vector as V
def hairgap(a,verbose=False):
 fac=bpy.context.evaluated_depsgraph_get()
 def pair(part):
  o=next(c for c in a.children if part in c.name);ob=o.evaluated_get(fac);me=ob.data
  idx=next(i for i,mt in enumerate(me.materials) if mt.name.startswith('Ivory'))
  def pt(j):return a.matrix_world.inverted()@ob.matrix_world@me.vertices[j].co
  if part=='弓':
   w=sorted([pt(i) for i in set(k for f in me.polygons if f.material_index==idx for k in f.vertices)],key=lambda v:v.x)
   return (sum(w[:6],V())/6,sum(w[-6:],V())/6)
  w=sorted([pt(i)for i in set(k for f in me.polygons if f.material_index==idx for k in f.vertices)],key=lambda v:v.z)
  return sum(w[24:48],V())/24,sum(w[48:72],V())/24
 b1,b2=pair('弓');s1,s2=pair('弦楽器');u=b2-b1;v=s2-s1
 t=((s1.x-b1.x)*v.z-(s1.z-b1.z)*v.x)/(u.x*v.z-u.z*v.x)
 hit=b1+t*u;target=s1+((hit.z-s1.z)/v.z)*v
 if verbose:print('GAP',tuple(round(x,3)for x in hit),tuple(round(x,3)for x in target),round(target.y-hit.y,5))
 return target.y-hit.y
if __name__=='__main__':
 a=bpy.data.objects['Cellist.Rig'];s=bpy.context.scene
 for i in range(1,169,8):s.frame_set(i);hairgap(a,True)
