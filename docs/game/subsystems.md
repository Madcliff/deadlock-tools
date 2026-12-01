# Subsystems and crew stats

How Battlestar Galactica: Deadlock turns subsystem health and crew veterancy into ship stats, and how the
toolkit's **subsystem crew modifiers** add to them. Findings from the original `Assembly-CSharp.dll`
(`Assembly-CSharp.dll.old`, IL read with `ikdasm`). Edited with `deadlock_tools/subsystem_modifiers.py`.
The DLL side is `dll_modules/CustomSubsystemModifiers.cs`.

## Subsystem components

Each ship prefab has one GameObject holding the subsystem MonoBehaviours. All of them derive from `SubSystemBase`
(itself an `EventReceiverBehaviour`). On the Colonial Mercury that GameObject is a child of the one holding
`ShipInfo`.

| Class | Display name | Stat group |
|---|---|---|
| `FireControl` | Fire Control | 0–2 |
| `Engineering` | Engineering | 100–103 |
| `Armory` | Armoury | 200–204 |
| `CIC` | CIC | 300–302 |
| `Hangar` | Hangar | 400–401 |
| `BlackLab.BSG.Navigation` | Navigation | 500–502 |
| `TechLab` | Tech Bay | 600–607 |

`RepairCrew` is not a subsystem (it extends `MonoBehaviourEx`).

### Health to effect

A subsystem setting such as `FireControl.TurretRangeRange` is a `FloatRange {Min, Max}` in percent. Stock getters
evaluate it on the subsystem's health through a helper class (`KFGFMNDEPHL`, built from the subsystem's `Health`):

```
effect = value * FloatRange.Evaluate(health.HealthPC) / 100
FloatRange.Evaluate(t) = Min + (Max - Min) * t      // unclamped
```

So `Min` applies at 0 health and `Max` at full health. `SubSystemBase.get_HealthPC` returns the boosted health
fraction, so it can be above 1 while a boost is active. Its property is named `JFGBMFEOOCJ` in the obfuscated
metadata, which is the name C# code compiled against the DLL has to use.

## Commander fleet specialisations

`FleetCommander.ApplyFleetGroupSpecialisation` looks up each ship's subsystem by
`CommanderData.FleetSpecialisation`, then applies `FleetSpecialisationRank` through
`SubSystemBase.IncreaseStrength`. Each point adds one to current and maximum subsystem health.
`Health.get_HealthPC` still divides by the starting maximum. That gives a larger change in effectiveness
on ships with lower starting subsystem health. Captain skills and crew veterancy use their own bonus paths.

Vanilla clamps the fleet specialisation rank to 1–5. The commander ability-level patch raises the upper
bound to 30 in the battle clamp and the corresponding skill tree. The installed GOG DLL and work-tree DLL
were both checked for the 30-point clamp. This is the commander bonus limit. The engine's absolute
limit for a ship's base subsystem health has not been established.

### Cross-Training

Cross-Training is a fleet-wide Captain ability with one target subsystem and a share of the officer's
effective Fleet Strength. A CIC officer with 11 Fleet Strength and 50% Engineering Cross-Training adds
`floor(11 × 0.5) = 5` Strength to Engineering on every ship in the fleet that has it. The original CIC
bonus still applies. The strongest learned variant for each secondary subsystem wins. If the target
matches the officer's primary specialisation, that variant adds no extra Strength.

The skill IDs use `5020 + 100 × subsystem + slot` (slots 0–9). The share is stored in
`CommanderSpecialisationBonusAmount`. The DLL applies and clears a separate strength effect on the
native fleet-specialisation paths and uses the same rank cap as the primary boost. The target's
effective health feeds the ordinary subsystem formulas, including any effects of posture.

## Mercury Mk II subsystem balance

The Mercury Mk II previously had 250 CIC health and 200 on each other subsystem. Its staged bundle
(`work/BSG_Data/StreamingAssets/colonialmercurymk2`) now matches the Mercury Mk I's subsystem health.
The comparison below uses the installed Jupiter bundles and the Mercury Mk I values, which agree in
the vanilla reference, GOG install, and work tree.

