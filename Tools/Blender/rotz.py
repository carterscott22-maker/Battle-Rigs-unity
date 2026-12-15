import bpy,sys,math
from mathutils import Matrix
src,out,deg=sys.argv[-3:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=src)
R=Matrix.Rotation(math.radians(float(deg)),4,'Z')
for o in bpy.context.scene.objects:
  if o.parent is None: o.matrix_world=R@o.matrix_world
for o in bpy.context.scene.objects: o.select_set(o.type=='MESH')
bpy.context.view_layer.objects.active=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
for im in bpy.data.images:
  try: im.pack()
  except Exception as e: print('PACK',e)
bpy.ops.export_scene.fbx(filepath=out,use_selection=False,path_mode='COPY',embed_textures=True)
