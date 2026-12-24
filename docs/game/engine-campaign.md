# Engine: campaign

How the campaign layer works. Part of the [engine map](engine-map.md).

## The pieces

| Class | Role |
|---|---|
| `CampaignSelectionManager` | List of campaigns: DLC needed, war room type, starting fleets and resources, which rules are on |
| `CampaignState` | The whole saved campaign |
| `CampaignManager` | Runs the campaign's story script |
| `WarRoomManager` | Runs the turn |
| `WarRoomDataTables` | Balance values, in level5 and level85 |
| `BattleQueueGenerator` | Decides which battles happen this turn |
| `MissionGenerator` | Creates resource missions |
| `WarRoomCylonThreatManager` | Cylon threat, 0 to 100, with tiers that grant bonuses |
| `WarRoomRewardsAgent` | Mission rewards |

There are two war room scenes with the same managers: `war_room` (Daidalos) and `galactica_cic` (Galactica). **Tables exist in both, so campaign edits must be made in both.**

Campaigns switch rules on and off through flags on their settings, such as `UsesQuorum`, `UsesDaidalosBonus`, `UseCylonThreatLevel` and `AICanBuildFleets`.

## The story script

A campaign is a list of action sets (`CampaignActionSet`). Each action extends `CampaignActionBase`: add a story mission, wait for an event, play a movie, load a war room, change a flag, change the AI, finish the campaign and so on. `CampaignManager` runs them one at a time and moves on when an action says it is complete. The save stores the set ID and the action index, **so inserting or reordering actions can break existing saves**.

How the scripts are stored, and how to add a campaign: [custom-campaigns.md](custom-campaigns.md).

## A turn

`WarRoomManager` has the phases `Initialising`, `Planning`, `CommandExecution`, `GeneratingBattles` and `ResolveBattles` (enum `OEIEMJHJKGM`).

### Start of the turn

`WarRoomManager.GEADKOADLMP`, in order:

1. The round number goes up and AI cooldowns go down.
2. Each colony's hostile and fortified state is updated. Fortified needs a Colonial fleet with an officer there.
3. Alliances change. Each colony is steadfast, unstable, faltering or defected.
4. A new officer may appear. The chance grows with allied colonies.
5. Tylium income is added, by colony state.
6. Requisition points drain if the Articles of Colonization are off.
7. Population grows.
8. Fleet FTL cooldowns go down.
9. The first three ships in the build queue progress.
10. Resource missions appear.
11. Automatic repairs run.
12. `NewRoundStarted` is published.

Then the Cylon strategy AI (`AIBrainCylonStrategy`) builds fleets and orders moves, and the player plans.

### End of the turn

1. Fleets move.
2. `BattleQueueGenerator` builds the queue in this order: random encounters where both sides share a location, resource missions, story missions.
3. The player resolves each entry. The fleet, enemy and map go into a `BattleSetupData` and the `battle` scene loads.
4. When the battle ends, the campaign applies casualties, lasting damage, munitions and plating used, statistics, rewards and alliance changes. A beaten fleet retreats to a neighbouring location.

The game autosaves to slot 0.

## Enemy fleets

Resource missions come in groups by star system and difficulty. The enemy fleet is picked from `FleetCompositionData` and scaled to the player's fleet points. Separatist fleets are made by swapping Cylon ships through an equivalence table.

## Saved fleet data

`FleetGroup` is a fleet, `FleetShip` a ship and `CommanderData` an officer. A `FleetShip` stores the ship type, loadout, squadrons, stock counts, hull and armour damage, veterancy and statistics. Types are stored as enum numbers.

## Officers

An officer has XP, rank, specialisations and one fleet specialisation. Rank costs, bonus amounts and skills are in `DataTables` (level5, level9, level85). In battle, `FleetCommander` applies them:

- **Flagship bonuses** only count on the flagship and, for some, its fighters.
- **Fleet specialisation** strengthens one subsystem on every ship, by 1 to 5.

`BattleExperienceTracker` adds up officer XP: each destroyed enemy's `XP` value, 100 for completing a mission by default, and any reward bonus. More in [commanders.md](commanders.md) and [campaign-refit.md](campaign-refit.md).
