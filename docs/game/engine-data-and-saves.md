# Engine: data and saves

Where the game keeps its data and how it reads and writes it. Part of the [engine map](engine-map.md).

## Files in `BSG_Data`

| File | Holds |
|---|---|
| `globalgamemanagers` | Unity settings, scene list, input, tags |
| `globalgamemanagers.assets` | Shaders and the 3,410 `MonoScript` records that link components to classes |
| `levelN` | Scene *N*. **Data tables and game rules set in the editor are here** |
| `sharedassetsN.assets` | Prefabs, meshes and sounds for scene *N*. `sharedassets9.assets` is the large one, with battle prefabs |
| `*.resS` | Raw texture and mesh data for the file of the same name |
| `resources.assets` | Assets loaded by name: text tables, ship names, fonts, icons |
| `StreamingAssets/` | Asset bundles and movies |
| `Managed/`, `Plugins/` | Code. See [engine-map.md](engine-map.md#the-layers) |

[engine-scenes.md](engine-scenes.md) names all 123 scenes and shows which files hold each table.

## Data tables

A table is a component in a scene with a list of records. `DataTableBase` looks a record up by its enum value and logs an error when there is none.

| Table | Record | Holds |
|---|---|---|
| `ShipDataTable` | `ShipDataTableObject` | Hull, armour, speed, slots, costs, points, XP, DLC, bundle name |
| `SquadronDataTable` | `SquadronDataTableObject` | Squadron size, hull, munition slots, points, supply cost |
| `MissileDataTable` | `MissileDataTableObject` | Guidance, salvo size, stock, range, costs, displayed damage |
| `WeaponDataTable` | `WeaponDataTableObject` | Name, icon, arc materials, damage shown |
| `DataTables` | many | Officer ranks and bonuses, FTL cooldowns, boarding and jamming penalties |
| `WarRoomDataTables` | many | Campaign economy, alliances, repairs, auto-resolve |
| `FleetCompositionData` | `FleetBuildData` | Computer fleets |

Three things to know before editing:

1. **Every scene has its own copy.** `ShipDataTable` is in ten level files.
2. **Tables and prefabs overlap.** Hull, armour and slot counts exist in the ship's table record and on its bundle prefab. See [bundle-level-agreement.md](bundle-level-agreement.md).
3. **`MissileDataTableObject.DisplayDamage` is what the UI shows.** The damage dealt comes from the missile prefab.

A *factory* is the same idea with prefabs. Ship factories give the name of the asset bundle to load.

## Asset bundles

Files in `StreamingAssets` with no extension are Unity bundles, each with a readable `.manifest`.

| Group | Contents |
|---|---|
| Ship and squadron names (`colonialatlus`) | The battle prefab |
| Same with `preview` | The model for menus |
| Planet and moon names, `*_skybox` | Backgrounds |
| `battle_shared` | Shared effects, sounds and materials. Ship bundles depend on it |
| Mission names, `*_barks`, `battle_fleet_chatter`, `warroom` | Voice clips |
| `movies/` | Plain MP4 files |

The vanilla manifests list 3,615 WAV files and 170 prefabs.

Bundles are XOR-encoded with the repeating key `15 15 7 13 5 7` (decimal). `AssetBundleManager` reads the whole file into memory, decodes it, and calls `AssetBundle.LoadFromMemory`. So **a bundle briefly takes about twice its size in memory while loading**. Loaded bundles are cached by name until the scene is cleaned up, unless they are marked to stay.

## Text

All text comes from text assets in `resources.assets`: `default` for English, and the same name with `_french`, `_german`, `_spanish` or `_russian`. A missing language falls back to English.

```
1234|Text of the entry<br>second line
```

A line without `|` continues the entry above. Tables store the number. A missing number logs a warning and gives empty text. Ship names come from `ship_names`.

## Player files

Everything is in `Documents\Black Lab Games\BSG`:

| File | Holds |
|---|---|
| `config.txt` | Options (`GameConfig`) |
| `graphics.txt` | Graphics options |
| `campaign0.bsgsave` to `campaign23.bsgsave` | Campaign slots. Slot 0 is the autosave |
| `survival.bsgsave` | Survival run |

The Steam version can use Steam cloud storage instead. Unity's log is in `AppData\LocalLow\Black Lab Games\BattlestarGalacticaDeadlock`.

### Campaign save

- JSON made by FullSerializer from `CampaignState`, in UTF-8. Enums are numbers.
- A save made during a battle is gzip-compressed. The loader checks the first two bytes (`1F 8B`), so it accepts both.
- Saving to any slot also writes slot 0.
- The current save version is 6. Versions below 3 are refused. Older versions are upgraded on load.

**Because enums are saved as numbers, changing the number of an existing ship, squadron or munition breaks saves.** Add new values at the end. A save that uses added content needs the modded DLL and tables to load.

### Battle save

`BattleSaveAgent` writes the running battle into `CampaignState.BattleData`:

1. ID counter, then objects that belong to the scene.
2. Ships (dead ones too), missiles, deployables and props.
3. The mission graph, for story missions.

It walks every child object and saves each component marked for serialization as a type name plus JSON. Objects tagged `DontSave` are skipped, and `BattleSaveInfo` can exclude parts. Components can take part through `PrepareSaveData`, `OnLoad` and `OnResumeMission`.

**A custom component is only saved if it is marked for FullSerializer.** Otherwise it returns with its prefab values after a load.
