# usage: holdtest.py OP.fbx WEAPON.fbx params.json outprefix
import sys, math, json, bpy
from mathutils import Vector, Matrix, Quaternion
op, wfbx, pj, out = sys.argv[-4:]
P = json.load(open(pj))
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
def bhead(n): return AW @ arm.pose.bones[n].head
pts = [o.matrix_world @ v.co for o in opmesh for v in o.data.vertices]
H = max(p.z for p in pts) - min(p.z for p in pts)       # operator height in its own units
k = H / 1.0                                            # Jax = 1.0; scale offsets by height
for n, deg in P.get('twist', []):
    pb = arm.pose.bones[n]; pb.rotation_mode = 'XYZ'; e = list(pb.rotation_euler); e[1] += math.radians(deg); pb.rotation_euler = e
for n, ax, deg in P.get('rot', []):
    pb = arm.pose.bones[n]; pb.rotation_mode = 'XYZ'; e = list(pb.rotation_euler); e['XYZ'.index(ax)] += math.radians(deg); pb.rotation_euler = e
bpy.context.view_layer.update()
if P.get('head_yaw'):
    _pb = arm.pose.bones['Head']; _M = AW @ _pb.matrix
    _r = Matrix.Rotation(math.radians(P['head_yaw']), 3, 'Z') @ _M.to_3x3(); _M2 = _r.to_4x4(); _M2.translation = _M.translation
    _pb.matrix = AW.inverted() @ _M2; bpy.context.view_layer.update()
sh = bhead('Right_UpperArm')
print('SHOULDERS', [round(x,3) for x in sh], [round(x,3) for x in bhead('Left_UpperArm')])
# weapon native frame: +Y forward, +Z up. -> world: forward +X
s = P['weapon_len_game'] / 1.35 * k / P['weapon_native_len']
pitch = math.radians(P.get('pitch_deg', 0))
R = Matrix.Rotation(math.radians(P.get('yaw_deg', 0)), 4, 'Z') @ Matrix.Rotation(pitch, 4, 'Y') @ Matrix.Rotation(math.radians(-90), 4, 'Z')
G = Vector(P['grip_native']); S = Vector(P['support_native']); MZ = Vector(P['muzzle_native'])
gw = Vector(P['grip_world']) * k
Wm = Matrix.Translation(gw) @ R @ Matrix.Scale(s, 4) @ Matrix.Translation(-G)
for o in wobs: o.matrix_world = Wm @ o.matrix_world
supw = Wm @ S; muzw = Wm @ MZ
print('GRIP', gw[:], 'SUPPORT', supw[:], 'MUZZLE', muzw[:], 'k', k, 's', s)
R3 = R.to_3x3()
def upd(): bpy.context.view_layer.update()
def wmat(n):
    pb = arm.pose.bones[n]; return AW @ pb.matrix
def set_wmat(n, M):
    pb = arm.pose.bones[n]; pb.matrix = AW.inverted() @ M; upd()
def aim(n, d, twist_to=None, max_twist=180):
    """swing bone n so its Y points along d (minimal rotation), optional twist so Z aligns to twist_to"""
    M = wmat(n); rot = M.to_3x3(); y = rot.col[1].normalized()
    q = y.rotation_difference(d.normalized()); r2 = q.to_matrix() @ rot
    tw = 0.0
    if twist_to is not None:
        Y = r2.col[1].normalized(); z = r2.col[2]; t = twist_to - Y * twist_to.dot(Y)
        if t.length > 1e-6:
            t.normalize(); ang = z.angle(t); sgn = 1 if z.cross(t).dot(Y) > 0 else -1
            tw = max(-max_twist, min(max_twist, math.degrees(ang))) * sgn
            r2 = Matrix.Rotation(math.radians(tw), 3, Y) @ r2
    M2 = r2.to_4x4(); M2.translation = M.translation; set_wmat(n, M2); return tw
