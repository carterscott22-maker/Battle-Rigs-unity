# Rigfall gadget props, game units (Jax 1.35 tall). Forward = -Y (exports to Unity +Z). Pivot at the origin of P:
# thrown items at their centre, placed items (beacon, mine) at bottom centre, launcher at the grip.
import bpy, math, random
from mathutils import Vector
import rlib
from rlib import mat, box, cyl, ball, cone, lin
def mats():
    g=globals()
    g.update(GUN=mat('gunmetal','#2A2D33',.6), STEEL=mat('steel_w','#7A7E87',.5), ORANGE=mat('orange_w','#E8862A'), CYAN=mat('cyan_w','#4FF4FF',.3,1.6),
      OLIVEG=mat('frag_olive','#6E7A3E'), REDL=mat('red_light','#FF4A3A',.3,1.6), VIOLET=mat('violet','#C46BFF',.3,1.6),
      CREAM=mat('moss_cream','#D6CFB8'), MOSSG=mat('moss_green','#2F6B4F'), MINT=mat('mint','#7DFFB0',.3,1.6),
      PURP=mat('tess_purple','#6B3D78'), LILAC=mat('tess_lilac','#C9C3D6'), PINK=mat('tess_pink','#FF5AD0',.3,1.6),
      WHITE=mat('missile_white','#E9ECEF'), RED=mat('missile_red','#C8352E'), GRIP=mat('grip_dark','#1E2025',.8))
PROPS=['WP_Frag','WP_ArcKnife','WP_Hook','WP_Beacon','WP_Mine','WP_Rocket']
BUDGET={'WP_Hammerhead':1200}
def budget(n): return BUDGET.get(n,800)
def slab(P, pts, th, m, round_=0.3):
    # flat plate in the Y-Z plane from (y,z) outline points, th thick along X
    me=bpy.data.meshes.new('slab'); n=len(pts)
    vs=[(-th/2,y,z) for y,z in pts]+[(th/2,y,z) for y,z in pts]
    fs=[list(range(n))[::-1], list(range(n,2*n))]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]
    me.from_pydata(vs,[],fs); me.update(); o=bpy.data.objects.new('slab',me); bpy.context.scene.collection.objects.link(o)
    o2=rlib._fin(o,m,P,0,0)
    if round_: b=o.modifiers.new('bev','BEVEL'); b.width=th*round_; b.segments=1 if rlib.LOW else 2
    return o2
