import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rlib, gadgets
bpy.ops.wm.read_factory_settings(use_empty=True)
x=0.6; poses={'WP_Frag':(0,0,0.09),'WP_ArcKnife':(0,0,0.03),'WP_Hook':(0,0,0.11),'WP_Hammerhead':(0,0,0.12),'WP_HammerheadRocket':(0,0,0.05)}
for n in gadgets.PROPS:
    P=rlib.new_piece(n,(0,0,0)); gadgets.build(n,P)
    z=poses.get(n,(0,0,0))[2]; w=0.95 if n=='WP_Hammerhead' else 0.45
    P.location=(0,x+w/2,z)
    if n=='WP_ArcKnife': P.rotation_euler=(0,math.radians(90),math.radians(60))
    elif n!='WP_Hammerhead' and n not in ('WP_Beacon','WP_Mine'): P.rotation_euler=(0,0,math.radians(60))
    x+=w+0.15
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1]); print('W',x)
