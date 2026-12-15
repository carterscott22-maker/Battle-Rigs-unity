# export_weapon.py WEAPON.fbx outdir Name len_game grip support muzzle tri_target
import sys, json, bpy, math, os
from mathutils import Vector, Matrix
src, outdir, name, L, G, S, M, tri = sys.argv[-8:]
L = float(L); G = Vector(json.loads(G)); S = Vector(json.loads(S)); M = Vector(json.loads(M)); tri = int(tri)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src)
obs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
bpy.ops.object.select_all(action='DESELECT')
for o in obs: o.select_set(True)
bpy.context.view_layer.objects.active = obs[0]
if len(obs) > 1: bpy.ops.object.join()
o = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
def tris(): return sum(len(p.vertices) - 2 for p in o.data.polygons)
t0 = tris()
if t0 > tri:
    m = o.modifiers.new('dec', 'DECIMATE'); m.decimate_type = 'COLLAPSE'; m.use_collapse_triangulate = True
    m.ratio = tri / t0 * 0.98
    bpy.ops.object.modifier_apply(modifier='dec')
print('TRIS', t0, '->', tris())
# native: +Y barrel, +Z up, +X gun-right. Target (Blender, exported for Unity): barrel -Y, up +Z, pivot at grip, length L
s = L / 0.998
T = Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation(-G)
o.data.transform(T); o.data.update(); o.name = name; o.data.name = name
def empty(n, p):
    e = bpy.data.objects.new(n, None); e.empty_display_size = 0.03; bpy.context.scene.collection.objects.link(e)
    e.location = (T @ p); e.parent = o; return e
empty('Grip', G); empty('Support', S); empty('Muzzle', M)
# texture -> 512 png
img = [i for i in bpy.data.images if i.size[0] > 0][0]
img.scale(512, 512); png = os.path.join(outdir, f'{name}_BaseColor.png')
img.filepath_raw = png; img.file_format = 'PNG'; img.save()
img.filepath = png
vs = [v.co for v in o.data.vertices]
print('SIZE', [round(max(v[i] for v in vs) - min(v[i] for v in vs), 3) for i in range(3)])
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.fbx(filepath=os.path.join(outdir, f'{name}.fbx'), use_selection=True, object_types={'MESH', 'EMPTY'},
    apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', bake_space_transform=True,
    axis_forward='-Z', axis_up='Y', path_mode='STRIP', embed_textures=False, mesh_smooth_type='FACE', add_leaf_bones=False)
print('EXPORTED')
