import bpy
for r in bpy.context.scene.objects:
 if r.type=='ARMATURE':
  for obj in r.children:
   if obj.type!='MESH':continue
   for m in obj.data.materials:
    if m.node_tree:
     for b in m.node_tree.nodes:
      if b.type=='BSDF_PRINCIPLED' and b.inputs['Emission Strength'].default_value>0:print('EM',r.name,m.name,round(b.inputs['Emission Strength'].default_value,2))
