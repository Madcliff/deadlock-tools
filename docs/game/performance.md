# Battle performance map

This first pass covers missile-heavy battles in Deadlock 1.5.113. It traces the managed assembly. No runtime timings have been collected.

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
