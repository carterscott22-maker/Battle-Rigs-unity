# Art kit vs the main game (GitHub `carterscott22-maker/rigfall`, `index.html`)

Checked 2026-12-15 against commit `3c8c978` (main branch). `index.html` is the main game ("Battle Rigs Prototype"); `look.html` is the "New Look Test" page and is not covered here.

The web game draws everything with three.js shapes in code (no model files are loaded), so nothing in this kit is wired into it yet. This list is what the game has, and whether the kit has art for it.

## Operators (game: 6)
| Game | Gadget | Kit |
|---|---|---|
| Jax | Frag | Done |
| Juno | (see game) | Done |
| Brask | (see game) | Done |
| Cable | (see game) | Done |
| Moss | Field Beacon | Not in the kit |
| Tess | Hidden Mines | Not in the kit |

## Weapons (game: 11)
| Game | Class | Game `len` | Kit |
|---|---|---|---|
| Warden R-9 | Assault rifle | .55 | Done (0.69) |
| Wasp V-90 | SMG | .40 | Done (0.55) |
| Bulldog S-8 | Shotgun | .50 | Done (0.66) |
| Bonfire L-50 | LMG | .62 | Done (0.76) |
| Magpie .50 | Revolver | .30 | Done (0.46) |
| Longshot DMR | DMR (marksman rifle) | .72 | Done (0.80) |
| K-4 Deadeye | Power sniper | - | Picture chosen (`K4_Deadeye_ref.png`), no model yet |
| Dynamo R-6 | Arc burst rifle | .56 | Not in the kit |
| Stormcoil T-3 | Arc sidearm | .34 | Not in the kit |
| Boxer SL-4 | Slug shotgun | .56 | Not in the kit |
| Anvil GL-3 | Grenade launcher | - | Not in the kit |

Kit lengths are about 1.25x the game's `len` (the kit's +15% art size, plus the kit's own scale); the order from small to big matches.

## Rigs (game)
Pioneer, Warhound, Shell Shock (id `longbow`), Kestrel, Ronin; Undertow is benched. Kit plans the first five; none made yet.

## Other things in the game with no kit art yet
- Gadgets: Frag, Overdrive, Arc Knife, Grapple, Beacon, Mines, plus Rig abilities. Kit now has `WP_Frag`, `WP_ArcKnife`, `WP_Hook`, `WP_Beacon`, `WP_Mine` (Blender). Overdrive has no prop: it is an effect on Juno's thruster pack.
- Heavy weapons: Hammerhead guided rocket (game). The kit drops the "Breaker" launcher and has no launcher model; `WP_Rocket` is the shared projectile for every rocket.
- Grunts (Skirmish mode).
- Maps: Outpost, Dry Dock, Crossfire (Skirmish), Scrapyard. The kit now has the map pieces to build them (walls, edge walls, crates, bushes, lamp, spawn pad, puddles; made in Blender 2026-12-15).
