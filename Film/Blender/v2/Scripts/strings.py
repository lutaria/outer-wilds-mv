exec(open('Scripts/contact.py').read().split('for n,cs in checks.items():')[0])
from mathutils import Matrix
bpy.ops.wm.open_mainfile(filepath=str(D/'Scenes/cello.blend'));s=bpy.context.scene;a=bpy.data.objects['Cellist.Rig'];bb=a.pose.bones['弓']
def vec(v):return tuple(round(y,3)for y in v)
for u in [.0,.13,.25,.37,.51,.64,.77,.88,.99]:
 s.frame_set(round(1+u*(s.frame_end-1)));dg=bpy.context.evaluated_depsgraph_get()
 o=next(c for c in a.children if '弓'in c.name);v=[a.matrix_world.inverted()@q for q in vpos(o,dg)]
 q=next(c for c in a.children if '弦楽器' in c.name);p=[a.matrix_world.inverted()@q for q in vpos(q,dg)]
 print('TEST',u,vec(bb.head),'bow',vec(sorted(v,key=lambda q:q.z)[-1]),'string',vec(min([x for x in p if abs(x.z-1.15)<.05],key=lambda q:q.y)))
print('STRINGS',[(c.name,len(c.data.vertices),[x.name for x in c.data.materials])for c in a.children if '弓'in c.name or '弦' in c.name])
