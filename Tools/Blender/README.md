# Rigfall Blender tools (weapons)
Run with Blender's Python (bpy), e.g. `blender -b -P <script> -- <args>` or a bpy venv.
- `export_weapon.py SRC.fbx OUTDIR WP_Name LENGTH "[grip]" "[support]" "[muzzle]" TRIS` - Unity-ready weapon FBX + 512 PNG (points in Tripo's native frame: +Y barrel, +Z up).
- `holdtest.py OP.fbx WEAPON.fbx hold_rifle_params.json OUTPREFIX` - poses an Operator holding the weapon, renders checks, writes `<OUTPREFIX>_hold.json` (pose + offsets).
- `spot2.py OP.fbx WEAPON.fbx <hold.json> spot_check_params.json OUTPREFIX` - the Unity-style check for another Operator; prints HAND_TO_GRIP_ROOT (Blender: x forward, y left, z up; Unity = (-y, z, x)).
- `export_anim.py OP_Jax.fbx hold_rifle_pose.json ANIM_Hold_Rifle.fbx` - hold pose as an animation.
- `search3.py` - stance search (gun outside the torso, within arm reach). `glove.py` - glove-mesh anchor helper.
- `stretch_arms.py IN.fbx OUT.fbx 1.25 1.15` - +25% arms, +15% gloves (Operator formula step 6b).
- `mirror_arm.py IN.fbx OUT.fbx` - rebuild the Right_ arm bones and weights from the Left_ side (for a misrigged hand; model must be mirror-symmetric).
