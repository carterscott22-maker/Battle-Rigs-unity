# Battle Rigs (Unity project)

Unity project for Rigfall, built from the Rigfall art kit.

## First open
1. Open the folder in Unity Hub (made for Unity 6 LTS; any recent Unity 6 version is fine, Hub will ask which to use).
2. Wait for the first import (Unity creates `Library/` and the `.meta` files). Commit the new `.meta` files.
3. Menu **Rigfall > Build Showcase Scene**. It hooks up every model's texture, then saves `Assets/Rigfall/Scenes/Showcase.unity` with:
   - Jax, Juno, Brask and Cable holding the Warden R-9 (press Play to see the hold pose),
   - the six weapons, the six gadget props and the 15 map pieces in rows.

## What is where
- `Assets/Rigfall/Art/Operators` Jax, Juno, Brask, Cable (Tripo, rigged, Humanoid).
- `Assets/Rigfall/Art/Weapons` Warden, Wasp, Bulldog, Magpie, Bonfire, Longshot DMR, plus gadget props Frag, ArcKnife, Hook, Beacon, Mine, Rocket.
- `Assets/Rigfall/Art/Map` walls, edge walls, crates, bushes, lamp, spawn pad, puddles.
- `Assets/Rigfall/Art/Animations` ANIM_Hold_Rifle, ANIM_Hold_Pistol.
- `Assets/Rigfall/Scripts` RigfallWeaponHold (weapon in hands), Editor/RigfallSetup (import settings, materials, showcase).
- `Docs/` art bible (RIGFALL_ART.md), asset log, sync notes with the web game.
- `Art/Reference/` reference pictures and checks; `Tools/Blender/` scripts that rebuild the Blender-made pieces. Both sit outside `Assets` so Unity does not import them.