| Ship | CIC health | Other subsystem health, each | Engineering reduction at full health, before bonuses |
|---|---:|---:|---:|
| Jupiter Mk I | 25 | 20 | 25% |
| Jupiter Mk II | 25 | 20 | 28% |
| Mercury Mk I | 25 | 20 | 30% |
| Mercury Mk II, staged | 25 | 20 | 80% |

Only the Mk II's subsystem health was matched. Its Engineering damage-reduction range remains 0–80%.
The staged change was verified by reading back the bundle and has not been battle-tested.

### Effective health and formulas

Use `h = max(0, (H − damage + Strength + other health boosts) / H)`, where `H` is the
starting subsystem health. At full health and neutral posture, without other boosts, `+5 Strength`
gives `h = 1.25` on a 20-health subsystem and `h = 1.20` on the 25-health CIC. The table gives the
Mk II's health-dependent part of each calculation, before other modifiers, offline checks, or
rounding in the consuming code. Percentages are percentages of the corresponding base stat except
where the effect itself is a percentage, as with damage reduction.

| Subsystem | Mk II health-dependent calculation | Full health, +0 → +5 Strength |
|---|---|---|
| Engineering | Damage reduction `80h%`. Hull repair `100h%`, subsystem repair `(20 + 80h)%`, squadron repair `175h%`. | Reduction 80% → 100%. Repair multipliers 100% → 125%, 100% → 120%, and 175% → 218.75%. |
| CIC | Posture contribution `ceil(4h)`. Cylon processing uses `15h` per subsystem and `10h` base overclock with the corresponding module. | Posture contribution 4 → 5 before Leadership. At full health, +1 already gives 5. |
| Navigation | Pitch and yaw `100h%`. Maximum movement distance `(10 + 90h)%`. | Pitch and yaw 100% → 125%. Distance 100% → 122.5%. |
| Hangar | Raw launch delay `7 − 4h` seconds. Squadron evade stat `80h`. | Delay 3 → 2 seconds. Evade 80 → 100. |
| Armoury | Marine armour `40h`. Marine and boarding strength `(10 + 90h)%`. Flak damage `(20 + 80h)%`. Munition resupply `(25 + 75h)%`. | Marine armour 40 → 50. Strength 100% → 122.5%. Flak 100% → 120%. Resupply 100% → 118.75%. |
| Tech Bay | DRADIS range, firewall regeneration, and mini-jump range `(10 + 90h)%`. Stealth recharge `0.5 + 1.5h`. Stealth drain `0.5 + 7.5 × 5^(-h)`. The Mk II has mini-jump scaling enabled and hacking-strength scaling disabled. | Range and firewall 100% → 122.5%. If stealth is fitted, recharge 2 → 2.375 and drain 2 → about 1.50. |
| Fire Control | Turret range `(20 + 80h)%`, turret accuracy `(20 + 90h)%`, and missile salvo scaling `(20 + 180h)%` before integer conversion. | A hypothetical +5 gives range 100% → 120%, accuracy 110% → 132.5%, and salvo scaling 200% → 245%. Stock officers have no Fire Control specialisation. |

`Engineering.GetDamageReduction` computes the remaining damage and floors it at zero. At full health
and neutral posture, each Strength point adds four percentage points of reduction on this Mk II.
At +5, damage that uses this calculation reaches zero. Extra Strength preserves that reduction as
Engineering takes damage and continues to improve its repair rates. Damage routed through other
calculations can behave differently.

`Posture.get_RangeLimit` adds Leadership to the health-derived CIC contribution. A Strength point
changes the underlying health fraction, and another posture step appears when the rounded
contribution increases. `CIC.get_PostureEffect` uses `CeilToInt` and returns zero while offline.
The calculated posture limit governs the available settings. The ship gains the effects of a more
extreme posture when the player selects it.

