# Fleet icons (campaign map models)

What the campaign map (war room) shows for a fleet, where that comes from, and how the tools change it. Inspected in
vanilla GOG 1.5.113 (= Steam): level files from `regression-levels`, `sharedassets5.assets`, and the clean
`Assembly-CSharp.dll`.

## Tables

Two `BlackLab.Foundation.ObjectFactoryBase<TData, ShipType>` MonoBehaviours map a ship type ID to a prefab. Each is
found by its GameObject's name in a scene file. Each entry is `id` (the ship database ID), `name` (a free label, often
stale: `revenent`, `atlus`) and `prefab`, a PPtr `(file id, path id)` into one of the scene's external files.

| Table | Scenes | Entries (vanilla) | Prefabs |
|---|---|---|---|
| `FleetModelFactory` | `level5`, `level85` | 35 | `*Fleet` GameObjects in `sharedassets5.assets` (`JupiterFleet`, `JupiterMk2Fleet`, `OrionFleet` …) |
| `ProjectionFactory` | `level5`, `6`, `7`, `8`, `85`, `9` | 66 | `*Projection` GameObjects (the hologram), e.g. `ColonialMercuryProjection` |

The file id is local to each scene's external list. In `level5`, file 2 is `sharedassets5.assets`. In `level85` it is
file 3, because file 2 is `sharedassets85.assets`. The path ids are the same in both. So a pointer can be copied
between entries of the same scene, but not from one scene to another. `shipdb fleeticon` only copies within a scene.

## Who reads `FleetModelFactory`

`FleetIconPositioner` (the war-room fleet marker) gets the factory through `RefMan.GetBehaviours<FleetModelFactory,
WarRoomManager, GameData, NavigationNodeGraph, WarRoomActiveFleetsManager>`. When it places a `FleetGroup` on an anchor
point, it calls `Create(shipType, …)` with the `ShipType` of the group's **first** ship (`FleetGroup.FleetShips[0]`).
It then positions the result and reads its `FleetIcon` component. One decoy copy of the method reads `FleetShips[1]`;
the copies the game uses read index 0. So the model follows the fleet's lead ship, not each ship in the fleet.

## Vanilla quirks

- Every Cylon ship, and the `-1` "none" entry, points at the generic **`Cylon Fleet`** prefab (path 1921).
- The DLC Colonial ships **Colonial Mercury** (29) and **Colonial Valkyrie** (30) also point at `Cylon Fleet`. A
  copied ship inherits its donor's pointer, so the **Colonial Mercury MK2** copy shows the same model. Give it a
  Colonial model with the Ships tab's **Campaign fleet icon** card or with
  `shipdb fleeticon "Colonial Mercury MK2" "Jupiter Mk2"`. How a Mercury-led fleet looks in game has not been checked.
- Fighters and civilian ships have no `FleetModelFactory` entry. They have `ProjectionFactory` entries.

## Tool support

- `shipdb fleeticons [--factory F] [--json]` lists the tables. To name the models, it reads the GameObject names
  from the shared asset file that the pointer's file id names. It looks beside the level file, then in the levels
  folder. Without that file (the test copy of the levels has none) the model is `null` and only the ids are shown.
- `shipdb fleeticon TARGETS SOURCE` overwrites each target's PPtr with the source's. `--add-missing` appends an entry
  for a target that has none. The new entry gets the source's pointer, and the factory's later fields are shifted, as
  the clone workflow needs. It also appends a missing `ShipImageDataTable` row (the donor's art) and `ShipFactory`
  row (`--bundle-name`, default the lower-case ship name without spaces). A `ShipFactory` row the ship already has is
  left alone unless `--bundle-name` names a different bundle, which is an error.
- "Copy and add a ship" runs `fleeticon NEW DONOR --factory all --add-missing --bundle-name B`. See
  [technical-findings.md](../technical-findings.md) ("Creating a new ship").