def build(name, P):
    mats()
    if name=='WP_Frag':   # ~0.17 round frag, segmented shell, orange pin ring, blinking light
        ball(P,(0,0,0),(0.15,0.15,0.16),OLIVEG)
        for z in (-0.035,0.0,0.035): cyl(P,(0,0,z),0.0765,0.008,GRIP,round_=0.3,verts=24)
        cyl(P,(0,0,0.085),0.035,0.03,STEEL,round_=0.3); cyl(P,(0,0,0.105),0.018,0.014,REDL,round_=0.4)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.03, minor_radius=0.007); t=bpy.context.object
        t.location=(0.04,0,0.095); t.rotation_euler=(math.radians(90),0,0); t.data.materials.append(ORANGE); t.parent=P
        box(P,(0.025,0,0.09),(0.04,0.012,0.012),STEEL,0.3)
    elif name=='WP_ArcKnife':   # ~0.34 throwing knife: thick dark handle, wide blade with glowing cyan edge
        box(P,(0,0.09,0),(0.032,0.12,0.045),GRIP,0.4)
        box(P,(0,0.03,0),(0.04,0.025,0.085),STEEL,0.35)
        for y in (0.07,0.11,0.15): box(P,(0,y,0),(0.034,0.012,0.05),ORANGE,0.4,subd=0)
        cyl(P,(0,0.17,0),0.016,0.02,STEEL,axis='X',round_=0.3)
        slab(P,[(0.015,-0.03),(0.015,0.03),(-0.06,0.032),(-0.2,0.0),(-0.13,-0.03)],0.014,STEEL)
        slab(P,[(-0.06,0.032),(-0.2,0.0),(-0.19,0.012),(-0.07,0.042)],0.016,CYAN,0)
    elif name=='WP_Hook':   # three-pronged grapple head with a glowing violet core, ~0.22 long
        cyl(P,(0,0.06,0),0.034,0.14,STEEL,axis='X',round_=0.2)
        cyl(P,(0,0.14,0),0.026,0.03,GUN,axis='X',round_=0.3)
        ball(P,(0,-0.02,0),(0.09,0.09,0.09),GUN); ball(P,(0,-0.05,0),(0.05,0.05,0.05),VIOLET)
        for k in range(3):
            a=math.radians(90+120*k)
            for seg,(ln,ang,off) in enumerate(((0.08,55,0.0),(0.06,-20,0.0))):
                pass
            d=Vector((math.cos(a),0,math.sin(a)))
            p1=Vector((0,-0.02,0))+d*0.03; p2=p1+d*0.09+Vector((0,-0.05,0)); p3=p2+Vector((0,-0.06,0))-d*0.02
            for pa,pb,r in ((p1,p2,0.02),(p2,p3,0.017)):
                mid=(pa+pb)/2; v=pb-pa
                bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=r, depth=v.length); c=bpy.context.object
                c.location=mid; c.rotation_euler=v.to_track_quat('Z','Y').to_euler(); bpy.context.view_layer.update(); rlib._fin(c,STEEL,P,0.2,1)
            bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.024, radius2=0, depth=0.045); t=bpy.context.object
            t.location=p3+Vector((0,-0.012,0))+d*0.004; t.rotation_euler=(Vector((0,-1,0))+d*0.6).to_track_quat('Z','Y').to_euler(); bpy.context.view_layer.update(); rlib._fin(t,ORANGE,P,0.1,1)
    elif name=='WP_Beacon':   # placed field beacon ~0.5 tall: tripod feet, cream body, mint glowing top
        for k in range(3):
            a=math.radians(30+120*k); d=Vector((math.cos(a),math.sin(a),0))
            box(P,(d.x*0.11,d.y*0.11,0.03),(0.06,0.14,0.04),MOSSG,0.4,rot=(0,0,math.degrees(a)+90))
        cyl(P,(0,0,0.06),0.09,0.06,MOSSG,round_=0.3)
        cyl(P,(0,0,0.2),0.065,0.22,CREAM,round_=0.25)
        for z in (0.14,0.26): cyl(P,(0,0,z),0.07,0.02,MOSSG,round_=0.3)
        cyl(P,(0,0,0.33),0.05,0.04,MOSSG,round_=0.3)
        ball(P,(0,0,0.4),(0.1,0.1,0.12),MINT)
        cyl(P,(0,0,0.47),0.03,0.03,MOSSG,round_=0.3)
        box(P,(0.068,0,0.2),(0.012,0.05,0.08),MINT,0.3,subd=0)
    elif name=='WP_Mine':   # Tess's hidden mine: low disc ~0.26 wide, lilac rim, pink core light, three small legs
        cyl(P,(0,0,0.025),0.13,0.05,PURP,round_=0.4,verts=32)
        cyl(P,(0,0,0.052),0.105,0.012,LILAC,round_=0.4,verts=32)
        cyl(P,(0,0,0.065),0.045,0.025,GUN,round_=0.4)
        cyl(P,(0,0,0.08),0.028,0.012,PINK,round_=0.4)
        for k in range(6):
            a=math.radians(60*k); box(P,(math.cos(a)*0.085,math.sin(a)*0.085,0.06),(0.03,0.012,0.012),GUN,0.3,rot=(0,0,math.degrees(a)),subd=0)
    elif name=='WP_Hammerhead':   # shoulder-fired guided rocket launcher, ~0.9 long, grip at origin, muzzle toward -Y
        cyl(P,(0,-0.2,0.1),0.075,0.86,GUN,axis='X',round_=0.08)
        cyl(P,(0,-0.62,0.1),0.09,0.1,ORANGE,axis='X',round_=0.2)
        cyl(P,(0,-0.665,0.1),0.062,0.02,GRIP,axis='X',round_=0)
        cyl(P,(0,0.23,0.1),0.085,0.06,STEEL,axis='X',round_=0.2)
        box(P,(0,-0.15,0.1),(0.17,0.34,0.1),STEEL,0.25)
        box(P,(0,0,-0.03),(0.045,0.07,0.13),GRIP,0.35,rot=(-12,0,0))
        box(P,(0,-0.34,-0.02),(0.045,0.06,0.1),ORANGE,0.35)
        box(P,(-0.1,-0.22,0.17),(0.05,0.14,0.07),GUN,0.3)
        cyl(P,(-0.1,-0.3,0.17),0.03,0.02,CYAN,axis='X',round_=0.3)
        for y in (-0.05,-0.27): box(P,(0.085,y,0.1),(0.012,0.05,0.03),CYAN,0.3,subd=0)
    elif name=='WP_Rocket':   # shared rocket projectile for every launcher: short fat rocket ~0.3 long: white body, red nose, orange fins
        cyl(P,(0,0,0),0.045,0.18,WHITE,axis='X',round_=0.15)
        cone(P,(0,-0.13,0),0.045,0.0,0.08,RED); bpy.context.object.rotation_euler=(math.radians(90),0,0)
        cyl(P,(0,0.1,0),0.035,0.03,GUN,axis='X',round_=0.2)
        for k in range(4):
            a=45+90*k; box(P,(math.cos(math.radians(a))*0.055,0.07,math.sin(math.radians(a))*0.055),(0.008,0.07,0.05),ORANGE,0.3,rot=(0,-a,0),subd=0)
        cyl(P,(0,-0.05,0),0.047,0.02,ORANGE,axis='X',round_=0.3)
