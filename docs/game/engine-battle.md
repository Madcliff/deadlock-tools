# Engine: battle

How a battle runs, from loading to the result. Part of the [engine map](engine-map.md).

Obfuscated names are given where they are needed to find the code. They are valid for GOG 1.5.113 only.

## Phases

`BattleManager` moves through the phases of enum `FDOCIGJBFCE`. The method that advances them is `HLCBGEKPGBG`.

| Phase | What happens |
|---|---|
| `Initialising` | Map loads, fleets are read from `BattleSetupData` |
| `Positioning` | Skirmish and multiplayer: the player places ships |
| `Spawning`, `FTLIn` | Ships are created and jump in, one per second |
| `PrePlanning` | Round begins, AI thinks |
| `Planning` | Player gives orders |
| `Syncing` | Multiplayer only: orders are exchanged |
| `CommandExecution` | The 12-second simulation |
| `PostWave` | Survival only: a wave has ended |
| `GameOver` | Results are built, `BattleComplete` is published |

The enum also has `EndOfRound`, which no code uses.

Before each change the mission result is checked. If it is no longer in progress and no dialogue is waiting, the battle goes to `GameOver`.

Fleet IDs: the player's fleets use their own ID, -1 is Cylon, -2 is Sagittaron separatist, -3 is neutral.

## The simulation

`BattleSimulation` runs **10 ticks per second for 12 seconds, so 120 ticks per round**. Each tick (`EMMIMKAJMCB`) does this in order:

1. Each ship starts its next waiting order. One order per ship per tick.
2. Running orders advance.
3. Turret batteries.
4. Ships, sorted by name.
5. Secondary executors.
6. Objects marked for removal are removed.
7. `Tick` is published. Most other systems do their work here: fog of war, stealth, boarding, hazards, missiles.

Between ticks, objects are interpolated for display.

### What a ship does each tick

`ShipInfo.Tick`: squadron, movement, position record for replay, repair crew, firewall, jammer. If the focus target is gone or stealthed, the ship falls back to automatic fire.

## Orders

An order is a `BattleCommandInfo`: a command, priority, ship, target and a few generic values. The command is enum `IIBHFHBJGFE`, listed in [engine-enums.md](engine-enums.md).

- Orders are sorted by priority, then by unique ID.
- `BOJEKNLLPLE` turns an order into an executor. Most run at once (`ELAGPMCJBLA`). Missile salvos (`MOJBPAOMBKP`) and fighter launches (`IOGALIEMFMI`) run over several ticks.
- Posture and power changes are applied by `BattleManager` before the round starts, not by the dispatcher.
- `RamEnemy`, `FireCountermeasures`, `FireWeapon` and `FTL` are in the enum, but the dispatcher has no case for them.
- A stealthed ship refuses `FireMissiles`, `LaunchFighters`, `Flak` and `TargetEnemy`.

### When a missile order is allowed

`BattleManager.CreateFireMissileCommand` needs all of these:

- Fire control is online, and the slot has no order yet and is not cooling down.
- A guided munition's target is visible, identified, not stealthed and not a squadron.
- No area effect blocks it (`CannotUseTargetMunitions`, `EnemiesCannotTargetMunitions`).

## Ships

A `ShipInfo` is one ship. A squadron is also a `ShipInfo`: an invisible **proxy** that owns the fighters. Many ability parts are separate components on the ship prefab, such as `HackModule`, `Jammer`, `StealthModule`, `MiniJumpAgent` and `RetreatAgent`. A ship has the ability if its prefab has the component.

### Subsystems

Seven, each tied to one quadrant: Armory, CIC, Engineering, FireControl, Hangar, TechLab, Navigation. `SubSystemBase` turns current health into effect strength through ranges set on the prefab. See [subsystems.md](subsystems.md).

- A subsystem is offline when it is destroyed **or being repaired**.
- `Posture` moves power between subsystems. The default range is ±6, raised by officer rank and leadership. Boost takes 12 from the others.
- `RepairCrew` only repairs the subsystem the player picks. General repair is not implemented.

### Movement

`ShipPath` works out every point of the round's path in advance. `ShipMovementAgent` steps along it one point per tick. Navigation sets the pitch, yaw and distance limits. Collisions are found by `CollisionAgent` and resolved by `CollisionResolutionAgent`, which applies damage and a bounce.

### Tactical jump and retreat

- `MiniJumpAgent` is the tactical jump. Its delay, length, range and cooldown are set on the prefab. Missile orders are delayed to match.
- `RetreatAgent` is the FTL retreat. It takes 2 rounds for size classes below 3, and 3 rounds otherwise, then a further delay in ticks. It costs tylium in the campaign and is not available in multiplayer.

### Stealth

`StealthModule` drains a battery (100 by default) while active and recharges it while not. The TechLab sets both rates. It ends when the battery is empty or the TechLab goes offline, then has a cooldown of 1 turn by default.

## Weapons and damage

### Hit chance

For turrets (`WeaponInfo`, with formulas in `IHGOLBGHBFL`):

```
chance = accuracy + (target size class - weapon size class) x 10 + range penalty
range penalty = -10 for each range band exceeded
hit when RandomEx(0..100) <= chance
```

Accuracy is then changed by fire control, crew veterancy, officer, focus fire, munition, painted target, jamming and area effects. An unidentified target gives -30. Squadrons get a second roll to evade.

