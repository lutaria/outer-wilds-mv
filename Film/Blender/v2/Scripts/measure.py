exec(open('Scripts/contact.py').read().split('for n,cs in checks.items():')[0])
def fmt(v):return tuple(round(x,3)for x in v)
for n in ['tablet','input','take','fit','cello']:
 bpy.ops.wm.open_mainfile(filepath=str(D/f'Scenes/{n}.blend'))
 s=bpy.context.scene;B=bpy.data.objects
 a=B['HatchlingSuit.Rig' if n!='cello'else 'Cellist.Rig']
 for u in [.02,.22,.37,.56,.7,.85,.97]:
  s.frame_set(round(1+u*(s.frame_end-1)));dg=bpy.context.evaluated_depsgraph_get()
  def worldpt(j):
   b=a.pose.bones[j];return a.matrix_world@b.head
  f=handgroup(a,'右');w=[v for o in f for v in vpos(o,dg)]
  b=B.get('Binary.Rig')
  if b:
   o=next(o for o in b.children if '全ての親' in o.name)
   vv,fs=vpos(o,dg,True);tree=BVHTree.FromPolygons(vv,fs);q=min(w,key=lambda v:tree.find_nearest(v)[3])
   print('**',n,u,'hand',fmt(q),'nearest',fmt(tree.find_nearest(q)[0]),'core',fmt(b.location),'relative',fmt((q-b.location)/b.scale.x),'index2',fmt(worldpt('右人指２')))
  if n=='tablet' or n=='input':
   print('**',n,u,fmt(worldpt('右腕')),fmt(worldpt('右手首')),fmt(worldpt('右人指２')),fmt(max(w,key=lambda x:x.x)))
  if n=='cello':
   bobj=next(o for o in a.children if '弓' in o.name);so=next(o for o in a.children if '弦楽器' in o.name)
   vv,fs=vpos(so,dg,True);tree=BVHTree.FromPolygons(vv,fs);q=min(vpos(bobj,dg),key=lambda v:tree.find_nearest(v)[3])
   v=tree.find_nearest(q)[0]-q
   print('**',n,u,fmt(a.matrix_world.inverted().to_3x3()@v),fmt(a.matrix_world.inverted().to_3x3()@(q-worldpt('弓'))))
