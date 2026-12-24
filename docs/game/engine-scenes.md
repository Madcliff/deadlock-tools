# Engine scenes

<!-- Generated from globalgamemanagers and the level files of the GOG 1.5.113 build. See engine-map.md for the method. -->

The game has 123 scenes. Scene *N* in the build list is the file `BSG_Data/levelN`, with its shared assets in `sharedassetsN.assets`. The list comes from `BuildSettings` in `globalgamemanagers`.

## Where each table and manager lives

A table that sits in several scenes is **a separate copy in each**. An edit to one copy only shows up in that scene, so change all of them together.

| Component | Copies | Level files |
|---|---:|---|
| `ShipDataTable` | 10 | level0 (_startup), level1 (user_engagement), level3 (main_menu), level5 (war_room), level6 (multiplayer_setup), level7 (skirmish_setup), level8 (survival_setup), level9 (battle), level85 (galactica_cic), level97 (main_menu_02) |
| `SquadronDataTable` | 6 | level5 (war_room), level6 (multiplayer_setup), level7 (skirmish_setup), level8 (survival_setup), level9 (battle), level85 (galactica_cic) |
| `MissileDataTable` | 6 | level5 (war_room), level6 (multiplayer_setup), level7 (skirmish_setup), level8 (survival_setup), level9 (battle), level85 (galactica_cic) |
| `WeaponDataTable` | 6 | level5 (war_room), level6 (multiplayer_setup), level7 (skirmish_setup), level8 (survival_setup), level9 (battle), level85 (galactica_cic) |
| `DataTables` | 3 | level5 (war_room), level9 (battle), level85 (galactica_cic) |
| `WarRoomDataTables` | 2 | level5 (war_room), level85 (galactica_cic) |
| `MPDataTables` | 4 | level6 (multiplayer_setup), level7 (skirmish_setup), level8 (survival_setup), level9 (battle) |
| `SkirmishDataTables` | 4 | level6 (multiplayer_setup), level7 (skirmish_setup), level8 (survival_setup), level9 (battle) |
| `SurvivalDataTables` | 2 | level8 (survival_setup), level9 (battle) |
| `CodexDataTables` | 2 | level5 (war_room), level85 (galactica_cic) |
| `FleetCompositionData` | 5 | level5 (war_room), level6 (multiplayer_setup), level7 (skirmish_setup), level8 (survival_setup), level85 (galactica_cic) |
| `ReinforcementFleetData` | 1 | level9 (battle) |
| `CampaignSelectionManager` | 5 | level3 (main_menu), level5 (war_room), level9 (battle), level85 (galactica_cic), level97 (main_menu_02) |
| `CampaignManager` | 5 | level3 (main_menu), level5 (war_room), level9 (battle), level85 (galactica_cic), level97 (main_menu_02) |
| `MissionGenerator` | 2 | level5 (war_room), level85 (galactica_cic) |
| `ShipFactory` | 5 | level5 (war_room), level9 (battle), level29 (story_mission_10), level43 (quorum_mission_5), level85 (galactica_cic) |
| `SquadronFactory` | 1 | level9 (battle) |
| `MissileFactory` | 1 | level9 (battle) |
| `WeaponFactory` | 3 | level5 (war_room), level9 (battle), level85 (galactica_cic) |
| `DeployableObjectFactory` | 6 | level5 (war_room), level6 (multiplayer_setup), level7 (skirmish_setup), level8 (survival_setup), level9 (battle), level85 (galactica_cic) |
| `PropFactory` | 1 | level9 (battle) |
| `FXFactory` | 1 | level9 (battle) |
| `SkyboxFactory` | 1 | level34 (resource_skirmish) |
| `ShipImageDataTable` | 6 | level5 (war_room), level6 (multiplayer_setup), level7 (skirmish_setup), level8 (survival_setup), level9 (battle), level85 (galactica_cic) |
| `MissileImageDataTable` | 6 | level5 (war_room), level6 (multiplayer_setup), level7 (skirmish_setup), level8 (survival_setup), level9 (battle), level85 (galactica_cic) |
| `CommanderFaceGenerator` | 6 | level5 (war_room), level6 (multiplayer_setup), level7 (skirmish_setup), level8 (survival_setup), level9 (battle), level85 (galactica_cic) |
| `GameData` | 17 | level0 (_startup), level3 (main_menu), level4 (intro), level6 (multiplayer_setup), level7 (skirmish_setup), level8 (survival_setup), level10 (outro), level70 (intro_dlc4), level82 (outro_dlc4), level83 (recap_dlc5), level84 (intro_dlc5), level96 (outro_dlc5), level97 (main_menu_02), level101 (intro_dlc6), level112 (outro_dlc6), level113 (intro_dlc7), level122 (outro_dlc7) |
| `DRMManager` | 2 | level0 (_startup), level9 (battle) |
| `KeyManager` | 8 | level3 (main_menu), level5 (war_room), level6 (multiplayer_setup), level7 (skirmish_setup), level8 (survival_setup), level9 (battle), level85 (galactica_cic), level97 (main_menu_02) |
| `BattleSaveAgent` | 1 | level9 (battle) |
| `SaveAgent` | 4 | level3 (main_menu), level5 (war_room), level85 (galactica_cic), level97 (main_menu_02) |
| `TutorialManager` | 3 | level5 (war_room), level9 (battle), level85 (galactica_cic) |

