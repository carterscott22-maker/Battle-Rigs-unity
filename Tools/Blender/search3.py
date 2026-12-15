import sys, math, json, bpy, random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
op, wfbx, pj = sys.argv[-3:]
P = json.load(open(pj))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=op)
arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.context.scene.objects if o.type == 'MESH']
before = set(bpy.context.scene.objects)
bpy.ops.import_scene.fbx(filepath=wfbx)
wobs = [o for o in bpy.context.scene.objects if o not in before and o.type == 'MESH']
wv = [o.matrix_world @ v.co for o in wobs for v in o.data.vertices]
random.seed(2); wv = random.sample(wv, 300)
AW = arm.matrix_world
pts = [o.matrix_world @ v.co for o in body for v in o.data.vertices]
k = max(p.z for p in pts) - min(p.z for p in pts)
ARMW = ('Shoulder', 'Arm', 'Hand', 'Thumb', 'Index', 'Middle', 'Ring', 'Pinky')
keep = {}
for o in body:
    names = {g.index: g.name for g in o.vertex_groups}
    kv = []
    for v in o.data.vertices:
        a = sum(g.weight for g in v.groups if any(w in names[g.group] for w in ARMW))
        t = sum(g.weight for g in v.groups) or 1
        kv.append(a / t < 0.5)
    keep[o.name] = kv
G = Vector(P['grip_native']); S = Vector(P['support_native']); B = Vector(P['butt_native'])
def setpose(Hh, T, L):
    for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'; pb.rotation_euler = (0, 0, 0)
    arm.pose.bones['Hips'].rotation_euler = (0, math.radians(Hh), 0)
    for n in ('Spine', 'Chest', 'UpperChest'):
        arm.pose.bones[n].rotation_euler = (0, math.radians(T / 3), -math.radians(L / 3))
    hc = max(-80, min(80, -(T + Hh))); arm.pose.bones['Neck'].rotation_euler = (0, math.radians(hc), 0)
    bpy.context.view_layer.update()
def bvh_torso():
    dg = bpy.context.evaluated_depsgraph_get(); vs = []; ps = []
    for o in body:
        e = o.evaluated_get(dg); me = e.to_mesh(); off = len(vs); kv = keep[o.name]
        vs += [o.matrix_world @ v.co for v in me.vertices]
        ps += [[off + i for i in p.vertices] for p in me.polygons if all(kv[i] for i in p.vertices)]
        e.to_mesh_clear()
    return BVHTree.FromPolygons(vs, ps)
DIRS = [Vector(d).normalized() for d in ((0, 0, 1), (0.3, 1, 0.2), (-1, -0.2, 0.3), (0.2, -1, -0.4), (1, 0.1, -0.2))]
def inside(bvh, p):
    c = 0
    for d in DIRS:
        n = 0; o = p.copy()
        for _ in range(30):
            h = bvh.ray_cast(o, d)
            if h[0] is None: break
            n += 1; o = h[0] + d * 1e-4
        c += n % 2
    return c >= 3
def frange(a, b, st):
    x = a; out = []
    while x <= b + 1e-9: out.append(round(x, 4)); x += st
    return out
res = []
for sc in P['scale']:
    s = sc / 1.35 * k / P['weapon_native_len']
    for Hh in P['Hh']:
      for T in P['T']:
        for L in P['L']:
            setpose(Hh, T, L); bvh = bvh_torso()
            rs = AW @ arm.pose.bones['Right_UpperArm'].head; ls = AW @ arm.pose.bones['Left_UpperArm'].head
            ra = (AW @ arm.pose.bones['Right_LowerArm'].tail - rs).length
            for yaw in P['yaw']:
              for pitch in P['pitch']:
                R = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'Y') @ Matrix.Rotation(math.radians(-90), 4, 'Z')
                R3 = R.to_3x3(); fwd = R3 @ Vector((0, 1, 0)); gr = R3 @ Vector((1, 0, 0)); gu = R3 @ Vector((0, 0, 1))
                for gx in frange(*P['gx']):
                  for gy in frange(*P['gy']):
                    for gz in frange(*P['gz']):
                        gw = Vector((gx, gy, gz)) * k
                        Wm = Matrix.Translation(gw) @ R @ Matrix.Scale(s, 4) @ Matrix.Translation(-G)
                        sw = Wm @ S
                        rwr = gw - fwd * 0.03 * k + gr * 0.03 * k
                        lwr = sw - gu * 0.05 * k
                        dr = (rwr - rs).length / k; dl = (lwr - ls).length / k
                        if dr > P['reach'] or dl > P['reach']: continue
                        # wrists themselves must be outside torso
                        if inside(bvh, rwr) or inside(bvh, lwr): continue
                        ins = 0; tuck = 0
                        for v in wv:
                            wp = Wm @ v
                            if P.get('tuck_y') is not None and v.y < P['tuck_y'] and (wp - rs).length < P['tuck_r'] * k:
                                if inside(bvh, wp): tuck += 1
                                continue
                            if inside(bvh, wp):
                                ins += 1
                                if ins > P['max_inside']: break
                        if ins > P['max_inside']: continue
                        bw = Wm @ B
                        butt_gap = (bw - rs).length / k   # stock butt near right shoulder pocket
                        score = ins * 3 + abs(yaw) * 0.5 + abs(T) * P.get('twist_cost', 0) + abs(pitch) * 0.5 + butt_gap * 60 - sc * 30 + abs(Hh + T) * 0.05
                        res.append((round(score, 2), sc, Hh, T, L, yaw, pitch, gx, gy, gz, ins, round(dr, 3), round(dl, 3), round(butt_gap, 3), tuck))
res.sort()
print('N', len(res))
for r in res[:20]: print('RES', r)
json.dump(res[:40], open(P['out'], 'w'))
