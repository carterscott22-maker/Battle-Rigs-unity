# Rigfall map pieces (game units: 1 tile = 1, Jax 1.35 tall). build(name, P) adds parts under empty P at the origin.
import bpy, math, random
from mathutils import Vector
import rlib
from rlib import mat, box, cyl, ball, cone, lin
def mats():
    g=globals()
    g.update(SLATE=mat('slate','#6D7686'), SLATED=mat('slate_dark','#4F5664'), STEEL=mat('steel','#8A9099',.5), ORANGE=mat('hazard','#D9772E',grime=.8),
      EDGE=mat('edge','#4B5260'), OLIVE=mat('crate_olive','#7D8448'), OLIVED=mat('crate_frame','#5D6334'), METAL=mat('metal','#9AA0A8',.45),
      POLE=mat('pole','#3A3F47'), LAMP=mat('lamp','#FFD36A',.3,7), PAD=mat('pad','#3D424B'), RING=mat('ring','#4FA8FF',.3,6),
      AMBER=mat('amber','#FFB13B',.3,6), BASEM=mat('bush_base','#237A2C',.85,edge=.1))
def leafmat():
    if 'bush_leaf' in rlib.M: return rlib.M['bush_leaf']
    m=bpy.data.materials.new('bush_leaf'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=0.8
    geo=nt.nodes.new('ShaderNodeNewGeometry'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sep.inputs[0])
    ramp=nt.nodes.new('ShaderNodeValToRGB'); r=ramp.color_ramp
    r.elements[0].position=0.05; r.elements[0].color=lin('#1F7A2A'); r.elements[1].position=0.95; r.elements[1].color=lin('#9BEA52'); r.elements.new(0.55).color=lin('#4CC23A')
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    rlib.M['bush_leaf']=m; return m
def tri_stencil(P, loc, r, m, rot):
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=r, radius2=0, depth=0.02); t=bpy.context.object
    t.location=loc; t.rotation_euler=rot; t.data.materials.append(m); t.parent=P
def wall_base(P):
    box(P,(0,0,0.45),(0.98,0.98,0.9),SLATE,0.06); box(P,(0,0,0.06),(1.0,1.0,0.12),SLATED,0.1); box(P,(0,0,0.94),(1.0,1.0,0.12),STEEL,0.15)
    for dx in (-0.38,0,0.38):
        for dy in (-0.38,0.38): cyl(P,(dx,dy,1.005),0.035,0.025,SLATED,round_=0.3)
