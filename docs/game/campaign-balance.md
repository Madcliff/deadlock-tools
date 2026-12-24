# Campaign balance and battle rules

Edited with Game balance → Campaign balance / Battle rules, or `shipdb setcampaignbalance` / `setbattlerules`
(`balance.py`). `shipdb campaignbalance` and `shipdb battlerules` list every key with its value.

| Table | Level files | Holds |
|---|---|---|
| `WarRoomDataTables` | level5, level85 | the strategic map |
| `DataTables` | level5, level9, level85 | rules shared by battles, skirmish and survival |

The copies hold the same numbers, and an edit goes into all of them.

## Strategic map

- **Colony tylium**: income per turn by alliance status. A fortified colony always gives its Steadfast amount. The hostile
  penalty is subtracted, and the total never drops below 0.
- **Alliance**: points run from `MinimumAlliance` 0 to `MaximumAlliance` 20. When a colony that is already Unstable or
  Faltering loses points, the other colonies of its star system and its partner colonies lose
  `ColonySystemAndPartneredLoss` as well.
- **Repair costs**: a campaign uses either the four location prices or the price per difficulty
  (`CalculateRepairCostByDifficultyLevel` in its campaign settings), so changing one set has no effect in campaigns
  that use the other.
- **New officers**: chance = base + allied colonies × (1 − base) / 12. The stock base is 0.4.
- **Trade-ins**: tylium, requisition points and Cylon threat per ship `SizeClass`.

## Battles

- **FTL cooldown**: turns by difficulty for `SizeClass` 2, 3 and 4 (`Clamp(size - 2, 0, 2)`, so size 1 uses the first).
- **TicksBetweenMissileCommands**: when a ship has two missile orders, the second waits for the first salvo plus this
  many ticks, unless its own launch delay is already longer. Stock 10; a turn has 120 ticks.
- **ColonialBoardingPenalty**: turret accuracy, subsystem repair rate and processing power of a boarded Cylon ship.
- **TacticalJumpExclusionRadius** (stock 300) and the survival repair costs.

These values feed the battle simulation, so both players of a multiplayer game need the same ones. The jamming penalty
in the same table is edited under Squadrons → Jamming effects.