## Crew stats (`FEDNAJLFKEF`)

Crew veterancy bonuses come from `ShipDataTable.GetCrewVeterancyBonus(ShipInfo ship, FEDNAJLFKEF stat,
BattleManager battle)`. It returns the `BonusAmount` of the ship's current veterancy rank for that stat, or 0 when
the ship is null, crew veterancy is off (`BattleManager.CrewVeterancyEnabled`), the ship type has no veterancy
table, or the rank has no effect for the stat. The amount is not a multiplier. The game applies it in one of two
ways:

- `CalculateCrewVeterancyPercentageBonus(ship, stat, battle, value)` returns `value * (1 + bonus)`, or `value`
  when the bonus is exactly 0.
- `CalculateCrewVeterancyFixedBonus(ship, stat, battle, value)` returns `value + bonus`, or `value` when it is 0.

`SubSystemBase.INJINIKABHG(stat)` returns `GetCrewVeterancyBonus(...)`, or 1 when the table or ship is null. It is
used only by `get_SubsystemEffectInfoList` (the subsystem tooltip rows). The 14 `INJINIKABHG` call sites are
3 tooltip getters (`Armory` 202, `FireControl` 1, `Hangar` 401) and 11 obfuscator decoy copies of them, which
are never called and pass junk stat values (0xa5, -29, 0x89, ...). Patching `INJINIKABHG` would therefore change
tooltips only. The toolkit hooks `GetCrewVeterancyBonus` instead, since every consumer goes through it.

