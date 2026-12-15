# Procedural Jax mock-up. Faces +X, left = +Y, height 1.0.
import bpy, math, sys
from mathutils import Vector
out_blend = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return [x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in c]+[1]
M={}
def mat(name, hexc, rough=0.65, emit=0):
    if name in M: return M[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(hexc); b.inputs['Roughness'].default_value=rough
    if emit: b.inputs['Emission Color'].default_value=lin(hexc); b.inputs['Emission Strength'].default_value=emit
    M[name]=m; return m
MAROON=mat('maroon','#8A2A34'); CHAR=mat('charcoal','#33363E'); GREY=mat('grey','#7A7E87',.55)
DARK=mat('dark','#1E2025',.5); RED=mat('red','#C0303A'); CYAN=mat('cyan','#4FF4FF',.3,6); LGREY=mat('lgrey','#A9ADB5',.5)
col=bpy.data.collections.new('JaxMock'); bpy.context.scene.collection.children.link(col)
def fin(o, m, subd, bev):
    col.objects.link(o)
    o.data.materials.append(m)
    bpy.context.view_layer.update()
    me=o.data; 
    for v in me.vertices: v.co=Vector((v.co.x*o.scale.x, v.co.y*o.scale.y, v.co.z*o.scale.z))
    o.scale=(1,1,1)
    if bev:
        dims=sorted(o.dimensions); b=o.modifiers.new('bev','BEVEL'); b.width=min(bev*8, dims[0]*0.3); b.segments=3; b.limit_method='NONE'
    if subd: s=o.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=subd
    for p in o.data.polygons: p.use_smooth=True
    return o
def box(name, loc, size, m, subd=2, bev=0.012, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object
    bpy.context.scene.collection.objects.unlink(o)
    o.name=name; o.location=loc; o.scale=size; o.rotation_euler=[math.radians(r) for r in rot]
    return fin(o,m,subd,bev)
def cyl(name, loc, r, d, m, rot=(0,0,0), subd=1, bev=0.006, verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d); o=bpy.context.object
    bpy.context.scene.collection.objects.unlink(o)
    o.name=name; o.location=loc; o.rotation_euler=[math.radians(x) for x in rot]
    return fin(o,m,subd,bev)
def ball(name, loc, size, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.5); o=bpy.context.object
    bpy.context.scene.collection.objects.unlink(o)
    o.name=name; o.location=loc; o.scale=size; return fin(o,m,0,0)
for s in (1,-1):
    y=0.085*s
    box(f'boot{s}',(0.02,y,0.05),(0.2,0.13,0.1),CHAR,bev=0.02)
    box(f'sole{s}',(0.02,y,0.012),(0.21,0.14,0.025),DARK,subd=1)
    box(f'shin{s}',(0.0,y,0.15),(0.12,0.11,0.12),CHAR)
    box(f'knee{s}',(0.055,y,0.19),(0.05,0.09,0.08),GREY,bev=0.015)
    box(f'thigh{s}',(0.0,y,0.27),(0.13,0.12,0.12),MAROON)
    # arms: A-pose, out and down
    box(f'pad{s}',(0.0,0.2*s,0.56),(0.15,0.13,0.1),GREY,bev=0.02,rot=(-20*s,0,0))
    box(f'uarm{s}',(0.0,0.235*s,0.47),(0.1,0.09,0.15),MAROON,rot=(-28*s,0,0))
    box(f'farm{s}',(0.0,0.285*s,0.36),(0.1,0.09,0.13),CHAR,rot=(-30*s,0,0))
    box(f'cuff{s}',(0.0,0.31*s,0.3),(0.11,0.1,0.04),GREY,rot=(-30*s,0,0),subd=1)
    ball(f'glove{s}',(0.01,0.33*s,0.24),(0.12,0.11,0.12),DARK)
box('hips',(0,0,0.34),(0.18,0.27,0.08),CHAR)
box('belt',(0,0,0.375),(0.19,0.28,0.03),DARK,subd=1)
box('torso',(0,0,0.47),(0.21,0.3,0.2),MAROON,bev=0.03)
box('vest',(0.03,0,0.47),(0.17,0.27,0.17),CHAR,bev=0.02)
for i,y in enumerate((-0.08,0,0.08)):
    box(f'pouch{i}',(0.12,y,0.43),(0.04,0.06,0.07),GREY,bev=0.01)
    cyl(f'pin{i}',(0.13,y,0.475),0.013,0.01,MAROON,rot=(90,0,0))
box('pack',(-0.15,0,0.5),(0.1,0.24,0.22),CHAR,bev=0.02)
for s in (1,-1): box(f'vent{s}',(-0.2,0.07*s,0.4),(0.04,0.05,0.05),CYAN,subd=1)
box('tri',(-0.2,0,0.53),(0.01,0.07,0.05),GREY,subd=0)
cyl('neck',(0,0,0.6),0.08,0.06,DARK)
# head
ball('helmet',(0,0,0.8),(0.42,0.44,0.38),CHAR)
def shell(name, scale, m, cut_loc, cut_size):
    o=ball(name,(0,0,0.8),(0.42*scale,0.44*scale,0.38*scale),m)
    bpy.ops.mesh.primitive_cube_add(size=1); c=bpy.context.object; c.location=cut_loc; c.scale=cut_size; c.hide_render=True; c.hide_viewport=True
    b=o.modifiers.new('cut','BOOLEAN'); b.operation='INTERSECT'; b.object=c; b.solver='EXACT'
    return o
shell('stripe',1.03,RED,(0,0,0.95),(0.6,0.07,0.3))
shell('visorframe',1.05,DARK,(0.25,0,0.81),(0.3,0.6,0.13))
shell('visor',1.075,CYAN,(0.3,0,0.81),(0.3,0.56,0.085))
box('mask',(0.17,0,0.68),(0.11,0.16,0.1),GREY,bev=0.02)
for s in (1,-1):
    cyl(f'filter{s}',(0.2,0.075*s,0.665),0.045,0.04,DARK,rot=(0,90,0))
    cyl(f'filterrim{s}',(0.215,0.075*s,0.665),0.03,0.02,LGREY,rot=(0,90,0))
    cyl(f'ear{s}',(0,0.225*s,0.8),0.07,0.05,DARK,rot=(90,0,0))
    cyl(f'earlight{s}',(0,0.25*s,0.8),0.025,0.01,CYAN,rot=(90,0,0))
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('PARTS', len(col.objects))
