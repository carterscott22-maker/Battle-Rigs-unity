# Rigfall Art Bible (for Tripo + Unity)

Source of truth for every 3D asset. Claude Code: read this before making or importing any asset.
Do not change the style blocks, palette, budgets or names without the user's approval.

## Golden reference
- Master style reference: `Art/Reference/Jax_ReferenceSheet.png` (the Jax operator sheet). Use it for STYLE ONLY: its visor (two angled slits) is retired because it was too close to a Titanfall character. Jax now has a full wraparound cyan visor.
- Once `OP_Jax` is approved in Unity, it becomes the golden model: every new asset is compared side by side with it.
- Pinned Tripo model version for the whole project: **Tripo H3.1 (`v3.1-20260211`)** for 3D generation (P2, the CLI default, can't do Smart Low Poly). Re-texture: `v3.5-20260815` with `delight=true`, detailed quality. Rig: `rig-v3.0` (`v3.0-20260909`), biped, Unity skeleton spec. (Pinned 2026-12-09 with OP_Jax; never switch mid-project without approval.)
- Operator recipe that worked for Jax: 4 views (front, left, back, plus the left view mirrored as right), Smart Low Poly, Quad, face_limit 3500 quads (~7,000 triangles), texture_quality detailed. Then re-texture with delight=true and the same 4 views as guidance, to strip painted-in lighting.

## Pipeline (always in this order)
1. Turnaround image(s) first (front, side, back on plain grey). Tripo builds from pictures far more consistently than from text.
   Turnarounds live in `Art/Reference/<AssetName>/front.png`, `side.png`, `back.png`.
2. Tripo multiview (or single three-quarter image for props) with the settings below.
3. Game-ready pass: Smart Low Poly at the target, Quad topology for anything that bends, Generate Parts for Rigs.
4. Operators only: auto-rig as humanoid.
5. Export FBX with PNG textures into the right `Assets/Rigfall/Art/` folder, named exactly as below.
6. Import into Unity, check against the checklist, log it in `Docs/ASSET_LOG.md`.

## Operator formula (every Operator, approved by the user 2026-12-09)
Every Operator goes through exactly these steps, with Jax as the template, so they all look like the same game.
1. **Turnaround picture.** Tripo image-to-image (default image model) with `Art/Reference/Jax/Jax_turnaround_strip.png` as the reference. Prompt = "Match image[1] (Jax) exactly in art style, proportions, scale, A-pose and camera angles. Make a NEW character as a front/left/back turnaround in the same layout." + character style block + turnaround line + the Operator's line + "Avoid: " + negative prompt, all verbatim (Tripo caps prompts at 1,800 characters). Make 2 options; the user picks.
2. **Consistency edit.** image-to-image with the chosen option as image[1] and the Jax strip as image[2]: match Jax's proportions (helmet ~40% of height, ~2.4 heads), matte hand-painted finish with light edge wear, and add the shared details (Rigfall insignia on the backpack, small lights on the ear pods in the Operator's glow colour). Keep the Operator's identity unchanged.
3. **Views.** Crop front, left side and back at the same scale into `Art/Reference/<Name>/front.png`, `side.png`, `back.png`. Mirror `side.png` to make the right view; if the Operator has something on one side only (like Juno's thigh injector), fix the mirrored view with an image-to-image edit using the front view as reference. Save it as `right.png`. Never let Tripo guess a side: guessed sides came back with painted-in glare.
4. **3D model.** H3.1 multiview with all 4 views, Smart Low Poly, Quad, face_limit 3500 (~7,000 triangles), texture_quality detailed, PBR off.
5. **Repaint.** Texture v3.5, detailed, `delight=true`, with the same 4 views as texture guidance, to strip painted-in lighting. Then compare before and after with lighting off and keep whichever is cleaner: for Cable the repaint dimmed the glows and softened detail while the 4-view model already had no glare, so the pre-repaint version was used.
6. **Rig.** Riggability check (free), then rig-v3.0, biped, spec `unity`, FBX.
6a. **Hand check (Blender, free).** Both hands' bones must sit inside the gloves with ~150+ glove vertices following each hand; otherwise rebuild the bad arm from the good one with `Tools/Blender/mirror_arm.py` (done for Brask's right arm).
6b. **Arms (Blender, free; approved 2026-12-09).** Lengthen upper arms and forearms by 25% and scale the gloves by 15%, keeping skin weights, then re-export the FBX: `Tools/Blender/stretch_arms.py OP.fbx OUT.fbx 1.25 1.15`. Tripo's arms are too short to hold a rifle cleanly. The pre-stretch file is kept in `Art/Tripo/<Name>/OP_<Name>_original_short_arms.fbx`.
7. **Texture touch-ups (free).** Tripo often garbles the backpack insignia or drops small lights. Fix them by projecting a decal onto the texture from the side it is seen (used for Brask's and Cable's insignia and Cable's ear-pod lights). The fix lives in `<Name>_BaseColor.png`, not in the FBX's built-in texture, so Unity materials must use the PNG.
8. **Check.** Render front, both sides, back and the game camera with lighting off; render next to Jax at the same scale; count triangles; pose test. Show the user before approving.

## Style blocks (paste verbatim at the start of every prompt)

### Character style block
Stylized 3D game character in a Brawl Stars art style mixed with Titanfall 2 military sci-fi gear. Chunky toy-like proportions: oversized helmet head about 40% of total height, about 2.4 heads tall, short stubby arms and legs, big rounded gloves and boots. Soft matte stylized materials with gentle hand-painted shading, rounded bevelled edges, light edge wear on armour plates, no fine noise or tiny greebles. Thick readable silhouette that reads clearly from a top-down camera. Muted military colours with bright glowing accents. Clean studio lighting, plain neutral background, full body, A-pose, centred.

### Turnaround line (add after the character style block)
Character turnaround sheet: front view, left side view and back view of the same character, side by side, same scale, A-pose, no weapon, empty hands, plain light grey background.

### Weapon / prop style block
Stylized 3D game weapon prop in a Brawl Stars art style mixed with Titanfall 2 sci-fi military design. Chunky oversized toy proportions, thick rounded shapes, bevelled edges, few large parts instead of many small ones. Dark gunmetal #2A2D33 body, steel grey #7A7E87 parts, tactical orange #E8862A accent stripes and grip details, small glowing cyan #4FF4FF lights. Soft matte stylized materials, light edge wear. Three-quarter view from the side, whole weapon visible, no hands, plain light grey background.

### Rig (mech) style block
Stylized 3D mech in a Brawl Stars art style mixed with Titanfall 2 titan design. Chunky squat toy-like proportions: big boxy torso with a single round glowing sensor eye on the chest, short thick legs with big flat feet, heavy arms, about 2 times the height of a pilot. Few large armour plates with rounded bevels, light edge wear, tactical orange #E8862A hazard stripes. Soft matte stylized materials, no tiny greebles. Parts clearly separated: left leg, right leg, hips, torso, left arm, right arm, two shoulder pieces. Mech turnaround sheet: front view, left side view and back view side by side, same scale, standing straight, plain light grey background.

### Environment style block
Stylized 3D game environment prop in a Brawl Stars art style, set in a Titanfall 2 style military frontier outpost. Chunky toy-like shapes, rounded bevelled edges, soft matte stylized materials with gentle hand-painted shading and light edge wear, no tiny greebles. Designed to be seen from a high top-down camera: clear readable top surface. Three-quarter view from above, plain light grey background.

### Negative prompt (every asset)
realistic, photoreal, gritty, thin limbs, tall proportions, anime, tiny details, noisy textures, cables everywhere, text, logos with letters, cluttered background, cropped, multiple characters, holding weapon (characters only)

## Palette
| Role | Hex |
| --- | --- |
| Armour dark (charcoal) | #2B2D33 |
| Armour mid (gunmetal) | #4A4D55 |
| Armour light (steel grey) | #7A7E87 |
| Cloth light (bone) | #D9CDBE |
| Accent warm (tactical orange) | #E8862A |
| Accent rust | #B5432C |
| Glow (visor cyan) | #4FF4FF |
| Olive | #7D7A3A |
| Dark olive | #5D6334 |

Shape rules: big rounded helmet with a dark visor band; the glowing visor shape is each Operator's identity (Jax: full wraparound cyan visor; Juno: thin orange band; Brask: two round green lenses; Cable: one violet cyclops lens). Visors must be original shapes, never copies of a Titanfall character's visor. Ear pods, chunky vest, big shoulder/knee pads, thick boots, boxy jump-kit backpack with two glowing vents and the Rigfall insignia (inverted triangle with a V, shapes only, never letters). Only visors, vents and small gun details glow. Teams are shown by the game's ring under each fighter, never by suit colour.

## Technical specs
One Unity unit = one map tile.

| Asset | Triangles | Texture | Topology | Size in Unity |
| --- | --- | --- | --- | --- |
| Operator | 6,000-8,000 (target 7,000) | 1024 | Quad | 1.35 units tall, ~0.8 wide footprint |
| Weapon | 600-1,500 (target 1,000; Bonfire/Longshot 1,500) | 512 | any | rifle ~0.69 long (0.6 +15%, approved 2026-12-09: reads better next to the chunky Operators) |
| Gadget prop | 500-800 | 512 | any | hand-sized |
| Rig | 9,000-12,000 total (target 10,000) | 1024 | Quad + Generate Parts | ~2.7 tall, ~1.9 wide |
| Wall / crate tile | 200-600 | 512 shared | any | exactly 1 x 1 footprint |
| Bush / tree / lamp | 300-1,500 | 512 | any | bush under 1.1 tall |

- Pivots: characters and Rigs at ground centre between the feet, facing +Z. Weapons at the grip, barrel along +Z. Map pieces at bottom centre. (Fix on import if Tripo differs.)
- Textures: base colour WITHOUT baked lighting or shadows (the game's toon shader lights everything). Glow parts are flat bright colour in the texture.
- Export: FBX + separate PNG textures.

### Names and folders
| Kind | File | Folder |
| --- | --- | --- |
| Operator | `OP_<Name>.fbx` | `Assets/Rigfall/Art/Operators` |
| Weapon / gadget prop | `WP_<Name>.fbx` | `Assets/Rigfall/Art/Weapons` |
| Rig | `RIG_<Name>.fbx`, parts named `Legs_L Legs_R Hips Torso Arm_L Arm_R Pod_L Pod_R` | `Assets/Rigfall/Art/Rigs` |
| Map piece | `ENV_<Name>.fbx` | `Assets/Rigfall/Art/Map` |

### Checklist (every asset)
- Thumb-sized on screen it is still recognisable.
- Feet flat on the ground; characters in A-pose with arms clear of the body.
- No holes, floating bits or melted shapes (hands, visor, backpack).
- Under the triangle budget.
- Visor/glow parts clean and bright.
- Side by side with the golden model, clearly the same game.

## Assets

### Operators (character style block + turnaround line + this line). Tripo: multiview, Smart Low Poly 7,000, Quad, auto-rig humanoid.
- **Jax** (`OP_Jax`): first make an updated sheet with the new visor (edit prompt below), save its front/side/back crops to `Art/Reference/Jax/`, then use those. Sheet edit prompt: Keep this character sheet exactly the same: same character, poses, colours, armour, mask and layout. Change only the visor: replace the two angled cyan eye slits with a single full-width wraparound glowing cyan glass visor that covers both eyes and curves around the sides of the helmet, with a thin dark frame. Apply it to every view and every face on the sheet. Fallback prompt: Character: Jax, assault pilot, the classic Titanfall-style pilot. Main suit colour deep maroon #8A2A34, second colour charcoal #33363E, grey armour plates. Rounded helmet with a red stripe over the top, a single full-width wraparound glowing cyan #4FF4FF glass visor covering both eyes and curving around the sides of the helmet, with a thin dark frame, full respirator mask with two round filters instead of a face. Small ear pods with cyan lights. Chest vest with frag grenade pouches. Backpack jump kit with the inverted-triangle insignia and two cyan thruster vents.
- **Juno** (`OP_Juno`): Character: Juno, fast medic-runner. Slimmer and lighter armour than the others, fewer pads, athletic stance. Main suit colour teal #1F8A86, second colour off-white #D9DDE2, grey armour. Rounded helmet with a single horizontal glowing orange #FFA23A visor band; lower face visible with warm brown skin. Small slim backpack jump kit with orange thruster vents. A stim injector holstered on the right thigh with an orange glowing vial. Small medical cross shapes on the shoulder pads (no text).
- **Brask** (`OP_Brask`): Character: Brask, silent assassin. Medium athletic build, sleek close-fitting light armour over a charcoal undersuit, small low-profile shoulder and knee plates. Main colour olive #6D7440, second colour dark brown #3D3529. Full-face tactical helmet, no face showing: smooth dark faceplate with two round glowing green #9DFF5A goggle lenses, under a deep olive cloth hood draping onto the shoulders. Bright green #9DFF5A non-glowing cloth scarf around the neck. Two short throwing knives with glowing cyan edges sheathed crosswise on the chest; small pouches on a slim belt. Slim backpack jump kit with green thruster vents. No cape. (Changed 2026-12-09 at the user's request from combat engineer to assassin.)
- **Cable** (`OP_Cable`): Character: Cable, mobility scout. Lean and agile build, light armour. Main suit colour navy #2B3F6B, second colour tan #B89A68. Helmet with a single large round glowing violet #C46BFF cyclops lens in the centre of a dark visor band; lower face visible with brown skin. Grapple launcher mounted on the left forearm: a chunky box with a steel hook tip and a coiled dark cable. Compact backpack jump kit with violet thruster vents.

### Weapons (weapon style block + this line). Tripo: single image, Smart Low Poly, no rig. See "Weapon formula" below.
- **Warden R-9** (`WP_Warden`): Compact bullpup assault rifle with a straight box magazine, short rail sight on top and a glowing cyan strip along the side. The all-rounder: medium length, balanced shape.
- **Wasp V-90** (`WP_Wasp`): Small stubby submachine gun with a vertical foregrip, a long curved magazine and a short fat barrel. Smallest gun in the set.
- **Bulldog S-8** (`WP_Bulldog`): Pump-action combat shotgun with a very wide flared double barrel, chunky pump grip and orange shell holders on the side. Short and heavy.
- **Bonfire L-50** (`WP_Bonfire`): Heavy light machine gun with a big round drum magazine underneath, a carry handle on top and a perforated barrel shroud. Biggest and bulkiest gun in the set.
- **Longshot DMR** (`WP_Longshot`): Semi-automatic designated marksman rifle, longer than an assault rifle but chunkier and shorter than a sniper: a medium-long thick barrel with a slotted muzzle brake, a compact scope with a glowing cyan lens on a top rail, a straight box magazine, orange grip panels and a solid stock. No bipod. (Split from the old "Longshot K-4" on 2026-12-15 to follow the game, which has two separate guns.)
- **K-4 Deadeye** (`WP_Deadeye`): Power sniper. Long sniper rifle with a long thin barrel and round muzzle brake, a scope with a glowing cyan lens, a box magazine and a thumbhole stock. Longest gun in the set. Picture already chosen: `Art/Reference/Weapons/K4_Deadeye_ref.png`.
- **Magpie .50** (`WP_Magpie`): Oversized heavy revolver with a big six-chamber cylinder, a thick hexagonal barrel and an orange grip. One-handed pistol size.

### Gadget props (made in Blender, no Tripo; decided 2026-12-15). Scripts: `Tools/Blender/gadgets.py` (designs), `export_gadgets.py` (game-ready export), `check_gadgets.py` (check render), shared style `rlib.py`.
Same look and export as the map kit: rounded toy shapes, 512 baked colour texture (no lighting), up to 800 triangles, saved to `Assets/Rigfall/Art/Weapons`. Forward is Unity +Z (tip/nose/blade forward). Pivot: Frag, Hook and Rocket at their centre; Beacon and Mine at bottom centre (they sit on the floor); Arc Knife at the middle of the handle.
- `WP_Frag` (Jax): Round frag grenade about 0.15 wide, olive body with dark ridges, steel top with a red light, orange pull ring. 776 tris.
- `WP_ArcKnife` (Brask): Throwing knife about 0.38 long, thick dark handle wrapped in orange, steel blade with a glowing cyan edge. 388 tris.
- `WP_Hook` (Cable): Three-pronged grapple hook head about 0.31 long, steel prongs with orange tips, glowing violet #C46BFF core. 776 tris.
- `WP_Beacon` (Moss): Field beacon about 0.48 tall on three feet, cream #D6CFB8 body with green #2F6B4F bands, glowing mint #7DFFB0 bulb and side window. 776 tris.
- `WP_Mine` (Tess): Low disc mine about 0.26 wide, purple #6B3D78 body, lilac #C9C3D6 top, magenta #FF5AD0 centre light. The red warning flash is done in the game, not baked in. 696 tris.
- `WP_Rocket`: Shared rocket for every rocket projectile in the game (Hammerhead, Rig rocket pods and any others). Short fat rocket about 0.27 long, white body, red nose, orange fins and band. 560 tris. Scale it up or down per weapon in Unity.
- No Overdrive prop: Juno's Overdrive is an effect on her thruster pack (vents glow brighter and trail), made in the game, not a model.
- No launcher model for now: the Hammerhead launcher is left out (decided 2026-12-15). The old `WP_Breaker` / `WP_BreakerMissile` lines are replaced by `WP_Rocket`.
- `ENV_AmmoCrate`: Military supply crate with an olive body, a tactical orange stripe band, a dark lid and a glowing amber light on top. Fits a 1-tile footprint.

### Rigs (Rig style block + this line). Tripo: multiview, Smart Low Poly 10,000, Quad, Generate Parts, NO skeleton (the game animates the parts in code).
- **Pioneer** (`RIG_Pioneer`, 100%): Olive #76824A and tan #CDB98C. A long heavy cannon on the right arm, a big armoured fist on the left arm, and two rocket pod boxes with red missile tubes on the shoulders. Cyan sensor eye.
- **Warhound** (`RIG_Warhound`, 106%): Steel grey #5D646E and hazard yellow #D9A62E. Widest and bulkiest mech. A tall hazard-yellow shield plate on the left arm, a fat short scatter-gun barrel on the right arm, and exhaust stacks on the shoulders instead of rocket pods.
- **Shell Shock** (`RIG_ShellShock`, 100%, narrower legs): Desert tan #A89A72 and dark brown #5D5446. A long mortar tube angled up over the right shoulder, a radar dish on the left shoulder, and a small sidearm cannon on the right forearm. Slimmer legs.
- **Kestrel** (`RIG_Kestrel`, 92%): Slate blue #5F7186 and light grey #B9C3CC. Smallest, slimmest mech. Swept-back fins on the shoulders instead of pods, a long flamethrower nozzle with a small blue pilot light on the right arm, and two round fuel tanks on the back.
- **Ronin** (`RIG_Ronin`, 100%): Gunmetal #2F3440 and crimson #B3262E. Two tall crimson crest blades rising from the shoulders, a long sword blade with a glowing cyan edge on the right arm, a round magnetic emitter disc on the left forearm, and a crimson chest plate.

### Map kit (made in Blender, no Tripo; decided 2026-12-15). Scripts: `Tools/Blender/mappieces.py` (designs), `export_map.py` (game-ready export), `check_map.py` (check render), shared style `rlib.py`.
Style: chunky rounded toy shapes, kit colours, light worn edges and soft colour variation baked into a 512 texture (no baked lighting). Exported low-poly (chamfered edges), pivot at bottom centre, 1 unit = 1 tile, to `Assets/Rigfall/Art/Map`.
- `ENV_Wall_1..3` (1x1, 1 tall): slate concrete block, steel cap with bolts. 1: orange hazard stripes + side panel. 2: vent grille + chipped corner block. 3: steel face plate with rivets and an orange band.
- `ENV_EdgeWall_1..2` (1x1, 1.25 tall): darker perimeter block with support ribs, orange stripe and a steel rail on top. 2 adds an amber warning light.
- `ENV_Crate_1..3` (1x1, 0.9 tall): olive with dark frame edges and metal corner caps. 1: stencil triangle. 2: steel straps and a handle. 3: big crate with a small one stacked on top.
- `ENV_Bush_1..3` (about 1.3 x 1.3 so neighbours merge into hedges, about 1.06 tall): dense tuft of leaf-shaped grass blades, dark green at the base to bright yellow-green tips (Brawl Stars-style). No trees (removed at the user's request).
- `ENV_Lamp` (~2.5 tall): floodlight post with a warm glowing lamp head.
- `ENV_SpawnPad` (1x1 flat): round pad with a glowing ring (the game recolours the ring per team).
- `ENV_Puddle_1..2` (~0.9 x 0.8 flat): simple shallow puddle, blue with a lighter centre, no rim (replaced the water tile at the user's request).

## Weapon formula (every weapon, set with the Warden R-9 on 2026-12-09)
1. **Picture.** Tripo image-to-image with `Art/Reference/Weapons/Rigfall_rifle_style_ref_clean.png` (the rifle cut from Jax's sheet, letter-like markings painted out; the uncleaned version made Tripo copy them onto the Wasp) as the style reference. End the weapon line with what must be clearly visible, and "Plain panels with no markings or symbols."; add "letters, symbols, logos" to Avoid. Prompt = "Use image[1] only as the art style reference: match its chunky toy proportions, bevelled shapes, matte materials and colours. Make a NEW weapon, shown on its own." + weapon style block + "Weapon: " + the weapon's line + "Pure side view facing right preferred over three-quarter if it shows the whole weapon more clearly." + "Avoid: realistic, photoreal, gritty, tiny details, noisy textures, cables everywhere, text, logos with letters, cluttered background, cropped, hands, characters." Make 2 options (5 credits each); the user picks. A clean side view models best. Tripo sometimes returns the weapon lying along X instead of Y: check the bounding box, and if X is the long side turn it with `Tools/Blender/rotz.py <in> <out> 90` (barrel must end up along +Y) before measuring with `sideplot.py`/`gridside.py`.
2. **Model.** `tripo make <picture> --model H3.1 -p smart_low_poly=true -p quad=true -p face_limit=1000` (45 credits; dry-run first). Comes back ~2,400 triangles.
3. **Export (Blender, free).** Mark Grip (middle of the pistol grip), Support (under the front of the gun, where the left fist goes) and Muzzle on a side render with a grid. Decimate to the budget, scale to length, barrel along Unity +Z, pivot at the Grip, empties `Grip`, `Support`, `Muzzle` as children, 512 PNG. Script: `export_weapon.py`.
4. **Hold check on Jax (free).** Jax is the universal test. Then check Juno, Brask and Cable the Unity way (Jax's pose, gun on each right hand with their offset, left hand by IK). Count gun points inside each torso (target: under 1%). Render body, aim side, hand close-up, game camera.
5. **Log** in `ASSET_LOG.md` and save the check images to `Art/Reference/Weapons/checks/`.

Hold rules learned on the Warden (keep for every weapon):
- Operators have **+25% arms and +15% gloves** (see Operator formula step 6b). Use the **shouldered rifle stance**: upper body turned 60 degrees through the spine only (Spine -23, Chest -23, UpperChest -14, lean 10 degrees forward, Neck +30, Head +30 back towards the aim), legs facing forward, stock butt at the right shoulder (it may tuck into the shoulder/armpit; nowhere else may the gun enter the body), gun at chest height in front. With the original short arms this needed a 90-degree turn and the gun hugged the chest.
- **Never twist the wrists more than 20 degrees**: Tripo's gloves tear into spikes. Curl all four fingers together around the knuckle line (mitten curl, ~25/25/15 degrees), never one finger at a time.
- The gun's **position** follows the right hand; its **direction** is locked to where the Operator faces (wrist angles differ per Operator, so following the wrist tilts the gun).
- Anchor to the **glove mesh**, not the finger bones. Tripo's auto-rig can misplace a hand (it squashed Brask's right finger bones onto his wrist, so his glove followed his forearm). Check every new Operator: each hand's bones should sit inside its glove and ~150+ glove vertices should follow the hand. If one side is wrong, rebuild it from the good side with `Tools/Blender/mirror_arm.py` (the models are mirror-symmetric), before the arm stretch.
- Pistols (Magpie): one hand, no Support point.

## Weapon hold in Unity
Files: `Assets/Rigfall/Art/Weapons/WP_<Name>.fbx` (+ `_BaseColor.png`), `Assets/Rigfall/Art/Animations/ANIM_Hold_Rifle.fbx`, `Assets/Rigfall/Scripts/RigfallWeaponHold.cs`.
1. Weapon FBX: Rig = None; material uses the PNG. Operator FBX and `ANIM_Hold_Rifle.fbx`: Rig = Humanoid (the hold file has Jax's skeleton; use "Create From This Model"). The clip inside is called `Armature|Scene`; rename it `Hold_Rifle`.
2. Animator: base layer = locomotion; add a layer "UpperBody" with an Avatar Mask (spine, chest, neck, head, both arms; no legs, no root), weight 1, **IK Pass ticked**, playing `Hold_Rifle`.
3. Drop the weapon prefab under the Operator, add `RigfallWeaponHold` to the Operator, drag the weapon into "Weapon", choose the Operator in "Preset". Hand To Grip values (fraction of height, Operator space x right / y up / z forward), measured with the Warden on the +25% arm Operators: Jax (-0.0281, -0.0513, 0.0656); Juno (-0.0150, -0.0055, 0.0655); Brask (-0.0299, -0.0168, 0.0249); Cable (-0.0410, -0.0512, 0.0881). Then pick the gun in "Weapon Type"; the script fills the values for each gun. Wasp V-90: Jax (-0.0245, -0.0513, 0.0656); Juno (-0.0256, -0.0419, 0.0544); Brask (-0.0263, -0.0168, 0.0249); Cable (-0.0247, -0.0565, 0.0774). Bulldog S-8: Jax (-0.0255, -0.0506, 0.0661); Juno (-0.0284, -0.0419, 0.0544); Brask (-0.0291, -0.0168, 0.0249); Cable (-0.0275, -0.0565, 0.0774). Bonfire L-50: Jax (-0.0299, -0.0513, 0.0656); Juno (-0.0310, -0.0419, 0.0544); Brask (-0.0317, -0.0168, 0.0249); Cable (-0.0301, -0.0565, 0.0774). Longshot DMR: Jax (-0.0310, -0.0513, 0.0656); Juno (-0.0321, -0.0419, 0.0544); Brask (-0.0328, -0.0168, 0.0249); Cable (-0.0312, -0.0565, 0.0774). One hold clip (ANIM_Hold_Rifle) serves rifles, SMGs, shotguns, the LMG and the DMR. Magpie .50 (two-handed pistol grip, play `ANIM_Hold_Pistol` instead): Jax (-0.0221, -0.0513, 0.0656); Juno (-0.0232, -0.0419, 0.0544); Brask (-0.0239, -0.0168, 0.0249); Cable (-0.0227, -0.0566, 0.0773). Pistol stance: gun in front of the chest near the centre line, right fist on the grip, left fist wrapped over it from the gun's left side; light upper-body turn (Spine -6, Chest -6, UpperChest -4, Neck +8, head +8), no lean. The Magpie's Support empty is where Jax's left wrist sits (Unity's left-hand IK target is the wrist). Params: `Tools/Blender/hold_pistol_params.json`; holdtest also supports `one_hand` for a true one-handed pose.
4. The left hand is pulled to the weapon's `Support` point; its wrist rotation is left to the animation on purpose.

## Not Tripo assets
Bullets (gold kites, in code), effects (particles), aim cones and rings, UI and icons (2D), the ground.

## Unity integration (first time, with Jax)
- Add a texture slot to `Rigfall/Toon` and replace the scaled-copy outline with a mesh-following shader outline for skinned meshes.
- Humanoid rig, 1.35 units tall facing +Z. Weapons follow the right hand with `RigfallWeaponHold.cs` (see "Weapon hold in Unity").
- Keep the code-built models as a fallback for anything without an FBX yet, so the game always runs.
- Rigs: map the named parts onto the existing Rig part slots so the forming, walking and scatter animations keep working.
