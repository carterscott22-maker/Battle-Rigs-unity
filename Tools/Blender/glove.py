from mathutils import Vector
def glove_verts(objs, side, k):
    sel = []
    for o in objs:
        names = {g.index: g.name for g in o.vertex_groups}
        cand = []
        for v in o.data.vertices:
            w = sum(g.weight for g in v.groups if names[g.group].startswith(side) and any(x in names[g.group] for x in ('LowerArm', 'Hand', 'Index', 'Middle', 'Ring', 'Pinky', 'Thumb')))
            if w > 0.5: cand.append(v.index)
        sel.append((o, cand))
    zs = [(o.matrix_world @ o.data.vertices[i].co).z for o, c in sel for i in c]
    zmin = min(zs)
    return [(o, [i for i in c if (o.matrix_world @ o.data.vertices[i].co).z < zmin + 0.09 * k]) for o, c in sel]
def glove_centre(sel, dg):
    tot = Vector(); n = 0
    for o, idx in sel:
        e = o.evaluated_get(dg); me = e.to_mesh()
        for i in idx: tot += o.matrix_world @ me.vertices[i].co; n += 1
        e.to_mesh_clear()
    return tot / n
