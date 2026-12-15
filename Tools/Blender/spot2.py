# usage: spot2.py OP.fbx WEAPON.fbx hold.json params.json outprefix
import sys, math, json, bpy
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
op, wfbx, hj, pj, out = sys.argv[-5:]
Hd = json.load(open(hj)); P = json.load(open(pj))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=op)
arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
opmesh = [o for o in bpy.context.scene.objects if o.type == 'MESH']
before = set(bpy.context.scene.objects)
bpy.ops.import_scene.fbx(filepath=wfbx)
wobs = [o for o in bpy.context.scene.objects if o not in before and o.type == 'MESH']
for m in bpy.data.materials:
    nt = m.node_tree; tex = [n for n in nt.nodes if n.type == 'TEX_IMAGE']; o_n = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(tex[0].outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs[0], o_n.inputs['Surface'])
AW = arm.matrix_world
def upd(): bpy.context.view_layer.update()
pts = [o.matrix_world @ v.co for o in opmesh for v in o.data.vertices]
k = max(p.z for p in pts) - min(p.z for p in pts)
for n, M in Hd['pose'].items():
    if n in arm.pose.bones: arm.pose.bones[n].matrix_basis = Matrix(M)
upd()
def wmat(n): return AW @ arm.pose.bones[n].matrix
def set_wmat(n, M): arm.pose.bones[n].matrix = AW.inverted() @ M; upd()
def hb(n): return AW @ arm.pose.bones[n].head
def hand_basis(side):
    H_ = hb(f'{side}_Hand'); a_ = hb(f'{side}_MiddleProximal') - H_; b_ = hb(f'{side}_IndexProximal') - hb(f'{side}_PinkyProximal'); c_ = hb(f'{side}_ThumbProximal') - H_
    e1 = a_.normalized(); e2 = (b_ - e1 * b_.dot(e1)).normalized(); e3 = (c_ - e1 * c_.dot(e1) - e2 * c_.dot(e2)).normalized()
    return H_, a_.length, (e1, e2, e3)
# per-operator extra offset (in hand-ruler units) for tuning
H_, Lr, E = hand_basis('Right')
o = Vector(Hd['origin']) + Vector(P.get('extra', {}).get(sys.argv[-5].split('OP_')[-1].split('.')[0], [0, 0, 0]))
if P.get('palm_anchor'):
    PC = sum((hb(f'Right_{f}Proximal') for f in ('Index', 'Middle', 'Ring', 'Pinky')), Vector()) / 4
    o = Vector(Hd['origin_palm']) + Vector(P.get('extra', {}).get(sys.argv[-5].split('OP_')[-1].split('.')[0], [0, 0, 0]))
    gc = PC + sum((e * c for e, c in zip(E, o)), Vector()) * Lr
    if P.get('world_anchor'): gc = PC + Vector(Hd['palm_to_grip_world']) * k
    if P.get('glove_anchor'):
        sys.path.insert(0, '/tmp/claude-0/s/988130346727/scratchpad'); import glove
        _gs = glove.glove_verts(opmesh, 'Right', k); _g = glove.glove_centre(_gs, bpy.context.evaluated_depsgraph_get())
        gc = _g + Vector(Hd['glove_to_grip_world']) * k
        RH = hb('Right_Hand'); print('HAND_TO_GRIP_ROOT', [round(x / k, 4) for x in (gc - RH)])
else:
    gc = H_ + sum((e * c for e, c in zip(E, o)), Vector()) * Lr
fwd = sum((e * c for e, c in zip(E, Hd['fwd'])), Vector()).normalized()
up = sum((e * c for e, c in zip(E, Hd['up'])), Vector()); up = (up - fwd * up.dot(fwd)).normalized()
if P.get('aim_lock'):
    fwd = Vector(P['aim_fwd']).normalized(); up = Vector((0, 0, 1)); up = (up - fwd * up.dot(fwd)).normalized()