def solve_arm(side, wrist, pole):
    up, lo, cl = f'{side}_UpperArm', f'{side}_LowerArm', f'{side}_Shoulder'
    a = arm.pose.bones[up].bone.length * AW.to_scale()[0]; b = arm.pose.bones[lo].bone.length * AW.to_scale()[0]
    # clavicle helps when the wrist is out of reach
    base = wmat(cl).to_3x3().copy()
    for t in [i / 10 for i in range(11)]:
        M = wmat(cl); ch = M.translation
        d0 = (wrist - ch).normalized(); y = base.col[1].normalized()
        q = Quaternion().slerp(y.rotation_difference(d0), t * P.get('clav_max', 0.35))
        r2 = q.to_matrix() @ base; M2 = r2.to_4x4(); M2.translation = ch; set_wmat(cl, M2)
        if (wrist - wmat(up).translation).length < (a + b) * 0.985: break
    Sp = wmat(up).translation
    D = wrist - Sp; d = min(D.length, (a + b) * 0.995); ax = D.normalized()
    along = (a * a - b * b + d * d) / (2 * d); hgt = math.sqrt(max(a * a - along * along, 0))
    pp = pole - ax * pole.dot(ax); pp.normalize(); E = Sp + ax * along + pp * hgt
    aim(up, E - Sp); aim(lo, (Sp + ax * d) - (AW @ arm.pose.bones[lo].head))
    return (AW @ arm.pose.bones[lo].tail - wrist).length
def palm_centre(side):
    return sum((AW @ arm.pose.bones[f'{side}_{f}Proximal'].head for f in ('Index', 'Middle', 'Ring', 'Pinky')), Vector()) / 4
fwd = R3 @ Vector((0, 1, 0)); gup = R3 @ Vector((0, 0, 1)); gright = R3 @ Vector((1, 0, 0))
rest = {n: arm.pose.bones[n].matrix_basis.copy() for n in ('Right_Shoulder','Right_UpperArm','Right_LowerArm','Right_Hand','Left_Shoulder','Left_UpperArm','Left_LowerArm','Left_Hand')}
def reset(side):
    for n in rest:
        if n.startswith(side): arm.pose.bones[n].matrix_basis = rest[n].copy()
    upd()
def place_hand(side, contact, palm_in, fingers, pole):
    """contact: point on gun surface; palm_in: unit vector from palm into the gun"""
    palm_sign = 1 if side == 'Right' else -1
    Y = (fingers - palm_in * fingers.dot(palm_in)).normalized()
    goal = contact - palm_in * P['palm_off'] * k
    wrist = goal - Y * P['palm_back'] * k
    for it in range(P.get('fit_iters', 5)):
        reset(side); err = solve_arm(side, wrist, pole)
        hn = f'{side}_Hand'; ln = f'{side}_LowerArm'; save = arm.pose.bones[hn].matrix_basis.copy()
        twf = aim(hn, Y, palm_in * palm_sign, 180); arm.pose.bones[hn].matrix_basis = save; upd()
        fa = P.get('forearm_share', 0.0) * twf
        if abs(fa) > 0.01:
            M = wmat(ln); ay = M.to_3x3().col[1].normalized(); r2 = Matrix.Rotation(math.radians(fa), 3, ay) @ M.to_3x3()
            M2 = r2.to_4x4(); M2.translation = M.translation; set_wmat(ln, M2)
        tw = aim(hn, Y, palm_in * palm_sign, P.get('max_twist', 90))
        miss = goal - palm_centre(side)
        if miss.length < 0.002 * k: break
        wrist = wrist + miss
    err = (goal - palm_centre(side)).length / k
    return err, tw
def try_left(theta):
    th = math.radians(theta)
    if P.get('support_vertical'):
        n_out = gright * math.sin(th) - fwd * math.cos(th)
        c = Wm @ Vector(P['support_native']) + n_out * P['support_radius'] * s
        fingers = ((gright * math.cos(th) + fwd * math.sin(th)) * P.get('l_wrap_sign', 1) - gup * 0.3).normalized()
    else:
        n_out = gright * math.sin(th) - gup * math.cos(th)      # outward normal at contact
        c = Wm @ Vector(P['support_native']) + n_out * P['support_radius'] * s * 1.0
        fingers = (gright * math.cos(th) + gup * math.sin(th)) * P.get('l_wrap_sign', 1)   # tangent around the barrel
        fingers = (fingers + fwd * P.get('l_fwd', 0.4)).normalized()
    err, tw = place_hand('Left', c, -n_out, fingers, Vector(P['l_pole']) * k)
    return err, tw, c
