# Re-import every exported map FBX with its PNG and render a check lineup next to Jax.
import bpy, math, sys, os, glob
from mathutils import Vector
d, jax, out = sys.argv[-3:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
names=['ENV_Wall_1','ENV_Wall_2','ENV_Wall_3','ENV_EdgeWall_1','ENV_EdgeWall_2','ENV_Crate_1','ENV_Crate_2','ENV_Crate_3','ENV_Bush_1','ENV_Bush_2','ENV_Bush_3','ENV_Lamp','ENV_SpawnPad','ENV_Puddle_1','ENV_Puddle_2']
y=1.0
for n in names:
    before=set(sc.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(d,n+'.fbx'))
    img=bpy.data.images.load(os.path.join(d,n+'_BaseColor.png'))
    for o in set(sc.objects)-before:
        if o.type!='MESH': continue
        m=o.active_material; nt=m.node_tree; b=[x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'][0]
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=img; nt.links.new(t.outputs[0], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value=0.85
        o.location.y = y + 0.5; o.location.x=0
    y += 1.25
before=set(sc.objects); bpy.ops.import_scene.fbx(filepath=jax)
for o in set(sc.objects)-before:
    if o.parent is None: o.scale=[s*1.35 for s in o.scale]; o.location=(0.3,0,0)
bpy.ops.mesh.primitive_plane_add(size=1); g=bpy.context.object; g.scale=(6,y+3,1); g.location=(0,y/2,0)
gm=bpy.data.materials.new('ground'); gm.use_nodes=True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.32,0.36,0.3,1); g.data.materials.append(gm)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=32; sc.render.resolution_x=2200; sc.render.resolution_y=640; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0.6,0.65,0.72,1)
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sun.data.energy=3; sun.rotation_euler=(math.radians(45),math.radians(15),math.radians(-40)); sc.collection.objects.link(sun)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=y+0.6
c=Vector((0,y/2,0.8)); a=math.radians(-20); e=math.radians(28)
cam.location=c+Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))*25; cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=out; bpy.ops.render.render(write_still=True)
