import bpy,sys,os
sys.path.insert(0,os.path.abspath('Scripts'))
from device import *
for j in [2,6,8,9]:
 bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f'../../../Production/Scenes/S0{j}.blend'))
 for o in bpy.context.scene.objects:
  if o.type!='ARMATURE' or '.00' in o.name:continue
  print('#',o.name)
  for b in o.pose.bones:
   if b.name in '上半身 頭 右腕 左腕 右ひじ 左ひじ 右手首 左手首 弓 提灯 楽器 杖 光球 右扉 門1 封印1 座標1 石板1'.split():
    print('#',b.name,b.parent and b.parent.name,tuple(round(x,2)for x in b.bone.matrix_local.to_quaternion()),tuple(round(x,3)for x in b.bone.head_local),b.rotation_mode, [(round(k,3))for k in b.location],[(round(k,3))for k in b.rotation_quaternion])
  if o.name in ['Solanum.Rig','Cellist.Rig','HatchlingSuit.Rig','Vault.Rig','Campfire.Rig']:
   print('#',[(c.name, c.parent_type, c.parent_bone, [tuple(round(x,2) for x in c.bound_box[k])for k in [0,6]]) for c in o.children if any(a in c.name for a in ['弓','楽','杖','頭','封印','光球','左手首','右手首'])])
 if j==2:
  s=bpy.context.scene
  print('#',[(x.name,x.use_nodes,x.cycles.emission_sampling)for x in bpy.data.materials][:45])
  for i in [1,65,120]:
   s.frame_set(i)
   for r,b in [('Gate','門1'),('Vault','封印1'),('Vault','右扉')]:
    bb=bpy.data.objects[r+'.Rig'].pose.bones[b];print('#motion',i,b,tuple(round(x,3)for x in bb.location),tuple(round(x,3)for x in bb.rotation_quaternion))