right = fwd.cross(up)   # native +X = Y x Z
R3 = Matrix((right, fwd, up)).transposed()
s = Hd['weapon_len_game'] / 1.35 * k / P['weapon_native_len']
G = Vector(P['grip_native'])
Wm = Matrix.Translation(gc) @ R3.to_4x4() @ Matrix.Scale(s, 4) @ Matrix.Translation(-G)
for ob in wobs: ob.matrix_world = Wm @ ob.matrix_world
gright, gup = right, up
print('DBG H', H_[:], 'gc', gc[:], 'fwd', fwd[:])
# left hand: same twist-limited solver as holdtest
def aim(n, d, twist_to=None, max_twist=180):
    M = wmat(n); rot = M.to_3x3(); y = rot.col[1].normalized()
    r2 = y.rotation_difference(d.normalized()).to_matrix() @ rot; tw = 0.0
    if twist_to is not None:
        Y = r2.col[1].normalized(); z = r2.col[2]; t = twist_to - Y * twist_to.dot(Y)
        if t.length > 1e-6:
            t.normalize(); ang = z.angle(t); sgn = 1 if z.cross(t).dot(Y) > 0 else -1
            tw = max(-max_twist, min(max_twist, math.degrees(ang))) * sgn
            r2 = Matrix.Rotation(math.radians(tw), 3, Y) @ r2
    M2 = r2.to_4x4(); M2.translation = M.translation; set_wmat(n, M2); return tw
rest = {n: arm.pose.bones[n].matrix_basis.copy() for n in ('Left_Shoulder', 'Left_UpperArm', 'Left_LowerArm', 'Left_Hand')}
def reset():
    for n in rest: arm.pose.bones[n].matrix_basis = rest[n].copy()
    upd()
def solve_arm(side, wrist, pole):
    up_, lo, cl = f'{side}_UpperArm', f'{side}_LowerArm', f'{side}_Shoulder'
    a = arm.pose.bones[up_].bone.length; b = arm.pose.bones[lo].bone.length
    base = wmat(cl).to_3x3().copy()
    for t in [i / 10 for i in range(11)]:
        M = wmat(cl); ch = M.translation; d0 = (wrist - ch).normalized(); y = base.col[1].normalized()
        q = Quaternion().slerp(y.rotation_difference(d0), t * P.get('clav_max', 0.35))
        r2 = q.to_matrix() @ base; M2 = r2.to_4x4(); M2.translation = ch; set_wmat(cl, M2)
        if (wrist - wmat(up_).translation).length < (a + b) * 0.985: break
    Sp = wmat(up_).translation; D = wrist - Sp; d = min(D.length, (a + b) * 0.995); ax = D.normalized()
    along = (a * a - b * b + d * d) / (2 * d); hgt = math.sqrt(max(a * a - along * along, 0))
    pp = pole - ax * pole.dot(ax); pp.normalize(); Ep = Sp + ax * along + pp * hgt
    aim(up_, Ep - Sp); aim(lo, (Sp + ax * d) - hb(lo))
def palm_centre(side): return sum((hb(f'{side}_{f}Proximal') for f in ('Index', 'Middle', 'Ring', 'Pinky')), Vector()) / 4
best = None
for theta in (range(-180, 180, 20) if P.get('support_vertical') else range(-75, 46, 15)):
    for wrap in (1, -1):
        th = math.radians(theta)
        if P.get('support_vertical'):
            n_out = gright * math.sin(th) - fwd * math.cos(th); fing = ((gright * math.cos(th) + fwd * math.sin(th)) * wrap - up * 0.3).normalized()
        else:
            n_out = gright * math.sin(th) - gup * math.cos(th); fing = ((gright * math.cos(th) + gup * math.sin(th)) * wrap + fwd * 0.4).normalized()
        c = Wm @ Vector(P['support_native']) + n_out * P['support_radius'] * s
        palm_in = -n_out; Y = (fing - palm_in * fing.dot(palm_in)).normalized()
        goal = c - palm_in * P['palm_off'] * k; wrist = goal - Y * P['palm_back'] * k
        for it in range(5):
            reset(); solve_arm('Left', wrist, Vector(P['l_pole']))
            tw = aim('Left_Hand', Y, -palm_in, 20); miss = goal - palm_centre('Left')
            if miss.length < 0.002 * k: break
            wrist = wrist + miss
        err = (goal - palm_centre('Left')).length / k
        sc = err * 2000 + abs(tw)
        if best is None or sc < best[0]: best = (sc, theta, wrap, err)
