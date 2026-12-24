# Engine: multiplayer, skirmish and survival

Part of the [engine map](engine-map.md).

## Multiplayer

Multiplayer uses Photon Unity Networking. `NetworkedGameManager` is created at start-up and lives for the whole session. Its phases are connected, matching, configuring and battling.

Just before the battle starts, the host sends its random number table (`RPC_SendRandomNumbers`).

**The host is in charge.** Both sides run the simulation, but only the host applies damage, collisions and boarding. It then sends the results.

### A round

1. Each player's orders go to the host (`RPC_SendBattleCommandList`).
2. The host sends the combined list to everyone (`RPC_ProcessBattleCommandList`).
3. Both sides simulate. The client starts 2 seconds later.
4. During the round, the host sends corrections through the sync managers.

| Sync manager | Sends |
|---|---|
| `NetworkedShipSyncManager` | Damage, repairs, plating, bounces, full resyncs, end of game |
| `NetworkedMissileSyncManager` | Launches, detonations, redirects, damage |
| `NetworkedSquadronSimulationSyncManager` | Squadron state |
| `NetworkedDestructableSyncManager` | Other objects |
| `NetworkedControllableSatelliteSyncManager` | Satellite capture |

### What this means for mods

- Both players need the same DLL, tables and bundles. No check for modified game files turned up in a search of the game code. The online services were not tested.
- Extra `RandomEx` calls put the two sides out of step. See [random numbers](engine-map.md#random-numbers).
- New state that changes the result has to be sent by the host.

### Accounts

Accounts, statistics, ranks and achievements go through the Slitherine service (`BlackLab.SlitherinePBEM`), with separate platform classes for Slitherine and Steam. Ranks and fleet point options are in `MPDataTables`.

## Skirmish

`skirmish_setup` builds a `BattleSetupData` from two fleets, a map and an objective. `SkirmishDataTables` lists the maps and sets the ship limit, which is 10 in code. Each map has a `_preview` scene for the menu. More in [skirmish.md](skirmish.md).

## Survival

A run of battles in a row with one fleet. `SurvivalModeTracker` holds the run and `SurvivalModeState` is its save.

1. `SurvivalMapGenerator` prepares a choice of maps for each wave, plus a fixed final map. `SurvivalMapEffectsGenerator` adds modifiers.
2. `StartNextWave` fills a `BattleSetupData` and loads `battle`.
3. When a wave is beaten the battle enters `PostWave`, and the player can repair, rearm, evacuate and choose the next map.
4. `SurvivalReinforcementAgent` offers new ships.
5. The final score (`SurvivalFinalScoreWidget`) is:

```
(tylium kept + hull points left + kill score)
  x fleet point difficulty x jumps made x (1 - civilian loss)
  x mission complete bonus (only if the run is won, 4 in code)
  x difficulty multiplier
```

Costs for survival are separate fields in the tables, such as `SurvivalCostPerMunition` and `SurvivalCostPerFighter`.
