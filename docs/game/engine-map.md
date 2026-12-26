# Engine map

How *Battlestar Galactica: Deadlock* is put together: what the program is made of, how it starts, and which code runs each part. Read this page first, then go to the page for the part you are changing.

Everything here was read from the unmodified GOG 1.5.113 build. The vanilla `Assembly-CSharp.dll` has SHA-256 `f986555579d2e3e6fea696a04e948bdf0747fb5276e65c28103172b3c5025577`.

| Page | Covers |
|---|---|
| [engine-battle.md](engine-battle.md) | Rounds, ticks, orders, damage, subsystems, squadrons, missiles, AI, replay, missions |
| [engine-campaign.md](engine-campaign.md) | Campaign script, war room turn, battle queue, resource missions, officers |
| [custom-campaigns.md](custom-campaigns.md) | How campaigns are stored, and what a test campaign showed |
| [mission-story.md](mission-story.md) | Mission dialogue and objectives, and what the editor does with them |
| [mission-scripts.md](mission-scripts.md) | The scripts (FlowCanvas graphs) of 34 missions: storage, how they run, kinds of step |
| [engine-data-and-saves.md](engine-data-and-saves.md) | Level files, tables, bundles, text, config and save files |
| [engine-multiplayer.md](engine-multiplayer.md) | Multiplayer, skirmish, survival |
| [engine-presentation.md](engine-presentation.md) | UI, input, cameras, audio, tutorials, achievements |
| [engine-scenes.md](engine-scenes.md) | All 123 scenes, and which level files hold each table (generated) |
| [engine-events.md](engine-events.md) | All bus events, with payload, publishers and listeners (generated) |
| [engine-enums.md](engine-enums.md) | All enums and their values (generated) |
| [engine-class-index.md](engine-class-index.md) | Every class, grouped by subsystem (generated) |

Pages on single features (flak, squadrons, munitions and so on) sit beside these and go deeper on their topic.

## The layers

