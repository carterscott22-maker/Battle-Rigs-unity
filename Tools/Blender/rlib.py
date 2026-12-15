# Rigfall Blender style kit: rounded toy shapes + painted-look materials (worn light edges, dark crevices).
import bpy, math
from mathutils import Vector
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return [x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in c]+[1]
M={}
LOW=False
def mat(name, hexc, rough=0.75, emit=0, edge=0.5, grime=0.5):
    if name in M: return M[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=rough
    base=lin(hexc)
    if emit:
        b.inputs['Base Color'].default_value=base; b.inputs['Emission Color'].default_value=base; b.inputs['Emission Strength'].default_value=emit
    else:
        geo=nt.nodes.new('ShaderNodeNewGeometry'); ramp=nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position=0.5; ramp.color_ramp.elements[1].position=0.53
        ao=nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=0.12
        noise=nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=6; noise.inputs['Detail'].default_value=3
        light=[min(1,c+0.12*edge+c*0.6*edge) for c in base[:3]]+[1]; dark=[c*0.5 for c in base[:3]]+[1]
        mix0=nt.nodes.new('ShaderNodeMix'); mix0.data_type='RGBA'; mix0.inputs[6].default_value=[c*0.86 for c in base[:3]]+[1]; mix0.inputs[7].default_value=base
        nt.links.new(noise.outputs['Fac'], mix0.inputs['Factor'])
        mix1=nt.nodes.new('ShaderNodeMix'); mix1.data_type='RGBA'; mix1.inputs[7].default_value=light
        nt.links.new(mix0.outputs[2], mix1.inputs[6]); nt.links.new(geo.outputs['Pointiness'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], mix1.inputs['Factor'])
        pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=grime*2
        nt.links.new(ao.outputs['AO'], pw.inputs[0])
        mix2=nt.nodes.new('ShaderNodeMix'); mix2.data_type='RGBA'; mix2.inputs[6].default_value=dark
        nt.links.new(mix1.outputs[2], mix2.inputs[7]); nt.links.new(pw.outputs[0], mix2.inputs['Factor'])
        nt.links.new(mix2.outputs[2], b.inputs['Base Color'])
    M[name]=m; return m
def new_piece(name, offset):
    e=bpy.data.objects.new(name,None); e.location=offset; bpy.context.scene.collection.objects.link(e); return e
def _fin(o, m, parent, round_, subd):
    o.data.materials.append(m)
    for v in o.data.vertices: v.co=Vector((v.co.x*o.scale.x, v.co.y*o.scale.y, v.co.z*o.scale.z))
    o.scale=(1,1,1); bpy.context.view_layer.update()
    if round_:
        d=sorted(o.dimensions); b=o.modifiers.new('bev','BEVEL'); b.width=d[0]*round_*(0.35 if LOW else 0.5); b.segments=1 if LOW else 3
    if subd and not LOW: s=o.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=subd
    for p in o.data.polygons: p.use_smooth=True
    o.parent=parent; o.location=o.location  # local to parent
    return o
def box(P, loc, size, m, round_=0.25, rot=(0,0,0), subd=1):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object
    o.location=loc; o.scale=size; o.rotation_euler=[math.radians(r) for r in rot]
    return _fin(o,m,P,round_,subd)
def cyl(P, loc, r, d, m, axis='Z', round_=0.15, verts=32, subd=1, rot=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=min(verts,12) if LOW else verts, radius=r, depth=d); o=bpy.context.object
    o.location=loc; o.rotation_euler=rot or {'X':(math.radians(90),0,0),'Y':(0,math.radians(90),0),'Z':(0,0,0)}[axis]
    return _fin(o,m,P,round_,subd)
def ball(P, loc, size, m, subd=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12 if LOW else 32, ring_count=7 if LOW else 16, radius=0.5); o=bpy.context.object
    o.location=loc; o.scale=size; return _fin(o,m,P,0,subd)
def cone(P, loc, r1, r2, d, m, round_=0.1, verts=24, subd=1):
    bpy.ops.mesh.primitive_cone_add(vertices=min(verts,10) if LOW else verts, radius1=r1, radius2=r2, depth=d); o=bpy.context.object
    o.location=loc; return _fin(o,m,P,round_,subd)