A weapon fires at the focus target if there is one, otherwise at the nearest valid target in its arc, using its capital or squadron preference. It checks line of sight. Turrets do not fire through a quadrant with active flak. After a kill, retargeting takes 2 seconds under focus fire and 1 second under automatic fire.

### Direct fire

`ShipInfo.IIGBJPCNFKJ`:

1. Engineering's damage reduction is applied.
2. The armour of the quadrant that was hit absorbs what it can. Extra plating goes first.
3. The rest damages the hull.
4. **Half of the hull damage is also dealt to the subsystem in that quadrant.**

Quadrant order in all arrays: 0 left (port), 1 right (starboard), 2 front, 3 rear, 4 top, 5 bottom.

### Missiles

Missiles carry separate armour, hull and subsystem values (`MissileDamage`).

- Hull damage is the smaller of the armour damage left over and the missile's hull value. **A missile that does not break through the armour does no hull damage.**
- The subsystem takes half of the hull damage plus the missile's own subsystem value.
- Some missiles spread subsystem damage, or irradiate the ship, which slows repairs.

This is for ships. Other destructible objects simply add the hull value.

## Missiles, mines and flak

`MissileManager` creates and tracks missiles. A `Missile` is itself destructible. Its guidance is enum `GABEGKFIKFI`: `Target`, `MultiTarget`, `Unguided`, `PCM` or `AreaOfEffect`. Each has its own mover component. A detonator component decides what happens at the end, such as damage, EMP, homing, virus, spawner or area effect.

Missiles end by reaching their range, colliding, or entering an area that destroys munitions, such as chaff or flak. More in [munitions.md](munitions.md) and [flak.md](flak.md).

## Squadrons

`FighterSquadron` holds the state: launching, launched, recalled, destroyed, boarded. Health is pooled on the proxy, and fighters are lost as it falls past thresholds. More in [squadrons.md](squadrons.md) and [launch-bays.md](launch-bays.md).

## Sensors

`FogOfWarAgent` runs every tick. It compares flat distances (x and z, height ignored) with each ship's DRADIS range. **Once a team has identified a ship, it stays identified for the rest of the battle.** It supports 4 teams.

## Hacking and boarding

- **Hacking:** `HackModule` works each tick while its TechLab is online and the target is in range (1500 in code). The target's `Firewall` (100 by default) must fall first, and it recovers through the TechLab.
- **Boarding:** `BoardingCombatAgent` resolves a fight every 30 ticks. Armory strength protects the marines. Cylon boarders destroy subsystems from the Hangar onward and reach the CIC only after four others. A dead CIC loses the ship. Colonial boarders weaken accuracy, repairs and processing.

## Environment

`EnvironmentGenerator` builds random maps from a seed: skybox, asteroid density, dust clouds and weighted hazards. Hazards such as nebulas, ECM fields, debris and chaff are areas that carry `DestructableAreaOfEffect` entries. Each entry has an effect type (enum `KEKIDKDCFGP`), who it applies to, and a value.

## AI

`AIOverlord` runs once per round for each computer team, when `StartTeamUpdates` is published. In multiplayer it does not run by itself. `BattleManager` calls it for the Cylon side in co-op.

1. It builds a heat map of the field.
2. Each ship's brain (`AIBrainShip` or a subclass) scores its possible goals. The highest positive score wins.
3. Goals turn into orders.
4. Team objectives are added, such as scouting and satellites.
5. Paths are adjusted to avoid collisions.

Evaluators extend `BlackLab.AI.FPABHKLLBJI` and goals extend `BlackLab.AI.DKEBFOCNOAL`.

| Evaluator | Goal it scores |
|---|---|
| `HOHOFFICPPC` | Destroy a target |
| `LMBABDHLDHB` | Hack |
| `CEPFNCIMOAC` | Support or defend an ally |
| `FHCBDGABKGF` | Repair |
| `AIJDEFKFINI` | Bomb |
| `CONAPGOELEL` | Disarm |
| `KPEJMHGCMJO` | Paint a target |
| `GEKOMJBNENB` | Board |
| `ILFIBFEKPJD` | Deploy chaff |

The destroy score uses distance, size and damage already dealt. Support ships score 100 times lower.

## Missions

Each mission scene has one `Scenario`: enemies and the round they appear, neutral ships, voice bundle, conversations, sun and planets. `ObjectivesAgent` runs two systems side by side:

- **Objective list**, the older system: a chain of `MissionObjective` records with success, failure and concurrent links and round limits.
- **FlowCanvas graph**, used by the later DLC missions: nodes that wait for events and call actions. See [mission-scripts.md](mission-scripts.md). [engine-scenes.md](engine-scenes.md) shows which missions have one.

Some missions add a script that extends `StoryMissionBase`. How dialogue and the objective list work in detail, and what the editor changes: [mission-story.md](mission-story.md).

## Replay

`RecorderAgent` turns bus events into replay events, round by round, and keeps 4 rounds loaded by default. `ReplayRoundStorageAgent` writes the rest to storage. `ReplayAgent` plays the last round or the full battle by moving the recorded objects. It does not run the simulation again. Replay looks objects up by ID, so destroyed units stay in memory as hidden objects. See [performance.md](performance.md).

## End of battle

`OJCBKBKBCIP` builds the result: outcome, casualties, fighters lost, munitions and plating used, lasting damage, ship statistics and ships that retreated. The campaign applies it. See [engine-campaign.md](engine-campaign.md).
