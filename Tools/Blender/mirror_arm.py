# mirror_arm.py IN.fbx OUT.fbx : rebuild Right_ arm/hand bones + weights from Left_ (model mirrored in Y)
import sys, bpy
from mathutils import Vector
from mathutils.kdtree import KDTree
src, out = sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src)
arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
me = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
PARTS = ('Shoulder', 'UpperArm', 'LowerArm', 'Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
def is_arm(n, side): return n.startswith(side + '_') and any(p in n for p in PARTS)
AW = arm.matrix_world; AWi = AW.inverted()
def mir(v): return Vector((v.x, -v.y, v.z))
# 1. bones (edit mode, world-space mirror)
bpy.context.view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
moved = 0
for b in eb:
    if is_arm(b.name, 'Right'):
        L = eb.get('Left_' + b.name[6:])
        if L is None: continue
        b.use_connect = False
        hw = mir(AW @ L.head); tw = mir(AW @ L.tail); zw = mir((AW.to_3x3() @ L.z_axis))
        b.head = AWi @ hw; b.tail = AWi @ tw; b.align_roll(AWi.to_3x3() @ zw); moved += 1
bpy.ops.object.mode_set(mode='OBJECT')
print('BONES mirrored', moved)
# 2. weights: right-side arm vertices copy weights from mirrored nearest left vertex
mw = me.matrix_world
co = [mw @ v.co for v in me.data.vertices]
kd = KDTree(len(co))
for i, c in enumerate(co): kd.insert(c, i)
kd.balance()
names = {g.index: g.name for g in me.vertex_groups}
byname = {g.name: g for g in me.vertex_groups}
changed = 0; far = 0
for v in me.data.vertices:
    rw = sum(g.weight for g in v.groups if is_arm(names[g.group], 'Right'))
    if rw < 0.05 or co[v.index].y > -0.02: continue
    c, j, d = kd.find(mir(co[v.index]))
    if d > 0.03: far += 1
    src_groups = [(names[g.group], g.weight) for g in me.data.vertices[j].groups]
    for g in list(v.groups): byname[names[g.group]].remove([v.index])
    for n, w in src_groups:
        if n.startswith('Left_'): n = 'Right_' + n[5:]
        elif n.startswith('Right_'): n = 'Left_' + n[6:]
        if n not in byname: byname[n] = me.vertex_groups.new(name=n)
        byname[n].add([v.index], w, 'REPLACE')
    changed += 1
print('VERTS reweighted', changed, 'with no close mirror partner', far)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.fbx(filepath=out, use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=False,
    apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', axis_forward='-Z', axis_up='Y', path_mode='COPY', embed_textures=True)
print('EXPORTED')