| Layer | Files | Notes |
|---|---|---|
| Launcher | `BSG.exe` | Small stub that starts `UnityPlayer.dll` |
| Unity player | `UnityPlayer.dll` | Unity 2018.4.3f1, 32-bit. Closed source. Does rendering, physics, audio, scene loading |
| Script runtime | `MonoBleedingEdge/` | Mono with the .NET 4.x profile. The game is not IL2CPP, so its code can be read and patched |
| Game code | `Managed/Assembly-CSharp.dll` | All game rules and UI, plus bundled third-party source |
| Early code | `Managed/Assembly-CSharp-firstpass.dll` | Compiled first: Steamworks wrapper, `AssetBundleManager`, `RefMan`, `RandomEx`, text tables, image effects |
| Managed libraries | other DLLs in `Managed/` | Photon, Newtonsoft.Json, InControl, TextMeshPro, Cinemachine, GalaxyCSharp, UnityEngine modules |
| Native plugins | `Plugins/*.dll` | See [below](#native-plugins) |
| Data | `levelN`, `sharedassetsN.assets`, `resources.assets`, `StreamingAssets/` | See [engine-data-and-saves.md](engine-data-and-saves.md) |

The process is 32-bit, so it runs out of address space at about 4 GB whatever the machine has. See [64-bit.md](64-bit.md) and [performance.md](performance.md).

### What the game code is made of

`Assembly-CSharp.dll` has 5,904 types, 3,333 of them top level. About 1,300 of the top-level types are third-party source: FlowCanvas and NodeCanvas (visual scripting), Photon, FullSerializer, Space Graphics Toolkit (`Sgt*`), Sci-Fi Effects (`F3D*`), Dynamic Decals, AVPro Video, Unity UI Extensions and the post-processing stack. The studio's own shared code is in the `BlackLab.*` namespaces, and most game classes have no namespace.

| Namespace | Holds |
|---|---|
| none | Game classes: battle, campaign, UI |
| `BlackLab.Foundation` | Event bus, component base classes, data table and factory bases |
| `BlackLab.WEGO` | Battle simulation and orders ("WEGO": both sides plan, then turns resolve together) |
| `BlackLab.AI` | AI goals and evaluators |
| `BlackLab.BSG` | `Health`, `Navigation`, `ShipPath` |
| `BlackLab.UI` | Panel and widget framework |
| `BlackLab.FileIO`, `BlackLab.Persistence` | Save files, save hooks |
| `BlackLab.SlitherinePBEM` | Slitherine account service |
| `BlackLab.Achievements`, `BlackLab.Twitch`, `BlackLab.Debugging` | As named |

## Start-up

1. `level0` (`_startup`) loads. It holds the objects that live for the whole session: `GameData`, `NetworkedGameManager` and its sync managers, `DRMManager`, `GogGalaxyManager`, `ReplayStorageManager`.
2. `StartUp` logs the command-line arguments and loads the `battle_shared` bundle, which is never unloaded.
3. It waits for `DRMManager`, which finds out which DLC is installed.
4. It loads `config.txt` through `GameData.LoadConfig` and waits for it.
5. It creates the online platform object with `NetworkedGameManager.CreatePlatform`.
6. It loads the main menu: `main_menu` (level3), or `main_menu_02` (level97) when a season 2 DLC is owned.

After that, scenes change through `LoadingScreen.TransitionToScene`:

| From | To | What is handed over |
|---|---|---|
| Main menu | `war_room` or `galactica_cic` | The active `CampaignState`. The campaign's settings choose which of the two |
| Main menu | `skirmish_setup`, `survival_setup`, `multiplayer_setup` | Nothing |
| War room or a setup screen | `battle` | A `BattleSetupData` on `GameData` |
| `battle` | back again | A context object (`BBEODPAENED`) with the reason and the battle result |

`battle` (level9) holds the battle managers but no map. `BattleManager` loads the scene named in `BattleSetupData.EnvironmentName` on top of it. For random battles that scene is `resource_skirmish`, and `EnvironmentGenerator` then builds the scenery and adds one of the `midground_*` scenes.

## Core services

### Finding other components

There is no dependency injection. Components ask `RefMan.GetBehaviour<T>()` or `RefMan.GetBehaviours(ref a, ref b, …)` in `Awake`. It can also create the component or keep it across scenes.

### The event bus

Systems talk through `GameEvents`, a publish and subscribe bus with 195 events, listed in [engine-events.md](engine-events.md).

- A listener subscribes in `Awake` and receives everything in `OnGameEvent(eventId, payload)`. The payload is an untyped object that each listener casts.
- Listeners run in order of their priority property (`NEOGNAPNDJA`, default 0). `CollisionResolutionAgent` uses -1 and `RecorderAgent` uses 1000.
- An exception in one listener is caught and logged, and the others still run.
- Do not call `Unsubscribe` while that event is being published. It throws. Use `DelayedUnsubscribe`.
- Event numbers: battle events start at 0, UI at 1000, campaign at 2000, selection and commands at 3000.

### Base classes

| Class | Gives you |
|---|---|
| `MonoBehaviourEx` | Cached transform, unique ID, logging that names the object, save hooks (`PrepareSaveData`, `OnLoad`, `OnResumeMission`) |
| `EventReceiverBehaviour` | The above, plus the bus. Unsubscribes itself when destroyed |
| `DataTableBase` | A list of records looked up by enum |
| `ObjectFactoryBase` | A list of prefabs looked up by enum, with `Create` |
| `PanelBase`, `InputContextBase` | See [engine-presentation.md](engine-presentation.md) |

### Random numbers

Battle rolls use `RandomEx`, a shared table of numbers with separate channels, not Unity's generator. In multiplayer the host sends the table to the clients once, just before the battle starts. Weapon code moves its index forward by exactly 5 every tick whether or not the weapon fires, so that both machines stay in step. **A mod that adds or removes a `RandomEx` call in the weapon tick breaks multiplayer sync.**

## Subsystem finder

| To change | Start at |
|---|---|
| Round length, tick order | `BlackLab.WEGO.BattleSimulation` |
| Battle phases, order rules | `BattleManager` |
| A ship | `ShipInfo` |
| Hit chance, damage | `WeaponInfo`, `ShipInfo`, `ArmourInfo` |
| Subsystem health and effects | `SubSystemBase` and its seven subclasses |
| Missiles and mines | `Missile`, `MissileManager`, `MissileDataTable` |
| Squadrons | `FighterSquadron`, `SquadronDataTable` |
| Ship statistics | `ShipDataTable`, in ten level files |
| Officer abilities | `DataTables`, `FleetCommander`. See [commanders.md](commanders.md) |
| Battle AI | `AIOverlord`, `AIBrainShip`, `BlackLab.AI` |
| Campaign turn and economy | `WarRoomManager`, `WarRoomDataTables` |
| Campaign story order | `CampaignManager`, `CampaignActionSet` |
| Mission objectives | `Scenario`, `ObjectivesAgent`, FlowCanvas graphs |
| Saves | `SaveAgent`, `BattleSaveAgent`, `CampaignState` |
| Bundles | `AssetBundleManager` |
| Screens and controls | `PanelBase` and `InputContextBase` subclasses |

## Native plugins

| File | Used for |
|---|---|
| `AVProVideo.dll`, `Audio360.dll` | Playing the campaign movies |
| `AVProMovieCapture.dll` | Recording video |
| `CSteamworks.dll`, `steam_api.dll` | Steam |
| `Galaxy.dll`, `GalaxyCSharpGlue.dll`, `GalaxyPeer.dll`, `GalaxyPeer64.dll` | GOG Galaxy sign-in, DLC, achievements |
| `InControlNative.dll`, `XInputInterface32.dll` | Controllers |
| `ConvexDecompositionDll.dll` | Collision mesh tool (`ConcaveCollider`) |
| `sqlite3.dll` | No call to it was found in the game code |
| `lua51.dll`, `lua5.1.dll` (game folder) | No call to them was found in the game code. They are not in `Plugins/` and may belong to the GOG installer |

## Reading the obfuscated code

The DLL was run through Beebyte Obfuscator.

- Renamed things have **11 letters from A to P**, such as `HMFMLKKCBDN`. The same original name gets the same new name everywhere, so one name can be a class, a property and a parameter.
- These stay readable: component class names, serialized fields, Unity messages, methods called from UI, enum values and log text.
- **Most methods are decoys.** The obfuscator adds copies of real methods that nothing calls. Of 74,305 methods, about 44,300 cannot be reached from any readable entry point. Reachable code is about 1.98 MB of the 5.03 MB.
- Decoys contain misleading text from unrelated classes. Check that a method is called before you trust a string in it.
- Obfuscated names are only valid for this exact build.

To rebuild a readable source tree:

1. Decompile the vanilla DLL with `ilspycmd -p`.
2. With Mono.Cecil, start from everything Unity or serialized data can call by name: Unity messages, readable public methods, overrides, interface methods, constructors. Follow calls from there. Whatever is never reached is a decoy.
3. Drop the decoys before decompiling. The result is about 3,200 files.

The scene and component lists come from the level files. In this build a `MonoBehaviour` record gives its script through the file's script table, which points at a `MonoScript` in `globalgamemanagers.assets`. The headers are enough, so the whole game scans in about two seconds.

## Coverage and gaps

**Covered:** every type in both game assemblies is in the class index, every enum and event is listed, and every scene is listed with its tables. The main systems were read in the code and are described in the pages above.

**Not covered:**

- `UnityPlayer.dll` and the other native DLLs were not reversed. Only how the game uses them is described.
- Many small UI widgets, visual effects and AI goals are only in the index, not described.
- The index places obfuscated types by who uses them. That is a guess, and 89 tiny types could not be placed.
- FlowCanvas mission graphs are stored as data. [mission-scripts.md](mission-scripts.md) describes them, and `deadlock missions script` prints one, but the graph of each mission was not written out.
- Values set in level files or prefabs are quoted only where a page says so. Defaults in code can be overridden there.
- Decoy detection cannot see calls made by reflection or from UI events with renamed targets, so a real method could be marked as a decoy.
- Nothing here was tested in a running game. It comes from reading code and data.