The enum has 28 values (the editor's `CREW_MODIFIER_FIELDS` lists the first 25). The table shows every stat and
the gameplay code that reads it in this build. **Setup** means the value is read once (Start, spawn, mission
resume or a subsystem event) and cached. **Live** means it is read each time it is used.

| Stat | Name | Read by | Mode | When |
|---|---|---|---|---|
| 0 | Turret range | — | — | — |
| 1 | Turret accuracy | `WeaponInfo` setup (`Start`, `OnLoad`) | fixed | setup |
| 2 | Munition salvo size | `FireControl.GetMunitionReload` (from `FireMissileAction`) | percent | live |
| 100 | Damage reduction | `Engineering` (`Start`, `OnGameEvent`) | percent of 1 | setup |
| 101 | Subsystem repair | — | — | — |
| 102 | Squadron repair | `Engineering.GetSquadronRepairRate` (from `RepairCrew.DoFighterRepairs`) | percent | live |
| 103 | Hull regeneration | — | — | — |
| 200 | Marine armour | — | — | — |
| 201 | Marine strength | `ShipInfo.SetCommander` on `MaxCombatantStrength` (at spawn) | fixed | setup |
| 202 | Flak damage | `FlakField.Start` / `OnResumeMission` | percent of 1 | setup |
| 203 | Flak range | — | — | — |
| 204 | Boarding strength | — | — | — |
| 300 | Posture effect | — | — | — |
| 301 | Processing power | — | — | — |
| 302 | System overclock | — | — | — |
| 400 | Squadron launch | — | — | — |
| 401 | Squadron evade | `ShipInfo` `Start` / `OnResumeMission`, read from the squadron's **mothership** | fixed | setup |
| 500 | Pitch control | — | — | — |
| 501 | Yaw control | `Navigation` (`Start`, `OnGameEvent`) | percent of 1 | setup |
| 502 | Maximum distance | `Navigation` (`Start`, `OnGameEvent`) | percent of 1 | setup |
| 600 | DRADIS range | — | — | — |
| 601 | Firewall regeneration | — | — | — |
| 602 | Hacking strength | — | — | — |
| 603 | Micro-FTL range | — | — | — |
| 604 | Munition resupply rate | — | — | — |
| 605 | Firewall strength | `Firewall` (`Start`, `OnResumeMission`) | fixed | setup |
| 606 | Stealth drain rate | — | — | — |
| 607 | Stealth recharge rate | — | — | — |

"—" means no stock code reads the stat. A bonus on it has no effect unless one of this toolkit's custom modules
reads it through its crew-modifier selector. `CustomArmourRepairModule`, `CustomDroneResupplyModule`,
`CustomSquadronReplacementModule` and `CustomMagazineCapacityModule` all call
`CalculateCrewVeterancyPercentageBonus` with their configured `modifierField`. Other decoy sites (`Engineering`
112, `FlakField` 0x93/0x72, `Navigation` 0xb5 and the `ShipDataTable.PLKAIEIFNJK` wrapper) use values outside the
enum and are never reached.

## Subsystem crew modifiers

`CustomSubsystemModifiers` is a MonoBehaviour on the GameObject that holds `ShipInfo`. Its four serialized vectors
are parallel arrays, one entry per index:

| Field | Type | Meaning |
|---|---|---|
| `stats` | `int[]` | target `FEDNAJLFKEF` value |
| `sources` | `int[]` | source subsystem: 0 Fire Control, 1 Engineering, 2 Armoury, 3 CIC, 4 Hangar, 5 Navigation, 6 Tech Bay |
| `bonusMin` | `float[]` | bonus at 0 source health |
| `bonusMax` | `float[]` | bonus at full source health |

The merge script (`InjectSubsystemModifierHooks` in `scripts/merge_custom_modules.cs`) rewrites each of the six
returns of `GetCrewVeterancyBonus` to `return CustomSubsystemModifiers.Apply(ship, stat, result)`. `Apply` returns
`result` unchanged when the ship is null or has no component. Otherwise it adds
`bonusMin + (bonusMax - bonusMin) * source.HealthPC` for every entry whose stat matches, which is the stock
`FloatRange.Evaluate` on the source subsystem's health. The source is found once per ship with
`GetComponentsInChildren<SubSystemBase>(true)`. Ships without the component behave exactly as stock.

The bonus uses the same unit as a veterancy rank's `BonusAmount`. For percent stats, 0.25 is +25%. For fixed
stats it is an absolute amount added to the value. Because the hook is inside `GetCrewVeterancyBonus`:

- The bonus applies even when crew veterancy is off or the ship has no rank effect for the stat, since the
  callers apply any non-zero result. It adds to any veterancy bonus the ship already has.
- Tooltips built with `INJINIKABHG` show it too.
- For **setup** stats the bonus is taken at the source's health when the game reads it (normally full health, so
  `bonusMax`). Later damage changes only the **live** stats.
- Squadron evade (401) is read with the squadron's mothership, so an entry on a carrier affects its squadrons.

Edit them with `weapons --subsystem-modifier STAT:SOURCE:MIN:MAX` (repeatable, replaces the list) or
`--clear-subsystem-modifiers`, or in the GUI's **Subsystem crew modifiers** card on the Ships tab (saved by Save ship,
which also rebuilds the custom-module DLL when a bundle carries the component).

The Colonial Mercury Mk II round trip (add, edit, remove, re-add) is covered by `tests/test_subsystem_modifiers.py`.
The patched DLL has been built and checked in IL, but it has not been tested in game yet.

## Which subsystem drives each module

Passive modules read one subsystem setting through the same health evaluation (`value * Range.Evaluate(HealthPC) / 100`):