def build(name, P):
    mats()
    if name=='ENV_Wall_1':
        wall_base(P)
        for z in (0.3,0.5,0.7): box(P,(0.495,-0.2,z),(0.02,0.5,0.1),ORANGE,0.3,rot=(30,0,0),subd=0)
        box(P,(0.5,0.25,0.5),(0.02,0.3,0.3),SLATED,0.2)
    elif name=='ENV_Wall_2':   # vent grille + chipped corner block
        wall_base(P)
        box(P,(0.5,0,0.5),(0.03,0.6,0.4),SLATED,0.2)
        for z in (0.38,0.46,0.54,0.62): box(P,(0.52,0,z),(0.02,0.52,0.035),POLE,0.3,subd=0)
        box(P,(-0.42,0.42,0.86),(0.2,0.2,0.1),SLATED,0.3)
    elif name=='ENV_Wall_3':   # steel face plate with rivets and a hazard band
        wall_base(P)
        box(P,(0.5,0,0.5),(0.03,0.86,0.66),STEEL,0.15)
        for dy in (-0.36,0.36):
            for z in (0.24,0.76): cyl(P,(0.52,dy,z),0.025,0.02,SLATED,axis='Y',round_=0.3,rot=(0,math.radians(90),0))
        box(P,(0.52,0,0.5),(0.02,0.86,0.1),ORANGE,0.3,subd=0)
    elif name=='ENV_EdgeWall_1' or name=='ENV_EdgeWall_2':
        box(P,(0,0,0.56),(0.98,0.98,1.12),EDGE,0.05); box(P,(0,0,0.06),(1.0,1.0,0.12),SLATED,0.1)
        for sx in (-1,1):
            for y in (-0.3,0.3): box(P,(0.5*sx,y,0.6),(0.06,0.16,0.9),SLATED,0.3)
            box(P,(0.5*sx,0,0.25),(0.04,0.4,0.08),ORANGE,0.3,subd=0)
        for sy in (-1,1):
            for x in (-0.3,0.3): box(P,(x,0.5*sy,0.6),(0.16,0.06,0.9),SLATED,0.3)
        box(P,(0,0,1.18),(0.9,1.0,0.07),STEEL,0.3)
        for y in (-0.4,0,0.4): cyl(P,(0,y,1.15),0.04,0.1,STEEL)
        if name=='ENV_EdgeWall_2':
            box(P,(0,0,1.24),(0.16,0.16,0.06),POLE,0.3); cyl(P,(0,0,1.3),0.06,0.08,AMBER,round_=0.4)
    elif name in ('ENV_Crate_1','ENV_Crate_2'):
        box(P,(0,0,0.45),(0.92,0.92,0.86),OLIVE,0.04)
        for sx in (-1,1):
            for sy in (-1,1):
                box(P,(0.44*sx,0.44*sy,0.45),(0.08,0.08,0.9),OLIVED,0.3)
                for z in (0.04,0.86): box(P,(0.44*sx,0.44*sy,z),(0.11,0.11,0.1),METAL,0.35)
        for z in (0.04,0.86):
            for sy in (-1,1): box(P,(0,0.44*sy,z),(0.9,0.08,0.08),OLIVED,0.3)
            for sx in (-1,1): box(P,(0.44*sx,0,z),(0.08,0.9,0.08),OLIVED,0.3)
        if name=='ENV_Crate_1':
            tri_stencil(P,(0.465,0,0.45),0.17,OLIVED,(0,math.radians(90),0)); box(P,(0.465,0,0.66),(0.01,0.5,0.05),OLIVED,0.2,subd=0)
        else:   # strapped lid with a handle
            for y in (-0.22,0.22): box(P,(0,y,0.45),(0.94,0.07,0.92),METAL,0.3,subd=0)
            box(P,(0.47,0,0.62),(0.04,0.22,0.05),POLE,0.4)
    elif name=='ENV_Crate_3':   # big crate with a smaller one stacked on top
        box(P,(0,0,0.28),(0.92,0.92,0.54),OLIVE,0.05)
        for sx in (-1,1):
            for sy in (-1,1): box(P,(0.44*sx,0.44*sy,0.28),(0.08,0.08,0.56),OLIVED,0.3)
        box(P,(0,0,0.55),(0.94,0.94,0.06),OLIVED,0.3)
        box(P,(-0.08,0.1,0.72),(0.5,0.5,0.32),OLIVE,0.08)
        for sx in (-1,1):
            for sy in (-1,1): box(P,(-0.08+0.23*sx,0.1+0.23*sy,0.72),(0.06,0.06,0.33),OLIVED,0.3)
        tri_stencil(P,(0.465,0,0.28),0.12,OLIVED,(0,math.radians(90),0))
    elif name.startswith('ENV_Bush_'):
        seed=int(name[-1]); random.seed(seed); L=leafmat()
        box(P,(0,0,0.32),(0.86,0.86,0.62),BASEM,0.45)
        def leaf(pos, d, tilt, length, width):
            import bmesh
            if rlib.LOW:
                levels=[(0.0,0.6),(0.45,1.0)]; nring=4
            else:
                levels=[(0.0,0.55),(0.3,1.0),(0.7,0.65)]; nring=8
            me=bpy.data.meshes.new('leaf'); bm=bmesh.new(); rings=[]
            for t,wk in levels:
                r=width/2*wk; ring=[]
                for i in range(nring):
                    a=2*math.pi*i/nring
                    ring.append(bm.verts.new((math.cos(a)*r*0.32, math.sin(a)*r, t*length)))
                rings.append(ring)
            tip=bm.verts.new((0,0,length))
            for ra,rb in zip(rings,rings[1:]):
                for i in range(nring): bm.faces.new((ra[i],ra[(i+1)%nring],rb[(i+1)%nring],rb[i]))
            for i in range(nring): bm.faces.new((rings[-1][i],rings[-1][(i+1)%nring],tip))
            bm.to_mesh(me); bm.free()
            o=bpy.data.objects.new('leaf',me); bpy.context.scene.collection.objects.link(o)
            o.rotation_euler=(0, math.radians(tilt), math.atan2(d.y,d.x)); o.location=pos; o.data.materials.append(L)
            if not rlib.LOW: sm=o.modifiers.new('sub','SUBSURF'); sm.levels=sm.render_levels=1
            for p in o.data.polygons: p.use_smooth=True
            o.parent=P
        n=7
        for ix in range(n):
            for iy in range(n):
                x=(ix-(n-1)/2)/(n-1)*0.8+random.uniform(-0.04,0.04); y=(iy-(n-1)/2)/(n-1)*0.8+random.uniform(-0.04,0.04)
                r=max(abs(x),abs(y))/0.4; d=Vector((x,y,0)); d=d.normalized() if d.length>1e-3 else Vector((1,0,0))
                leaf(Vector((x,y,0.5+0.1*(1-r))),d,6+30*r+random.uniform(-6,6),(0.5+0.18*(1-r))*random.uniform(0.85,1.1),0.2*random.uniform(0.9,1.15))
        for z,tilt,Ln in ((0.06,55,0.5),(0.3,40,0.5)):
            m=28
            for i in range(m):
                a=2*math.pi*i/m+random.uniform(-0.1,0.1); d=Vector((math.cos(a),math.sin(a),0)); k=max(abs(d.x),abs(d.y))
                leaf(Vector((d.x/k*0.4,d.y/k*0.4,z)),d,tilt+random.uniform(-8,8),Ln*random.uniform(0.85,1.1),0.22)
    elif name=='ENV_Lamp':
        box(P,(0,0,0.06),(0.4,0.4,0.12),POLE,0.25); cyl(P,(0,0,1.2),0.07,2.2,POLE,verts=16)
        box(P,(0.12,0,2.35),(0.36,0.3,0.2),POLE,0.25); box(P,(0.21,0,2.25),(0.22,0.24,0.03),LAMP,0.3,subd=0); box(P,(0.12,0,2.48),(0.3,0.2,0.05),ORANGE,0.3)
    elif name=='ENV_SpawnPad':
        cyl(P,(0,0,0.03),0.48,0.06,PAD,round_=0.4,verts=48); cyl(P,(0,0,0.065),0.43,0.012,RING,round_=0,verts=48)
        cyl(P,(0,0,0.072),0.38,0.012,PAD,round_=0,verts=48); cyl(P,(0,0,0.08),0.1,0.02,STEEL,round_=0.4,verts=32)
    elif name.startswith('ENV_Puddle_'):
        seed={'1':1,'2':4}[name[-1]]
        for sc_,z,mname,hexc in ((1.0,0.006,'puddle','#2B8FD6'),(0.72,0.012,'puddle_light','#7FD4F0')):
            nv=24 if rlib.LOW else 40
            bpy.ops.mesh.primitive_circle_add(vertices=nv, radius=0.4*sc_, fill_type='NGON'); o=bpy.context.object
            for v in o.data.vertices:
                a=math.atan2(v.co.y,v.co.x); k=1+0.13*math.sin(3*a+seed)+0.08*math.sin(5*a+seed*2); v.co.x*=k*1.1; v.co.y*=k*0.9
            o.location=(0.04*(sc_<1),-0.03*(sc_<1),z); o.data.materials.append(mat(mname,hexc,.08,edge=0)); o.parent=P
            sol=o.modifiers.new('thick','SOLIDIFY'); sol.thickness=0.01
PIECES=['ENV_Wall_1','ENV_Wall_2','ENV_Wall_3','ENV_EdgeWall_1','ENV_EdgeWall_2','ENV_Crate_1','ENV_Crate_2','ENV_Crate_3',
        'ENV_Bush_1','ENV_Bush_2','ENV_Bush_3','ENV_Lamp','ENV_SpawnPad','ENV_Puddle_1','ENV_Puddle_2']
BUDGET={'ENV_Bush':1500,'ENV_Lamp':800,'ENV_SpawnPad':600,'ENV_Puddle':300}
def budget(name):
    for k,v in BUDGET.items():
        if name.startswith(k): return v
    return 600
