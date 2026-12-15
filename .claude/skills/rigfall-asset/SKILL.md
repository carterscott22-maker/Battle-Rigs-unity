---
name: rigfall-asset
description: Make one Rigfall 3D asset with Tripo in the locked art style and bring it into Unity. Use when the user asks to make, regenerate or import a Rigfall Operator, weapon, gadget prop, Rig or map piece (for example "make Juno", "do the Wasp", "/rigfall-asset Pioneer").
---

# Make a Rigfall asset

Consistency is the whole point. Follow these steps exactly, every time, for one asset at a time.

## 1. Load the rules
- Read `Docs/RIGFALL_ART.md` in full. It is the source of truth: style blocks, palette, budgets, names, folders.
- Read `Docs/ASSET_LOG.md` (create it if missing, with the table header from step 7) to see what already exists and which Tripo model version and settings were used.
- Find the asset's entry. If the user named something not in the art bible, stop and ask whether to add it (and draft its line in the same style) before generating anything.

## 2. Build the prompt (never improvise the style)
- Prompt = the matching style block, verbatim + (Operators only) the turnaround line + the asset's own line, verbatim.
- Negative prompt = the art bible's negative prompt, verbatim.
- Show the user the final prompt before spending Tripo credits.

## 3. Get the input pictures
- Look in `Art/Reference/<AssetName>/` for `front.png`, `side.png`, `back.png` (or one `threequarter.png` for props and map pieces).
- If they exist, use them. Pictures beat text for consistency.
- If they don't: list the Tripo tools you have. If one makes images, generate the turnaround with the prompt above, using `Art/Reference/Jax_ReferenceSheet.png` as the style reference if the tool accepts one, and show it to the user for approval before making the 3D model. If no image tool is available, ask the user to make the turnaround in their image tool with the prompt and save it to that folder. Use text-to-3D only if the user explicitly says to.

## 4. Generate in Tripo with locked settings
- Use the pinned Tripo model version from the art bible. If none is pinned yet, use the default, then write the version you used into the art bible and tell the user.
- Operators and Rigs: multiview input. Props and map pieces: single image.
- Apply the art bible's settings for the asset type: Smart Low Poly target, Quad topology where listed, Generate Parts for Rigs, base colour without baked lighting.
- Make 2 candidates when credits allow, show the user previews, and let them choose. Never pick for them on looks.
- Record any seed or task id Tripo returns.

## 5. Finish
- Operators: auto-rig as humanoid. Rigs: no skeleton; make sure the parts are separate and name them `Legs_L Legs_R Hips Torso Arm_L Arm_R Pod_L Pod_R` (tell the user if Tripo merged any).
- Export FBX with PNG textures, named and placed exactly as the art bible says.

## 6. Import and check in Unity
- Import, set scale, pivot and facing to the specs, and apply the Rigfall toon material (with its texture slot).
- Wire it into the game in place of the code-built version, keeping the code-built fallback for everything else.
- Check: triangle count against the budget; recompile with zero console errors; enter Play mode and take a screenshot from the gameplay camera with the new asset next to the golden model (`OP_Jax` once approved).
- Go through the art bible checklist and report each item as pass or fail to the user, with the screenshot. If anything fails, say what you'd change (prompt line, input picture or setting) and ask before regenerating.

## 7. Log it
Append a row to `Docs/ASSET_LOG.md`:

| Date | Asset | File | Tripo version | Input (pictures/text) | Settings | Seed / task id | Triangles | Status |

Status is one of: In Tripo, In Unity, Approved. Only the user approves.

## Never
- Never edit the style blocks, palette, budgets or names in the art bible without the user's say-so.
- Never switch Tripo model versions mid-project without asking.
- Never batch-generate many assets at once; one asset, fully into the game, then the next.
