# Build each map piece in low-poly mode, bake its colours (no lighting) into a 512 texture, export FBX + PNG.
import bpy, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rlib, mappieces
outdir = sys.argv[-1]; os.makedirs(outdir, exist_ok=True)
report=[]
for name in [n for n in mappieces.PIECES if (len(sys.argv)<3 or sys.argv[-2]=='all' or n.startswith(sys.argv[-2]))]:
    bpy.ops.wm.read_factory_settings(use_empty=True); rlib.M.clear(); rlib.LOW=True
    sc=bpy.context.scene
    P=rlib.new_piece(name,(0,0,0)); mappieces.build(name,P)
    obs=[o for o in sc.objects if o.type=='MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
    bpy.ops.object.join(); o=bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.data.objects.remove(P)
    if name.startswith('ENV_Bush'):
        o.scale=(0.78,0.78,0.875); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    tris=lambda: sum(len(p.vertices)-2 for p in o.data.polygons)
    t0=tris(); tgt=mappieces.budget(name)
    if t0>tgt:
        m=o.modifiers.new('dec','DECIMATE'); m.ratio=tgt/t0*0.97; m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='dec')
    if name.startswith('ENV_Bush'): bpy.ops.object.shade_smooth()
    else:
      try: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
      except Exception as e: bpy.ops.object.shade_flat()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02); bpy.ops.object.mode_set(mode='OBJECT')
    img=bpy.data.images.new(f'{name}_BaseColor',512,512)
    for slot in o.material_slots:
        nt=slot.material.node_tree; b=nt.nodes['Principled BSDF']; outn=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]
        for l in list(nt.links):   # drop the crevice darkening: the game's shader does the lighting
            if l.from_node.type=='MATH' and l.to_node.type=='MIX': tn_=l.to_node; nt.links.remove(l); tn_.inputs['Factor'].default_value=1.0
        em=nt.nodes.new('ShaderNodeEmission')
        src=[l for l in nt.links if l.to_node==b and l.to_socket.name=='Base Color']
        if src: nt.links.new(src[0].from_socket, em.inputs['Color'])
        else: em.inputs['Color'].default_value=b.inputs['Base Color'].default_value
        nt.links.new(em.outputs[0], outn.inputs['Surface'])
        tn=nt.nodes.new('ShaderNodeTexImage'); tn.image=img; nt.nodes.active=tn
    sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=8
    bpy.ops.object.bake(type='EMIT', margin=4)
    png=os.path.join(outdir,f'{name}_BaseColor.png'); img.filepath_raw=png; img.file_format='PNG'; img.save()
    fm=bpy.data.materials.new(f'M_{name}'); fm.use_nodes=True; tn=fm.node_tree.nodes.new('ShaderNodeTexImage'); tn.image=img
    fb=fm.node_tree.nodes['Principled BSDF']; fm.node_tree.links.new(tn.outputs[0], fb.inputs['Base Color']); fb.inputs['Roughness'].default_value=0.85
    o.data.materials.clear(); o.data.materials.append(fm)
    o.name=name; o.data.name=name
    vs=[v.co for v in o.data.vertices]; size=[round(max(v[i] for v in vs)-min(v[i] for v in vs),3) for i in range(3)]
    bpy.ops.export_scene.fbx(filepath=os.path.join(outdir,f'{name}.fbx'), use_selection=True, object_types={'MESH'},
        apply_unit_scale=True, apply_scale_options='FBX_SCALE_UNITS', bake_space_transform=True,
        axis_forward='-Z', axis_up='Y', path_mode='STRIP', embed_textures=False, mesh_smooth_type='OFF', add_leaf_bones=False)
    report.append((name,t0,tris(),size)); print('DONE',name,t0,'->',tris(),size, flush=True)
print('REPORT'); [print(r) for r in report]
