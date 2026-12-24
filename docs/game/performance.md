# Battle performance map

This first pass covers missile-heavy battles in Deadlock 1.5.113. It traces the managed assembly. The [timing harness](#timing-harness) collects runtime timings; none have been recorded yet.

| Stage | Engine path | Work to measure |
|---|---|---|
| Order scheduling | `BattleManager.CreateFireMissileCommand` → `RecalculateMissileCommandDelays` | Per-ship stagger, number of queued slots |
| Salvo execution | `BattleSimulation.COHDAGJGFBD` creates `MOJBPAOMBKP`; `Tick` decrements its delay and `HNJIGCHJDII` launches the next shot | Spawn count per tick, peak simultaneous missiles, modified Mk II cadence |
| Missile creation | `MissileManager.SpawnMissile` → `MissileFactory.Create` → `Missile.Initialise` | Factory time and launch event cost. Check reuse and reset semantics before proposing pooling |
| Simulation | `BattleSimulation.EMMIMKAJMCB` and `GCMKCOBCPPL` dispatch executors on the battle tick. `Missile.Tick` advances the mover, handles jamming and PCM, and records position | Tick time by guidance type, detector calls, recording cost |
| PCM interception | `PCMDetector.Detect` scans `MissileManager.AllDetectableProjectiles`, checks eligibility and team, then compares distance | Active detectors, candidates visited, scans that exit early |
| Flak | `FlakField.Tick` → `BGNPCICLNIB` calls `Physics.CapsuleCastAll` and processes hits for ships and detectable projectiles | Cast counts, returned hits, array allocations, hit processing time |
| Presentation | `Missile.Update` calls the mover and gates particle emission and snapshots by distance. `GOJBGAMNNLL` routes emission changes through `Recordable.SetParticleEmission` | Frame time, active trails, particle emission transitions, replay cost |

## Benchmark sequence

1. Repeat the same encounter with the same loadout, ship positions and camera. Include a light volley and a heavy Mk II volley. Keep native resolution and graphics settings fixed.
2. Measure time from committing orders to replay start separately from replay frame times. Capture median and 95th-percentile frame time and peak active missiles. `FPSManager` already reads the active missile count.
3. Measure aggregate spawn, missile tick, PCM and flak time by round. Include GC collection deltas and avoid logging per missile.
4. For each optimization, compare missiles launched and intercepted, ammo spent, damage, and replay playback against the control under the same inputs. Establish single-player behavior before testing multiplayer.

## Patch candidates

- **Replay or camera-dependent dips.** Use the existing particle emission path to build a reduced-effects option. Leave missile movement, collision, and position recording on their existing paths. Repeat the test at 2256 × 1504.
- **PCM-heavy simulation.** PCM is a confirmed repeated list scan. For D active detectors and P detectable projectiles, a tick can visit up to D × P candidates before early exits. If profiling warrants it, start with caching each detector’s invariant values per scan. A spatial index would also need to preserve candidate order, live eligibility checks and the positions visible at each detector’s point in the tick.
- **Flak-heavy simulation.** The verified flak path uses Unity physics casts. If allocations dominate, test a reusable non-allocating hit buffer with a complete-query fallback on saturation. Validate hit processing order, damage and RNG consumption.
- **Threading.** Snapshot plain coordinates on the main thread and batch pure calculations only after profiling proves sufficient work per batch. Unity object access, physics, RNG, events, damage and recording stay on the game thread. Compare the cost of snapshots and worker synchronization against the time saved.

The map identifies patch sites and likely costs. It does not establish which stage causes the reported dips.

## Timing harness

`dll_modules/CustomPerformanceLog.cs`, hooked in by `InjectPerformanceLog`. Switch it on with **DLL → Mechanics → Log battle
timings** or `dll mechanics --performance-log on`, install the rebuilt DLL and `StreamingAssets/deadlock-mechanics.txt`, and
restart the game. Each battle writes `deadlock-performance-<time>.csv` to Unity's `persistentDataPath`, the folder that holds
`output_log.txt`.

A row covers one phase of one round. `phase` is `Simulation` while `BattleSimulation`'s state (`DJJFHFPJHHE`) is not
`None`; otherwise it is `BattleManager`'s game phase (`Planning`, `CommandExecution`, `EndOfRound` and so on). The `Simulation`
row's `seconds` is the length of the simulation stage. `median_ms`, `p95_ms` and `max_ms` are frame times; the first two are
rounded up to 0.25 ms. `peak_missiles` is the largest `MissileManager.AllMissiles` count seen on a frame.

Each section has `_calls`, `_ms` (total) and `_max_ms` (slowest call):

| Section | Method |
|---|---|
| `sim_tick` | `BattleSimulation.EMMIMKAJMCB`, the whole battle tick |
| `ship_tick` | `ShipInfo.Tick` |
| `turret_tick` | `TurretBattery.Tick` |
| `missile_tick` | `Missile.Tick` and the `MultiSplitMissile` override |
| `pcm_detect` | `PCMDetector.Detect` |
| `flak_tick` | `FlakField.Tick` |
| `missile_spawn` | `MissileManager.SpawnMissile` |
| `missile_update` | `Missile.Update` and the `MultiSplitMissile` override (per frame) |
| `projectile_update` | `ProjectileManager.Update` (per frame) |
| `recorder_update` | `RecorderAgent.Update` (per frame) |
| `sim_orders` | `EMMIMKAJMCB` IL_0000–004f: the loop over the command dictionary's ships (`BOJEKNLLPLE`) |
| `sim_executors` | `EMMIMKAJMCB` IL_004f–0093: running executors in `PFGPPJDEAKC` (salvos `MOJBPAOMBKP`, moves, collision resolution), removed when `Complete` |
| `sim_late_executors` | `EMMIMKAJMCB` IL_017b–0219: the `NABFPFMBIPL` executor list, then completed ships taken out of the ship list |
| `sim_tick_event` | `EMMIMKAJMCB` IL_0219–0231: `GameEvents.Publish` of the tick event (0x1f) to every subscriber |
| `sim_tick_end` | `EMMIMKAJMCB` IL_0266–end: `OCPGIFNFIDF`, the end-of-tick call |

The five `sim_*` parts and the turret and ship loops between them (sections `turret_tick` and `ship_tick`) make up
`sim_tick`. The parts are found by IL offset in the 1.5.113 method; the build stops if the method differs.

Memory columns, read once per row: `private_mb` and `virtual_mb` (the process, from `System.Diagnostics.Process`),
`unity_reserved_mb` and `mono_reserved_mb` (`Profiler.GetTotalReservedMemoryLong` and `GetMonoHeapSizeLong`),
`game_objects` and `ship_objects` (`Resources.FindObjectsOfTypeAll` of `GameObject` and `ShipInfo`, inactive and dead
ones included). A value the runtime does not report is -1. `BSG.exe` is a 32-bit process (large-address-aware), so a
`virtual_mb` near 4096 means the address space is nearly used up. The object counts allocate one array per row.

- Times are inclusive and sections nest, so do not add them up. `pcm_detect` called from `Missile.Tick` is also counted in
  `missile_tick`, and tick sections are counted in `sim_tick`.
- Only the main thread's C# is measured. Frame time that no section explains is rendering, physics steps, UI, vsync or unhooked
  code.
- A frame cap or vsync hides spare time. Turn them off before comparing frame times.
- The clock reads add a small cost per call, so compare logged runs with logged runs.
- `BattleSimulation.Update` runs at most one tick per frame, so a low frame rate can also stretch the simulation stage.

## Executable and engine runtime

Checked on the GOG 1.5.113 install.

- `BSG.exe` is the stock Unity launcher stub. It is 646 KB, 32-bit (PE32, i386), and imports only `UnityMain` from `UnityPlayer.dll`. The engine, render thread and job system are in `UnityPlayer.dll`, and the game logic is in `BSG_Data/Managed/Assembly-CSharp.dll`. Replacing the EXE by itself does not change threading or performance.
- The engine is Unity **2018.4.3f1** (`8a9509a5aff9`), 32-bit. Scripts run on Mono (`MonoBleedingEdge`, `scripting-runtime-version=latest`), not IL2CPP.
- The EXE already has the Large Address Aware flag (characteristics `0x122`), so a 4 GB patch has nothing to add.
- `BSG_Data/boot.config` has `gfx-enable-native-gfx-jobs=` with an empty value. No `gfx-enable-gfx-jobs` line is present.
- Every native plugin in `BSG_Data/Plugins` is 32-bit except `GalaxyPeer64.dll`. Moving to a 64-bit player would need 64-bit builds of AVPro (Video and MovieCapture), Audio360, CSteamworks, ConvexDecompositionDll, Galaxy/GalaxyCSharpGlue, InControlNative, the XInput interface and sqlite3, plus a 64-bit `UnityPlayer.dll` and `MonoBleedingEdge` from 2018.4.3f1.

## Findings from a 20-ship skirmish (2026-12-20)

One Mercury Mk II against 13 Modern Basestars, 3 Argos and a Cratus at 2256 × 1504 on the Radeon 780M. The game closed
without a message or crash report in round 19, while about 500 raiders died to flak in two rounds.

- **Unit count drives the simulation.** `BattleSimulation.StartSimulation` rebuilds the ship list each round from
  `FindObjectsOfType(ShipInfo)`, keeping living ships (`<>c.DHJHBLEDNDD`: `IsAlive`, and squadrons whose
  `FighterSquadron.Status` is not 1), sorted by name. Each fighter is a `ShipInfo`. About 950 live units gave
  113–118k `ShipInfo.Tick` calls per round and 0.8–4.7 s of ship ticks per 12-second round. A ship that dies
  mid-round stays in the list and returns at once (`ShipInfo.Tick` IL_0007, `ShipState != 3`). `ShipInfo.Complete` is
  never set, so ships leave the list only at the next round.
- **`StartSimulation` also calls `FindObjectsOfType(TurretBattery)`** with LINQ every round. With about 636,000 loaded
  objects this fits the 114–147 ms single-frame spike at each round start.
- **Wrecks stay loaded.** `BattleManager.IPIHAAHNIPP` handles each dead ship: it removes it from the battle list
  (`EJHIGEMJMID`) and its fleet's list, and adds its GameObject to `JICDLAJMLMK`. That list is cleared only in
  `Awake`/`OnDestroy`, and only `GetHulksForFaction` reads it, for `ObjectivesAgent.KHNFPGMCMLI` (mission objectives
  that check Colonial wrecks by ship type or ship ID). Destroying dead fighters is not safe as it stands: replays move
  objects by UID with no null check (`ReplayAgent.LCICNMDJDAB` → `UniqueId.ABIPAPNCNLI(uid).transform`), so a replay of
  a round in which a destroyed unit appears would throw.
- **Replay memory.** Each live ship records a `MotionReplayEvent` per tick (`Recordable.StorePosition` →
  `RecorderAgent.RecordPosition`, pooled by `AEPEOPLFIAC.GDFJJMNKDIM`). Late rounds wrote 20–24 MB to
  `ReplayStorageTemp/r*.replay`. `RecorderAgent.maxPreloadedRounds` (4 by default, `unloadPreviousRounds` on) sets how
  many rounds stay in memory. `UnloadRoundsIfOverMaximum` unloads the oldest round once it is saved to disk; `UnloadRound`
  never unloads rounds 0 and 1 or the latest round, and returns the round's events to the pool. The DLL page's
  **Replay rounds kept in memory** option (`replay_preloaded_rounds`, default 2) sets the limit.
- **Mono heap.** `heap_mb` rose every round, from 300 MB at battle start to 891 MB, and Mono's collector never returns
  heap to the system.
- **Unexplained hitches.** Single battle ticks of 1.2–1.5 s in rounds 5–8, 10 and 13 were outside every timed section
  (slowest ship, turret, missile, PCM, flak and spawn calls ≤ 4.7 ms, no GC). The `sim_*` sections above locate them.
- **Rendering.** Planning frames took about 30 ms with only 60–85 ms of measured script time per phase, so the rest
  was drawing on the integrated GPU.
