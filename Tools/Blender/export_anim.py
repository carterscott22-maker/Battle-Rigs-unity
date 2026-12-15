import sys, json, bpy
from mathutils import Matrix
op, hj, out = sys.argv[-3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=op)
arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
H = json.load(open(hj))
for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']: bpy.data.objects.remove(o)
arm.animation_data_create(); act = bpy.data.actions.new('Hold_Rifle'); arm.animation_data.action = act
for f in (1, 2):
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.matrix_basis = Matrix(H['pose'][pb.name]) if pb.name in H['pose'] else Matrix.Identity(4)
        pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f)
bpy.context.scene.frame_start = 1; bpy.context.scene.frame_end = 2
bpy.context.view_layer.update()
print('RH', [round(x, 4) for x in (arm.matrix_world @ arm.pose.bones['Right_Hand'].head)])
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True)
bpy.ops.export_scene.fbx(filepath=out, use_selection=True, object_types={'ARMATURE'}, add_leaf_bones=False,
    bake_anim=True, bake_anim_use_all_actions=False, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True,
    apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y')
print('EXPORTED')
