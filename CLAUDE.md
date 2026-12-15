# Rigfall (Unity)

For any 3D art work, read Docs/RIGFALL_ART.md first and follow the rigfall-asset skill.

- Art lives in `Assets/Rigfall/Art/` (Operators, Weapons incl. gadget props, Map, Animations). Each FBX has a `<Name>_BaseColor.png` next to it.
- `Assets/Rigfall/Scripts/RigfallWeaponHold.cs` puts a weapon in an Operator's hands (presets per Operator and weapon).
- `Assets/Rigfall/Scripts/Editor/RigfallSetup.cs`: menu **Rigfall > Build Showcase Scene** lays out every asset; **Rigfall > Hook Up Materials** makes one material per FBX from its PNG. Import settings (Humanoid for Operators and hold clips, no rig for the rest) are set automatically.
- Reference pictures and Blender scripts sit outside Assets (`Art/`, `Tools/`) so Unity does not import them.
- The game design source of truth is the web game repo `carterscott22-maker/rigfall` (`index.html`); see Docs/GAME_SYNC.md.