## All scenes

**Components** counts the script components in the scene. **Mission logic** is what drives the mission: a `StoryMissionBase` script, a FlowCanvas graph (`FlowScriptController`), or a bug-fix script.

| Level | Scene | Kind | Objects | Components | Mission logic |
|---:|---|---|---:|---:|---|
| 0 | `_startup` | boot | 72 | 31 |  |
| 1 | `user_engagement` | boot | 441 | 170 |  |
| 2 | `loading_screen` | boot | 7 | 1 |  |
| 3 | `main_menu` | menu | 7196 | 3234 |  |
| 4 | `intro` | movie player | 126 | 42 |  |
| 5 | `war_room` | campaign map | 14969 | 6249 |  |
| 6 | `multiplayer_setup` | setup screen | 8845 | 3604 |  |
| 7 | `skirmish_setup` | setup screen | 5088 | 2020 |  |
| 8 | `survival_setup` | setup screen | 4708 | 1880 |  |
| 9 | `battle` | battle core | 16504 | 6875 |  |
| 10 | `outro` | movie player | 126 | 42 |  |
| 11 | `pp_switch_fix` | test | 10 | 2 |  |
| 12 | `skirmish1_sp` | skirmish map | 7877 | 1708 |  |
| 13 | `skirmish2_sp` | skirmish map | 6323 | 759 |  |
| 14 | `skirmish3_sp` | skirmish map | 17685 | 3370 |  |
| 15 | `skirmish4_sp` | skirmish map | 6760 | 1341 |  |
| 16 | `skirmish1_sp_preview` | map preview | 5587 | 140 |  |
| 17 | `skirmish2_sp_preview` | map preview | 4953 | 16 |  |
| 18 | `skirmish3_sp_preview` | map preview | 12099 | 31 |  |
| 19 | `skirmish4_sp_preview` | map preview | 5860 | 45 |  |
| 20 | `story_mission_1` | story mission | 11338 | 903 | `StoryMission1` |
| 21 | `story_mission_2` | story mission | 4667 | 963 | `SpawnBuildBayShip` |
| 22 | `story_mission_3` | story mission | 4977 | 1004 | `StoryMission3` |
| 23 | `story_mission_4` | story mission | 6648 | 901 |  |
| 24 | `story_mission_5` | story mission | 13669 | 1471 | `StoryMission5` |
| 25 | `story_mission_6` | story mission | 6591 | 1451 | `StoryMission6` |
| 26 | `story_mission_7` | story mission | 6915 | 1607 |  |
| 27 | `story_mission_8` | story mission | 6313 | 1406 | `StoryMission8` |
| 28 | `story_mission_9` | story mission | 8486 | 1645 |  |
| 29 | `story_mission_10` | story mission | 7654 | 1592 | `StoryMission10` |
| 30 | `story_mission_11` | story mission | 8438 | 1994 | `StoryMission11` |
| 31 | `story_mission_12` | story mission | 5824 | 1212 | `StoryMission12` |
| 32 | `story_mission_13` | story mission | 4622 | 1031 |  |
| 33 | `story_mission_14` | story mission | 5652 | 1263 | `StoryMission14` |
| 34 | `resource_skirmish` | random battle map | 530 | 105 |  |
| 35 | `midground_none` | background layer | 9 | 1 |  |
| 36 | `midground_low` | background layer | 362 | 1 |  |
| 37 | `midground_medium` | background layer | 895 | 1 |  |
| 38 | `midground_high` | background layer | 4131 | 1 |  |
| 39 | `quorum_mission_1` | story mission | 14913 | 3199 |  |
| 40 | `quorum_mission_2` | story mission | 11702 | 2932 |  |
| 41 | `quorum_mission_3` | story mission | 10311 | 2352 | `QuorumMission3` |
| 42 | `quorum_mission_4` | story mission | 11723 | 2754 |  |
| 43 | `quorum_mission_5` | story mission | 9078 | 2161 | `QuorumMission5` |
| 44 | `quorum_mission_6` | story mission | 7725 | 1595 |  |
| 45 | `quorum_mission_7` | story mission | 15216 | 3770 |  |
| 46 | `quorum_mission_8` | story mission | 8477 | 1907 | `QuorumMission8` |
| 47 | `auto_win` | test | 16 | 1 |  |
| 48 | `skirmish5_sp` | skirmish map | 4621 | 981 |  |
| 49 | `skirmish6_sp` | skirmish map | 7887 | 1887 |  |
| 50 | `skirmish7_sp` | skirmish map | 15840 | 2247 |  |
| 51 | `skirmish8_sp` | skirmish map | 5325 | 915 |  |
| 52 | `skirmish9_sp` | skirmish map | 23047 | 6649 |  |
| 53 | `skirmish10_sp` | skirmish map | 12982 | 2715 |  |
| 54 | `skirmish11_sp` | skirmish map | 7598 | 1123 |  |
| 55 | `skirmish12_sp` | skirmish map | 6642 | 1494 |  |
| 56 | `skirmish14_sp` | skirmish map | 10819 | 1975 |  |
| 57 | `skirmish15_sp` | skirmish map | 8220 | 1691 |  |
| 58 | `skirmish16_sp` | skirmish map | 8999 | 2025 |  |
| 59 | `skirmish5_sp_preview` | map preview | 4364 | 219 |  |
| 60 | `skirmish6_sp_preview` | map preview | 6048 | 130 |  |
| 61 | `skirmish7_sp_preview` | map preview | 12809 | 101 |  |
| 62 | `skirmish8_sp_preview` | map preview | 4643 | 17 |  |
| 63 | `skirmish9_sp_preview` | map preview | 14292 | 15 |  |
| 64 | `skirmish10_sp_preview` | map preview | 9312 | 274 |  |
| 65 | `skirmish11_sp_preview` | map preview | 5906 | 18 |  |
| 66 | `skirmish12_sp_preview` | map preview | 4849 | 64 |  |
| 67 | `skirmish14_sp_preview` | map preview | 7979 | 58 |  |
| 68 | `skirmish15_sp_preview` | map preview | 6501 | 485 |  |
| 69 | `skirmish16_sp_preview` | map preview | 6007 | 59 |  |
| 70 | `intro_dlc4` | movie player | 127 | 42 |  |
| 71 | `dlc4_mission_1` | story mission | 6916 | 1641 | `SpawnBuildBayShip` |
| 72 | `dlc4_mission_2` | story mission | 9144 | 2051 | `SetShipName`, `AddFleetGroupAtEndOfMission` |
| 73 | `dlc4_mission_3` | story mission | 7914 | 1660 |  |
| 74 | `dlc4_mission_4` | story mission | 8097 | 1820 |  |
| 75 | `dlc4_mission_5` | story mission | 10536 | 2168 | `AddFleetGroupAtEndOfMission`, graph |
| 76 | `dlc4_mission_6` | story mission | 7988 | 1777 | `PatrolRoute` |
| 77 | `dlc4_mission_7` | story mission | 14906 | 2385 | graph |
| 78 | `dlc4_mission_8` | story mission | 8194 | 1795 | graph |
| 79 | `dlc4_mission_9` | story mission | 10019 | 1982 | graph |
| 80 | `dlc4_mission_10` | story mission | 11308 | 2541 | `DLC4M10DefendTargetFix`, graph |
| 81 | `dlc4_mission_11` | story mission | 11157 | 2657 | graph |
| 82 | `outro_dlc4` | movie player | 127 | 42 |  |
| 83 | `recap_dlc5` | movie player | 124 | 41 |  |
| 84 | `intro_dlc5` | movie player | 124 | 41 |  |
| 85 | `galactica_cic` | campaign map | 17497 | 5821 |  |
| 86 | `dlc5_mission_01` | story mission | 7168 | 1709 | graph |
| 87 | `dlc5_mission_02` | story mission | 7532 | 1668 | graph |
| 88 | `dlc5_mission_03` | story mission | 6061 | 1094 | graph |
| 89 | `dlc5_mission_04` | story mission | 7452 | 1496 | graph |
| 90 | `dlc5_mission_05` | story mission | 9625 | 2189 | graph |
| 91 | `dlc5_mission_06` | story mission | 11321 | 2594 | graph |
| 92 | `dlc5_mission_07` | story mission | 7344 | 1601 | graph |
| 93 | `dlc5_mission_08` | story mission | 12394 | 2872 | graph |
| 94 | `dlc5_mission_09` | story mission | 9643 | 2082 | graph |
| 95 | `dlc5_mission_10` | story mission | 11844 | 2676 | graph |
| 96 | `outro_dlc5` | movie player | 127 | 42 |  |
| 97 | `main_menu_02` | menu | 14015 | 3548 |  |
| 98 | `tutorial_1` | tutorial | 11349 | 908 | `StoryMission1`, tutorial sequence |
| 99 | `tutorial_2` | tutorial | 949 | 229 | `SpawnBuildBayShip`, tutorial sequence |
| 100 | `tutorial_3` | tutorial | 4693 | 911 | tutorial sequence |
| 101 | `intro_dlc6` | movie player | 124 | 41 |  |
| 102 | `dlc6_mission_01` | story mission | 7512 | 1649 | graph |
| 103 | `dlc6_mission_02` | story mission | 7840 | 1740 | graph |
| 104 | `dlc6_mission_03` | story mission | 13934 | 3069 | `SetShipName`, graph |
| 105 | `dlc6_mission_04` | story mission | 6940 | 1384 | `PatrolRoute`, graph |
| 106 | `dlc6_mission_05` | story mission | 12021 | 2800 | `SetShipName`, graph |
| 107 | `dlc6_mission_06` | story mission | 6015 | 1264 | `SetShipName`, graph |
| 108 | `dlc6_mission_07` | story mission | 11143 | 2565 | graph |
| 109 | `dlc6_mission_08` | story mission | 10459 | 2288 | graph |
| 110 | `dlc6_mission_09` | story mission | 9753 | 2186 | `DLC6M9Fix`, graph |
| 111 | `dlc6_mission_10` | story mission | 9426 | 2196 | graph |
| 112 | `outro_dlc6` | movie player | 127 | 42 |  |
| 113 | `intro_dlc7` | movie player | 124 | 41 |  |
| 114 | `dlc7_mission_01` | story mission | 5260 | 1276 | graph |
| 115 | `dlc7_mission_02` | story mission | 8139 | 1586 | graph |
| 116 | `dlc7_mission_03` | story mission | 11291 | 2611 | `SetShipName`, graph |
| 117 | `dlc7_mission_04` | story mission | 11957 | 2644 | graph |
| 118 | `dlc7_mission_05` | story mission | 9536 | 2282 | graph |
| 119 | `dlc7_mission_06` | story mission | 13186 | 2986 | graph |
| 120 | `dlc7_mission_07` | story mission | 11933 | 2730 | graph |
| 121 | `dlc7_mission_08` | story mission | 10700 | 2211 | `SetShipName`, graph |
| 122 | `outro_dlc7` | movie player | 127 | 42 |  |

Every mission scene also has a `Scenario` component, which can carry a legacy objective list. Missions with an empty last column have no mission script or graph in the scene.

## Largest shared-asset files

These hold prefabs, meshes, materials and sounds that the scenes refer to.

| File | Objects | Components on prefabs |
|---|---:|---:|
| `sharedassets9.assets` (battle) | 39219 | 9970 |
| `sharedassets5.assets` (war_room) | 5207 | 939 |
| `sharedassets6.assets` (multiplayer_setup) | 508 | 28 |
| `sharedassets3.assets` (main_menu) | 483 | 15 |
| `sharedassets34.assets` (resource_skirmish) | 304 | 76 |
| `sharedassets85.assets` (galactica_cic) | 264 | 12 |
| `sharedassets93.assets` (dlc5_mission_08) | 162 | 77 |
| `sharedassets108.assets` (dlc6_mission_07) | 162 | 51 |
