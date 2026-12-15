# Procedural Pioneer Rig. Faces +X, left = +Y, ~2.0 tall (Jax = 1.0). Parts parented to empties named per the art guide.
import bpy, math, sys
from mathutils import Vector
out_blend = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return [x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in c]+[1]
M={}
def mat(name, hexc, rough=0.7, emit=0, edge=0.35):
    if name in M: return M[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=rough
    if emit:
        b.inputs['Base Color'].default_value=lin(hexc); b.inputs['Emission Color'].default_value=lin(hexc); b.inputs['Emission Strength'].default_value=emit
    else:
        # painted look: lighter worn edges, darker crevices
        geo=nt.nodes.new('ShaderNodeNewGeometry'); ramp=nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position=0.5; ramp.color_ramp.elements[1].position=0.56
        ao=nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=0.25
        base=lin(hexc); light=[min(1,c*1.0+0.18*edge+c*edge) for c in base[:3]]+[1]; dark=[c*0.45 for c in base[:3]]+[1]
        mix1=nt.nodes.new('ShaderNodeMix'); mix1.data_type='RGBA'; mix1.inputs[6].default_value=base; mix1.inputs[7].default_value=light
        nt.links.new(geo.outputs['Pointiness'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], mix1.inputs['Factor'])
        mix2=nt.nodes.new('ShaderNodeMix'); mix2.data_type='RGBA'; mix2.inputs[6].default_value=dark
        nt.links.new(mix1.outputs[2], mix2.inputs[7]); nt.links.new(ao.outputs['AO'], mix2.inputs['Factor'])
        nt.links.new(mix2.outputs[2], b.inputs['Base Color'])
    M[name]=m; return m
OLIVE=mat('olive','#76824A'); TAN=mat('tan','#CDB98C'); DARK=mat('dark','#3A3F47'); DARKER=mat('darker','#24272D')
ORANGE=mat('orange','#E8862A'); RED=mat('red','#C8352E'); CYAN=mat('cyan','#4FF4FF',.3,8); STEEL=mat('steel','#7A7E87',.5)
parts={}
def part(name, pivot):
    e=bpy.data.objects.new(name,None); e.location=pivot; sc.collection.objects.link(e); parts[name]=e; return e
def fin(o, m, parent, round_=0.3, subd=1):
    o.data.materials.append(m)
    for v in o.data.vertices: v.co=Vector((v.co.x*o.scale.x, v.co.y*o.scale.y, v.co.z*o.scale.z))
    o.scale=(1,1,1); bpy.context.view_layer.update()
    if round_:
        d=sorted(o.dimensions); b=o.modifiers.new('bev','BEVEL'); b.width=d[0]*round_*0.5; b.segments=3
    if subd: s=o.modifiers.new('sub','SUBSURF'); s.levels=s.render_levels=subd
    for p in o.data.polygons: p.use_smooth=True
    mw=o.matrix_world.copy(); o.parent=parent; o.matrix_world=mw
    return o
def box(parent, loc, size, m, round_=0.3, rot=(0,0,0), subd=1):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object
    o.location=loc; o.scale=size; o.rotation_euler=[math.radians(r) for r in rot]; bpy.context.view_layer.update()
    return fin(o,m,parent,round_,subd)
def cyl(parent, loc, r, d, m, axis='Z', round_=0.15, verts=32, subd=1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d); o=bpy.context.object
    o.location=loc; o.rotation_euler={'X':(math.radians(90),0,0),'Y':(0,math.radians(90),0),'Z':(0,0,0)}[axis]
    bpy.context.view_layer.update(); return fin(o,m,parent,round_,subd)
# legs
for s,nm in ((1,'Legs_L'),(-1,'Legs_R')):
    y=0.33*s; P=part(nm,(0,y,0.86))
    box(P,(0.06,y,0.09),(0.62,0.4,0.18),DARK,0.35)
    box(P,(0.3,y,0.13),(0.16,0.36,0.12),TAN,0.4)
    box(P,(0.06,y,0.21),(0.5,0.34,0.06),ORANGE,0.3,subd=0)
    box(P,(0.0,y,0.45),(0.36,0.32,0.42),OLIVE,0.3)
    box(P,(0.2,y,0.55),(0.1,0.26,0.24),TAN,0.4)
    cyl(P,(0,y,0.72),0.13,0.3,DARKER,'X')
    box(P,(0,y,0.86),(0.34,0.3,0.26),OLIVE,0.3)
H=part('Hips',(0,0,0.98))
box(H,(0,0,0.98),(0.5,0.8,0.22),DARK,0.3)
cyl(H,(0,0,1.08),0.2,0.16,DARKER)
T=part('Torso',(0,0,1.1))
box(T,(0,0,1.45),(0.9,1.2,0.72),OLIVE,0.25)
box(T,(0.38,0,1.45),(0.2,0.8,0.52),TAN,0.35)
for z in (1.27,1.63): box(T,(0.47,0,z),(0.05,0.7,0.05),ORANGE,0.3,subd=0)
cyl(T,(0.5,0,1.45),0.17,0.08,DARKER,'Y'); cyl(T,(0.53,0,1.45),0.12,0.06,CYAN,'Y',round_=0.3)
box(T,(-0.48,0,1.5),(0.16,0.8,0.5),DARK,0.3)
for y in (-0.22,0.22): cyl(T,(-0.57,y,1.4),0.08,0.08,DARKER,'Y')
box(T,(0,0,1.85),(0.6,0.7,0.12),DARK,0.4)
for s in (1,-1): box(T,(0,0.66*s,1.62),(0.6,0.3,0.36),TAN,0.35)
# arms
for s,nm in ((1,'Arm_L'),(-1,'Arm_R')):
    y=0.86*s; A=part(nm,(0,y,1.6))
    cyl(A,(0,y,1.55),0.12,0.28,DARKER,'X')
    box(A,(0,y,1.3),(0.3,0.28,0.4),DARK,0.3)
    cyl(A,(0,y,1.08),0.11,0.24,DARKER,'X')
    box(A,(0.08,y,0.9),(0.42,0.36,0.36),OLIVE,0.3)
    if nm=='Arm_L':
        box(A,(0.34,y,0.86),(0.36,0.44,0.42),TAN,0.45)
        for z in (0.95,0.86,0.77): box(A,(0.53,y,z),(0.04,0.38,0.06),DARK,0.4,subd=0)
    else:
        cyl(A,(0.55,y,0.92),0.13,0.9,DARK,'Y')
        cyl(A,(0.55,y,0.92),0.15,0.18,TAN,'Y')
        cyl(A,(1.02,y,0.92),0.16,0.16,DARKER,'Y')
        cyl(A,(1.11,y,0.92),0.08,0.04,DARKER,'Y',round_=0)
        box(A,(0.3,y,0.92),(0.06,0.42,0.42),ORANGE,0.3,subd=0)
# rocket pods
for s,nm in ((1,'Pod_L'),(-1,'Pod_R')):
    y=0.5*s; Pd=part(nm,(0,y,1.9))
    box(Pd,(0,y,2.02),(0.5,0.38,0.3),OLIVE,0.3)
    box(Pd,(0.0,y,2.19),(0.46,0.34,0.05),ORANGE,0.3,subd=0)
    for dy in (-0.09,0.09):
        for dz in (-0.07,0.07):
            cyl(Pd,(0.24,y+dy,2.02+dz),0.055,0.06,DARKER,'Y',round_=0.1); cyl(Pd,(0.255,y+dy,2.02+dz),0.04,0.04,RED,'Y',round_=0.3)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print('PARTS', {k:len(v.children) for k,v in parts.items()})