if not P.get('one_hand'):
    res = []
    for theta in range(P.get('l_theta', [-75, 45])[0], P.get('l_theta', [-75, 45])[1] + 1, 15 if not P.get('support_vertical') else 20):
        for wrap in (1, -1):
            P['l_wrap_sign'] = wrap; err, tw, c = try_left(theta); res.append((abs(tw) + err * 2000, theta, wrap, round(err, 4), round(tw, 1)))
    res.sort(); print('LEFT best', res[:3])
    P['l_wrap_sign'] = res[0][2]; err, tw, supc = try_left(res[0][1])
    print('LEFT err', round(err, 4), 'twist', tw)
else:
    # one-handed weapon: left arm stays relaxed, optional extra rotations from params
    for n, ax_, deg in P.get('l_rest', []):
        pb = arm.pose.bones[n]; pb.rotation_mode = 'XYZ'; e = list(pb.rotation_euler); e['XYZ'.index(ax_)] += math.radians(deg); pb.rotation_euler = e
    upd(); supc = Wm @ G; print('LEFT one_hand: relaxed')
gc = Wm @ G
rfing = (R3 @ Vector(P['r_fingers_native'])).normalized()
err, tw = place_hand('Right', gc + gright * P['grip_halfwidth'] * s, -gright, rfing, Vector(P['r_pole']) * k)
print('RIGHT err', round(err, 4), 'twist', tw)
rh = wmat('Right_Hand').to_3x3(); lh = wmat('Left_Hand').to_3x3()
def curl(side, palm_world, ang):
    hm = wmat(f'{side}_Hand').to_3x3(); hy = hm.col[1].normalized()
    ax = hy.cross(palm_world).normalized()          # knuckle line; positive rotation swings fingers toward palm
    for f in ('Index', 'Middle', 'Ring', 'Pinky'):
        for seg, a_ in (('Proximal', ang[0]), ('Intermediate', ang[1]), ('Distal', ang[2])):
            n = f'{side}_{f}{seg}'; M = wmat(n)
            cum = {'Proximal': 0, 'Intermediate': ang[0], 'Distal': ang[0] + ang[1]}[seg]
            axis = Matrix.Rotation(math.radians(cum), 3, ax) @ ax
            r2 = Matrix.Rotation(math.radians(a_), 3, axis) @ M.to_3x3()
            M2 = r2.to_4x4(); M2.translation = M.translation; set_wmat(n, M2)
curl('Right', rh.col[2], P['r_curl']); curl('Left', -lh.col[2], P['l_curl'])
for side, palm in (('Right', rh.col[2]), ('Left', -lh.col[2])):
    n = f'{side}_ThumbProximal'; M = wmat(n); ty = M.to_3x3().col[1].normalized()
    ax = ty.cross(palm).normalized()
    r2 = Matrix.Rotation(math.radians(P['thumb']), 3, ax) @ M.to_3x3(); M2 = r2.to_4x4(); M2.translation = M.translation; set_wmat(n, M2)
bpy.context.view_layer.update()
def hand_basis(side):
    pb = lambda n: AW @ arm.pose.bones[n].head
    H_ = pb(f'{side}_Hand'); a_ = pb(f'{side}_MiddleProximal') - H_; b_ = pb(f'{side}_IndexProximal') - pb(f'{side}_PinkyProximal'); c_ = pb(f'{side}_ThumbProximal') - H_
    e1 = a_.normalized(); e2 = (b_ - e1 * b_.dot(e1)).normalized(); e3 = (c_ - e1 * c_.dot(e1) - e2 * c_.dot(e2)).normalized()
    return H_, a_.length, (e1, e2, e3)
