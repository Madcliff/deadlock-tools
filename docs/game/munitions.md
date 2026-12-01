# Munitions

How Battlestar Galactica: Deadlock stores munition types (missiles, torpedoes, mines, nukes ...), and how the toolkit
copies one into a new type (`shipdb addmunition`, Armaments tab → Munitions → **Copy as a new munition…**,
`deadlock_tools/munition_types.py`). Stats of any munition are edited with `shipdb setmunition` or on the Armaments tab.

## Where a munition type lives

| Place | What it holds |
|---|---|
| `MissileDataTable` (level5, 6, 7, 8, 85, 9) | one entry per type: name, id, text IDs, guidance, faction, salvo size, `MaxMissiles`, launch delays, costs, `shipExclusionList`, DLC, AoE, velocity, range, damage |
| `MissileImageDataTable` (same six levels) | `Icon`, `IconTop` per munition. Several tables share this layout (weapon and other icons), so the munition one is the table whose ids are the munition ids |
| `MissileFactory` (level9) | munition id → missile prefab, a `PPtr(6, path id)` into `sharedassets9.assets` |
| missile prefab (`sharedassets9.assets`) | the projectile GameObject tree: `Missile`, a mover (`MissileMoverUnguided` …), `MissileDetonator`, mesh, particles, audio, `Rigidbody`, colliders. `Missile.missileType` is the id the game looks up the munition's stats with (`MissileDataTable.Find`); nothing sets it at runtime (only the F3D demo launcher writes it), so every munition type needs its own prefab |
| research (level5, level85) | `WarRoomDataTables.BlueprintInfo[campaign].MunitionUnlocks`, the same entry layout as `SquadronUnlocks` (id, mission, RP cost, label, unlocked); see [squadrons.md](squadrons.md#research). Squadron-only munitions (Raptor Torpedo, Assault Raptor Guided, Scorpion Rocket) have none |
| `Assembly-CSharp.dll` | the munition enum (obfuscated `LJPOLGLDKBA`, anchor `ColonialRaptorTorpedo = 12`, vanilla 0–29). Campaign stock data (`ShipStockData`, `Dictionary<munition, MunitionStockData>`) iterates it with `Enum.GetValues` |

Text: `descriptionID` is the name in the `default` localisation table (115 "Rocket" for the Raptor Torpedo);
`descriptionHeaderID` / `descriptionBodyID` are in `blueprint_descriptions` (-1 for squadron-only munitions).

A squadron fires the munitions listed in its `SquadronDataTable.MunitionSlots` (see
[squadrons.md](squadrons.md#munitions)); a capital ship gets them through the research tree and the munition table's
faction, DLC and exclusion list.

## New munition types

`create_munition` copies a donor:

1. clones the donor's missile prefab tree in `sharedassets9.assets` (new object ids, internal pointers remapped,
   shared meshes/materials/audio kept) and sets the copy's `Missile.missileType` to the new id;
2. appends a copy of the donor's `MissileDataTable` and `MissileImageDataTable` rows (new name and id) to all six levels;
3. adds `MissileFactory` id → the new prefab in level9;
4. optionally copies the donor's `MunitionUnlocks` research entries (never "unlocked at start") and writes new
   name/heading/description strings;
5. the caller adds the munition enum member (`ship_types.add(..., munition=True)`); DLL rebuilds keep munition members
   like ship and squadron ones (`CustomMunition<id>` for an id with none).

The new munition starts with the donor's stats and visuals; change the stats afterwards. Untested in game.

## Combat stats

Hits use the missile prefab's `Missile.damage` (16 reads): `HullDamage`, `ArmourDamage`, `SubSystemDamage`, `Range`
(blast radius; 0 = direct hit), `SubsystemSpreadDamage` / `SubsystemSpreadCount`, `AppliesIrradiatedStatus`,
`IrradiatedTurns`, `IrradiatedPercentage`. `Missile.DisplayDamage` (unused) and `MissileDataTable.DisplayDamage` (the
UI's "listed" damage, 1 read) are copies. Speed is `Missile.maxVelocity` (17 reads; the table's `MaxVelocity` 3, a
prediction helper). Range is two values: `MissileDataTable.Range` is the firing range targeting uses (26 reads:
`FireMissileAction`, the multi-munition button ...), `Missile.range` how far the missile flies. The mover component holds
`maxTurnRate` and, on guided munitions (`MissileMoverTargetSeeking`), `accuracyPC`. Stock examples: Colonial Guided
6/6 hull/armour, speed 50, accuracy 0.8, turn 60; Colonial Torpedo 4/4, speed 100, unguided turn 0.6; Raptor Torpedo 4/4,
speed 50, range 4000.

Every stock munition has its own prefab (30 MissileFactory entries, 30 prefabs). `shipdb munitionstats` /
`setmunitionstats MUNITION hull=8 armour=6 blast=30 speed=70 range=5000 ...` and the Armaments munition editor's
**Combat** section write the prefab and keep the table copies (and both ranges) equal.


Magazine capacity scales the initial battle load during ship munition setup, before the first HUD update. Campaign and resumed battles can restore their saved remaining ammunition over that initial load.


The loadout picker uses `SlotInfoWidget` to render munition details. Its per-ship preview comes from
`StreamingAssets/deadlock-magazine-<ShipType>.txt`, generated from the ship prefab when it is edited, cloned, or imported. For a manual bundle replacement,
refresh the preview with `dll mechanics --magazine-bundle SHIP_BUNDLE`. The preview
includes the base capacity multiplier. Battle crew and subsystem effects are evaluated in battle.
Blueprint tooltips and campaign supply transactions continue to use their native data paths.

### Launcher appears ready but target selection does not queue fire

The Mercury Mk II battle log showed `already has commands to fire missiles for slot` immediately after target selection on multiple slots. `BattleManager.CreateFireMissileCommand` rejects the request if it finds a matching queued order or if `ShipInfo.GetFiringMissiles(slot)` reports an active salvo. That guard runs before the separate cooldown check. A zero cooldown alone does not establish that the slot can accept a new order. The installed Mercury Mk II prefab has a one-turn base cooldown and a 10× magazine multiplier. Which of the two duplicate-order conditions remained set in the reported battle is unverified.

Comparison against the GOG backup taken before the magazine update found the same 10× module, one-turn cooldown, Fire Control reload range (20–200%), and Guided/Torpedo salvo and delay settings. The new battle-start hook scales the per-slot stock before storing it. The loadout hook clones a stats row for display. Both the order rejection method and the salvo executor's `Tick` were identical in the compared DLLs.

The log shows duplicate-order rejections across multiple slots after a round whose submitted command list contains no Mercury missile orders. Since the queued-order check compares only the first matching ship command, the per-slot firing flags are the stronger lead. The executor clears a flag when it finishes. Battle rounds run for 120 ticks, first-launch delays can be staggered, and the next simulation start clears the executor lists. An unfinished executor could therefore leave a firing flag set after cooldown expires. The affected run did not log per-slot executor state, so the reason those flags would stay set remains unconfirmed.

The installed DLL confirms a round-end cleanup gap. `BattleSimulation.AGHCBGMGFKG` calls `Cancel()` on surviving command executors before publishing the round-end event. The missile executor's `MOJBPAOMBKP.Cancel()` immediately returns. A salvo still running at that boundary therefore keeps its per-slot firing flag, which the normal `Tick()` completion path would clear. The next simulation clears the old executor list. This can keep a slot locked even after its cooldown expires. A targeted fix can release the slot when its unfinished executor is canceled through the native completion path, without changing cooldown or treating unfired rounds as spent ammunition. The affected battle log does not record individual salvo completion times.

The patched missile executor now runs the same completion sequence on cancellation as on normal completion. It clears the slot's firing flag and sends the normal slot notification. It skips completed salvos and leaves cooldown and remaining ammunition to their existing paths.

The Mercury Mk II adjusts its inter-missile delay after each launch. It divides the ticks left in the round by the remaining shots in the actual Fire Control-adjusted salvo, rounds down, and caps the delay between one tick and the normal cadence for positive delay values. The first launch still follows its normal stagger. If there are fewer ticks than shots, the launcher fires at one missile per tick and round-end cleanup releases the slot with the unfired ammunition still aboard.
