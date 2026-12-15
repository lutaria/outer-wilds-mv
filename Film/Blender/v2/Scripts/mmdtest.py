import bpy,os
root=os.path.abspath('../../../Characters/Prisoner/MMD/Prisoner.pmx')
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete()
print('OP',bpy.ops.mmd_tools.import_model(filepath=root,scale=.08,types={'MESH','ARMATURE'},clean_model=False,remove_doubles=False,fix_bone_order=False,rename_bones=False,log_level='ERROR'))
a=next(a for a in bpy.context.scene.objects if a.type=='ARMATURE')
print(a.name,len(a.pose.bones),[b.name for b in a.pose.bones][:12])
for b in a.data.bones:
 if b.name in ['頭','右腕']:print(b.name,b.head_local,b.matrix_local.to_quaternion())