H_, Lr, E = hand_basis('Right')
gfwd = R3 @ Vector((0, 1, 0)); gupv = R3 @ Vector((0, 0, 1))
PC = palm_centre('Right')
sys.path.insert(0, '/tmp/claude-0/s/988130346727/scratchpad'); import glove
_gs = glove.glove_verts(opmesh, 'Right', k); _gc = glove.glove_centre(_gs, bpy.context.evaluated_depsgraph_get())
print('LEFT_WRIST_NATIVE', [round(x, 4) for x in (Wm.inverted() @ (AW @ arm.pose.bones['Left_Hand'].head))])
print('HAND_TO_GRIP_ROOT', [round(x / k, 4) for x in (gc - (AW @ arm.pose.bones['Right_Hand'].head))]); print('GLOVE', [round(x, 3) for x in _gc], 'grip', [round(x, 3) for x in gc])
hold = {'glove_to_grip_world': list((gc - _gc) / k), 'palm_to_grip_world': list((gc - PC) / k), 'origin_palm': [(gc - PC).dot(e) / Lr for e in E], 'origin': [(gc - H_).dot(e) / Lr for e in E], 'fwd': [gfwd.dot(e) for e in E], 'up': [gupv.dot(e) for e in E],
        'pose': {pb.name: [list(r) for r in pb.matrix_basis] for pb in arm.pose.bones},
        'weapon_len_game': P['weapon_len_game']}
json.dump(hold, open(out + '_hold.json', 'w'))
# report fit: distance from palm centre (middle proximal head) to target point
for side, tgt in (('Right', gw), ('Left', supc)):
    mp = AW @ arm.pose.bones[f'{side}_MiddleProximal'].head
    print('FIT', side, 'knuckle-to-target', round((mp - tgt).length / k, 4))
dg = bpy.context.evaluated_depsgraph_get()
from mathutils.bvhtree import BVHTree
HANDW = ('Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
vs = []; ps = []
for o in opmesh:
    names = {g.index: g.name for g in o.vertex_groups}
    ARMW2 = ('Shoulder', 'Arm') if P.get('clip_mode') == 'torso' else ()
    kv = [sum(g.weight for g in v.groups if any(w in names[g.group] for w in HANDW + ARMW2)) < 0.5 for v in o.data.vertices]
    e = o.evaluated_get(dg); me = e.to_mesh(); off = len(vs)
    vs += [o.matrix_world @ v.co for v in me.vertices]; ps += [[off + i for i in q.vertices] for q in me.polygons if all(kv[i] for i in q.vertices)]
    e.to_mesh_clear()
bvh = BVHTree.FromPolygons(vs, ps)
DIRS = [Vector(d).normalized() for d in ((0, 0, 1), (0.3, 1, 0.2), (-1, -0.2, 0.3), (0.2, -1, -0.4), (1, 0.1, -0.2))]
def inside(p):
    c = 0
    for d in DIRS:
        n = 0; o = p.copy()
        for _ in range(30):
            h = bvh.ray_cast(o, d)
            if h[0] is None: break
            n += 1; o = h[0] + d * 1e-4
        c += n % 2
    return c >= 3
gvs = [o.matrix_world @ v.co for o in wobs for v in o.data.vertices]
print('CLIP gun verts inside body+arms (not hands):', sum(inside(v) for v in gvs), '/', len(gvs))
json.dump({'grip': list(gw), 'support': list(supw), 'muzzle': list(muzw), 'k': k}, open(out + '_pts.json', 'w'))
if P.get('save_blend'): bpy.ops.wm.save_as_mainfile(filepath=out + '.blend')
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 6
sc.render.resolution_x = sc.render.resolution_y = 560; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.6, 0.62, 0.66, 1)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'
ctr = Vector((0.05 * k, -0.05 * k, 0.5 * k))
for name, az, el, sc_, c in P['views']:
    cc = Vector(c) * k if c else ctr
    a, e = math.radians(az), math.radians(el)
    cam.location = cc + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * 4
    cam.rotation_euler = (cc - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = sc_ * k
    sc.render.filepath = f'{out}_{name}.png'; bpy.ops.render.render(write_still=True)
