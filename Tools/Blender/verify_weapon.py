import sys, bpy, math
from mathutils import Vector
fbx, png, out = sys.argv[-3:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
for o in bpy.context.scene.objects:
    print('OBJ', o.type, o.name, 'world', [round(x, 3) for x in o.matrix_world.translation], 'parent', o.parent.name if o.parent else None)
me = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
vs = [me.matrix_world @ v.co for v in me.data.vertices]
for i, a in enumerate('XYZ'): print('EXTENT', a, round(min(v[i] for v in vs), 3), round(max(v[i] for v in vs), 3))
img = bpy.data.images.load(png)
for m in me.data.materials:
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; e = nt.nodes.new('ShaderNodeEmission'); o_ = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o_.inputs[0])
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 6; sc.render.resolution_x = sc.render.resolution_y = 600
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.6, 0.62, 0.66, 1)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 0.8
c = (sum(vs, Vector()) / len(vs))
for name, d in (('side', (1, 0, 0)), ('q', (0.7, -0.5, 0.5))):
    cam.location = c + Vector(d).normalized() * 3; cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{out}_{name}.png'; bpy.ops.render.render(write_still=True)
