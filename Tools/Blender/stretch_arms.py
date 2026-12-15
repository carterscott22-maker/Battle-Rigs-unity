# stretch_arms.py IN.fbx OUT.fbx arm_factor hand_factor
import sys, bpy
op, out, f, h = sys.argv[-4], sys.argv[-3], float(sys.argv[-2]), float(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=op)
arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
def L(n): return arm.data.bones[n].length
before = {s: L(f'{s}_UpperArm') + L(f'{s}_LowerArm') for s in ('Left', 'Right')}
for s in ('Left', 'Right'):
    for n in (f'{s}_LowerArm', f'{s}_Hand'): arm.data.bones[n].inherit_scale = 'NONE'
    arm.pose.bones[f'{s}_UpperArm'].scale = (1, f, 1)
    arm.pose.bones[f'{s}_LowerArm'].scale = (1, f, 1)
    arm.pose.bones[f'{s}_Hand'].scale = (h, h, h)
bpy.context.view_layer.update()
for m in meshes:
    mods = [md for md in m.modifiers if md.type == 'ARMATURE']
    bpy.context.view_layer.objects.active = m
    for md in mods: bpy.ops.object.modifier_apply(modifier=md.name)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')
for s in ('Left', 'Right'):
    for n in (f'{s}_LowerArm', f'{s}_Hand'): arm.data.bones[n].inherit_scale = 'FULL'
for m in meshes:
    md = m.modifiers.new('Armature', 'ARMATURE'); md.object = arm
after = {s: L(f'{s}_UpperArm') + L(f'{s}_LowerArm') for s in ('Left', 'Right')}
print('ARMLEN before', before, 'after', after)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.fbx(filepath=out, use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=False,
    apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', path_mode='COPY', embed_textures=True)
print('EXPORTED')