| Module | Per tick | Stock driver |
|---|---|---|
| `RegenerativeHullResinModule` (Hull Resin) | `RepairHull(hullPerTick * Engineering.HullRepairRateRange.Evaluate(health) / 100)` while hull is below maximum | Engineering `HullRepairRateRange` (the same range also drives the repair crew's hull repair) |
| `MunitionFactoryModule` | work `Armory.MunitionResupplyRange.Evaluate(health) / 100` | Armoury `MunitionResupplyRange` |
| Custom armour repair / drone resupply / squadron replacement / magazine capacity | base value × crew-veterancy weighting | none |

Read from the vanilla DLL: `RegenerativeHullResinModule.DJMKBDNFBGM` (the tick `OnGameEvent` calls) calls
`Engineering.GetHullRepairRate(hullPerTick)`; `MunitionFactoryModule.DJMKBDNFBGM` calls `Armory.GetMunitionResupplyRate()`.
The other copies of those methods are obfuscator decoys that call renamed getters and never run. Crew veterancy's
"HullRegen" stat (103) is read by neither, so its rank bonuses have no effect on Hull Resin in the stock game.

## Module subsystems

Use **Ships → Custom ship modules → Module subsystems** to add a link. Select the ability stat,
its source subsystem, and the percentage at zero and full effective health. Add more rows to
combine multiple subsystems for the same stat. Posture and commander Strength affect the result
through the source subsystem's effective health.

`CustomModuleSubsystems` lives on the same GameObject as `ShipInfo`. The existing four serialized
arrays store the ability stat code (`modules`), source subsystem (`sources`), and the two endpoints
(`rateMin` and `rateMax`). Codes 0–5 retain their original meanings.

```
factor % = max(0, sum(rateMin + (rateMax - rateMin) * source.HealthPC))
```

Most linked stats multiply their normal value by the factor divided by 100. Hull Resin uses
`hullPerTick × factor / 100` in place of the native Engineering factor. Munition Factory uses
`factor / 100` in place of the native Armoury factor. With no link, a stat uses its normal value.
Integer stats round to the nearest whole number. A linked Relay Orders jump takes at least one
round and a linked Turnaround Repair Bay repair fraction stays within 0–1.

| Codes | Ability stats |
|---|---|
| 0–5 | Hull Resin repair, Munition Factory output, custom armour repair, drone resupply, squadron replacement, magazine capacity |
| 6–11 | Instant Plating amount, EMP Pulse radius and subsystem damage, Targeted EMP targeting range, blast radius and subsystem damage |
| 12–17 | Vortex Crush targeting range, pull radius, pull per tick and collapse damage, hull and armour drone repair amounts |
| 18–22 | Jamming range, Deploy Plating rate and range, Micro-FTL horizontal and vertical range |
| 23–26 | Stealth recharge, Predictive Augury maximum uses, Relay Orders jump delay, Turnaround Repair Bay repair fraction |
| 27–32 | Coordinated Reload cooldown reduction, Machine Learning Matrix evade per hit, RSpam range, Targeted Resupply range, Technical Support subsystem boost, Marine Reinforcement marines per Raptor |

The custom ability scripts scale values at use. Native abilities are hooked at the corresponding
read sites. A range indicator drawn by the game at creation can still show the value from that
time, and a stockpile initialized from a scaled maximum (such as Augury uses) is not refilled by
later posture changes. Save ship rebuilds the custom DLL along with the edited bundle.

The CLI uses `weapons --module-subsystem STAT:SOURCE:MIN:MAX` and
`--clear-module-subsystems`. Stat and source accept a code or a label. For example,
`--module-subsystem "Jamming range:Tech Bay:50:100"` applies 50–100% of base jamming range.

### Posture Discipline

Posture Discipline is a fleet-wide Captain ability. Distinct learned variants add their
configured reductions up to 100%. A negative posture adjustment is multiplied by
`1 - min(1, total reduction)`, so a −8 penalty becomes −6 with one 25% skill and zero
with four 25% skills. Positive adjustments and zero pass through at face value.
The DLL reads the current fleet commander and applies the reduction on calls from
`Posture` to `SubSystemBase.ApplyCommand`, including the subsystem cost of thruster boost.
Other callers of `ApplyCommand` keep their native behavior. The effect uses skill IDs
5720–5729 and the standard commander specialisation bonus table.

The stored CIC `PostureEffectRange` is 0–4 on Jupiter Mk I, Jupiter Mk II, and Mercury Mk I. The Mercury Mk II previously stored 0–16. Its staged bundle now stores 0–4. This is the CIC contribution before commander Leadership.