th = math.radians(best[1]); wrap = best[2]
if P.get('support_vertical'):
    n_out = gright * math.sin(th) - fwd * math.cos(th); fing = ((gright * math.cos(th) + fwd * math.sin(th)) * wrap - up * 0.3).normalized()
else:
    n_out = gright * math.sin(th) - gup * math.cos(th); fing = ((gright * math.cos(th) + gup * math.sin(th)) * wrap + fwd * 0.4).normalized()
c = Wm @ Vector(P['support_native']) + n_out * P['support_radius'] * s; palm_in = -n_out
Y = (fing - palm_in * fing.dot(palm_in)).normalized(); goal = c - palm_in * P['palm_off'] * k; wrist = goal - Y * P['palm_back'] * k
for it in range(5):
    reset(); solve_arm('Left', wrist, Vector(P['l_pole'])); aim('Left_Hand', Y, -palm_in, 20)
    miss = goal - palm_centre('Left')
    if miss.length < 0.002 * k: break
    wrist = wrist + miss
print('LEFT', best[1], 'reach miss', round((goal - palm_centre('Left')).length / k, 4))
# left finger curl (mitten)
lh = wmat('Left_Hand').to_3x3(); palm = -lh.col[2]; ax = lh.col[1].normalized().cross(palm).normalized()
for f in ('Index', 'Middle', 'Ring', 'Pinky'):
    cum = 0
    for seg, a_ in zip(('Proximal', 'Intermediate', 'Distal'), P['l_curl']):
        n = f'Left_{f}{seg}'; M = wmat(n); axis = Matrix.Rotation(math.radians(cum), 3, ax) @ ax
        r2 = Matrix.Rotation(math.radians(a_), 3, axis) @ M.to_3x3(); M2 = r2.to_4x4(); M2.translation = M.translation; set_wmat(n, M2); cum += a_
# clipping vs torso (no arms/hands)
dg = bpy.context.evaluated_depsgraph_get(); vs = []; ps = []
EX = ('Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky', 'Shoulder', 'Arm')
for ob in opmesh:
    names = {g.index: g.name for g in ob.vertex_groups}
    kv = [sum(g.weight for g in v.groups if any(w in names[g.group] for w in EX)) < 0.5 for v in ob.data.vertices]
    e = ob.evaluated_get(dg); me = e.to_mesh(); off = len(vs)
    vs += [ob.matrix_world @ v.co for v in me.vertices]; ps += [[off + i for i in q.vertices] for q in me.polygons if all(kv[i] for i in q.vertices)]; e.to_mesh_clear()
bvh = BVHTree.FromPolygons(vs, ps)
DIRS = [Vector(d).normalized() for d in ((0, 0, 1), (0.3, 1, 0.2), (-1, -0.2, 0.3), (0.2, -1, -0.4), (1, 0.1, -0.2))]
def inside(p):
    c = 0
    for d in DIRS:
        n = 0; o_ = p.copy()
        for _ in range(30):
            h = bvh.ray_cast(o_, d)
            if h[0] is None: break
            n += 1; o_ = h[0] + d * 1e-4
        c += n % 2
    return c >= 3
gvs = [ob.matrix_world @ v.co for ob in wobs for v in ob.data.vertices]
print('CLIP torso', sum(inside(v) for v in gvs), '/', len(gvs))
json.dump({'grip': list(gc), 'k': k}, open(out + '_pts.json', 'w'))
sc_ = bpy.context.scene; sc_.render.engine = 'CYCLES'; sc_.cycles.device = 'CPU'; sc_.cycles.samples = 6
sc_.render.resolution_x = sc_.render.resolution_y = 560; sc_.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc_.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.6, 0.62, 0.66, 1)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc_.collection.objects.link(cam); sc_.camera = cam; cam.data.type = 'ORTHO'
gcn = gc / k
for name, az, el, scl, cc in P['views']:
    cc = (Vector(cc) * k) if cc else (gc if name.startswith('close') else Vector((0.05, -0.05, 0.5)) * k)
    a, e = math.radians(az), math.radians(el)
    cam.location = cc + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * 4
    cam.rotation_euler = (cc - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = scl * k
    sc_.render.filepath = f'{out}_{name}.png'; bpy.ops.render.render(write_still=True)
