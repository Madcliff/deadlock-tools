# Engine class index

<!-- Generated from the vanilla GOG 1.5.113 Assembly-CSharp.dll. See engine-map.md for the method. -->

Every top-level type in the game code, grouped by subsystem. Start with [engine-map.md](engine-map.md).

- **IL** is the size of the reachable code in bytes, nested types included. It leaves out the obfuscator's decoy methods.
- **Scenes** are where the component is placed. A component with no scene listed sits on a prefab in an asset bundle, is created in code, or is not a component at all.
- Groups come from class names, base classes and callers. Obfuscated names (11 letters, A to P) were grouped by who uses them, so treat their group as a good guess.
- Events are the ones named directly in the code. See [engine-events.md](engine-events.md).

| Group | Types | IL bytes |
|---|---:|---:|
| AI | 66 | 63,027 |
| Achievements | 23 | 8,168 |
| Audio | 45 | 25,950 |
| Battle: core | 113 | 158,658 |
| Battle: hazards and environment | 54 | 25,365 |
| Battle: missiles and mines | 54 | 33,937 |
| Battle: movement and collision | 14 | 10,900 |
| Battle: ship systems | 104 | 97,333 |
| Battle: simulation | 16 | 12,371 |
| Battle: squadrons and fighters | 22 | 32,038 |
| Battle: weapons | 23 | 18,886 |
| Camera and cinematics | 57 | 27,565 |
| Campaign | 202 | 149,220 |
| Campaign: script actions | 24 | 7,929 |
| Data tables and factories | 41 | 6,681 |
| Debug and test | 62 | 30,276 |
| Foundation | 102 | 23,429 |
| Input | 69 | 43,715 |
| Multiplayer | 64 | 61,980 |
| Multiplayer: Slitherine service | 14 | 2,836 |
| Platform, DLC and boot | 21 | 5,774 |
| Replay | 52 | 35,542 |
| Saves and files | 42 | 24,628 |
| Skirmish | 11 | 6,378 |
| Story missions and objectives | 106 | 55,498 |
| Survival | 51 | 35,523 |
| Tutorial | 11 | 12,559 |
| Twitch | 9 | 2,861 |
| UI | 312 | 251,100 |
| UI: battle | 53 | 59,982 |
| UI: framework | 23 | 14,219 |
| Visual effects | 62 | 47,045 |
| Unplaced obfuscated types | 89 | 1,337 |
| Library | 755 | 405,715 |
| Library: FlowCanvas/NodeCanvas visual scripting | 567 | 178,420 |

## AI

| Type | IL | Notes |
|---|---:|---|
| `ALPAFKMMOBK` | 23110 | AI helper functions; 3 nested |
| `AIOverlord` | 9350 | team-level battle AI; in battle; listens to ScenarioStarting, AssetDestroyed, ShipChangedTeams, ShipAppeared +4; publishes AIOverlordFinished; 5 nested |
| `CDPKEPDGCKH` | 5460 | used by CylonAIGoalsAdvisorySuggestion, AIBrain; extends `DKEBFOCNOAL`; 4 nested |
| `GCHBEOFIKLK` | 2508 | used by AIBrain; extends `DKEBFOCNOAL` |
| `ABKNHADCADC` | 1705 | used by AIBrain; extends `DKEBFOCNOAL` |
| `BL.AI.FPEIECAOJAL` | 1553 | used by NavTest; 1 nested |
| `AIBrainCylonFighter` | 1094 | extends `AIBrainCylon`; in prefabs in shared assets; listens to ShipBoarded; 1 nested |
| `HOHOFFICPPC` | 1044 | used by AIBrain, AIOverlord, AIBrainCylonFighter; extends `FPABHKLLBJI` |
| `KEPPNENJKIN` | 1042 | used by AIBrain; extends `DKEBFOCNOAL` |
| `CEPFNCIMOAC` | 898 | used by AIBrain, AIBrainCylon, AIBrainColonial; extends `FPABHKLLBJI` |
| `AIBrainCylon` | 874 | extends `AIBrainShip`; in 63 scenes |
| `AIBrainColonialFighter` | 869 | extends `AIBrainColonial`; in prefabs in shared assets |
| `AIJDEFKFINI` | 844 | used by AIBrain, AIBrainCylonFighter; extends `FPABHKLLBJI` |
| `FLOHJODILDI` | 839 | used by AIBrain; extends `DKEBFOCNOAL` |
| `LMBABDHLDHB` | 768 | used by AIBrain, AIBrainCylon, AIBrainCylonFighter; extends `FPABHKLLBJI` |
| `AIBrainShip` | 713 | extends `AIBrain`; listens to ShipAppeared |
| `AIBrain` | 635 |  |
| `KPEJMHGCMJO` | 619 | used by AIBrain, AIBrainColonialFighter; extends `FPABHKLLBJI` |
| `AIDebugLocationSphere` | 554 | in prefabs in shared assets; 1 nested |
| `GJFFELPAHBH` | 526 | used by AIBrain; extends `DKEBFOCNOAL` |
| `GEKOMJBNENB` | 493 | used by AIBrain, AIBrainColonialFighter, AIBrainCylonFighter; extends `FPABHKLLBJI` |
| `LBJPBMGHBLD` | 485 | used by AIBrain; extends `DKEBFOCNOAL` |
| `MPIJPFIKDJL` | 457 | used by AIBrain, AIBrainSeparatist, AIBrainCylon; extends `FPABHKLLBJI` |
| `AAJMBLCFNHE` | 417 | used by AIBrain, AIBrainColonialFighter; extends `FPABHKLLBJI` |
| `LKAPHGIGBAL` | 399 | used by AIBrain; extends `DKEBFOCNOAL` |
| `GAEBEDBGEDB` | 387 | used by AIBrain; extends `DKEBFOCNOAL` |
| `AIBrainColonial` | 384 | extends `AIBrainShip`; in 24 scenes |
| `AIBrainSeparatist` | 384 | extends `AIBrainShip`; in story_mission_7, story_mission_8, quorum_mission_5, quorum_mission_7, quorum_mission_8 |
| `FHCBDGABKGF` | 358 | used by AIBrain, StoryMission5, AIBrainSeparatist; extends `FPABHKLLBJI` |
| `CONAPGOELEL` | 323 | used by AIBrain, AIBrainColonialFighter, AIBrainCylonFighter; extends `FPABHKLLBJI` |
| `LCMPBPCOICA` | 276 | used by AIBrain; extends `DKEBFOCNOAL` |
| `IMCBBJNIKBP` | 275 | used by AIBrain; extends `DKEBFOCNOAL` |
| `AIWorkingMessageDisplay` | 268 | in battle; publishes UIChanged |
| `CPBHAMIOFNL` | 268 | used by AIBrainCylonFighter, AIBrain; extends `DKEBFOCNOAL` |
| `KOBOHNMLMAG` | 248 | used by AIBrain; extends `DKEBFOCNOAL` |
| `HKCMIGMEFAI` | 230 | used by AIBrain, AIBrainColonialFighter, AIBrainCylonFighter; extends `FPABHKLLBJI` |
| `BL.AI.DKEBFOCNOAL` | 219 | AI goal base |
| `LFNDGAPHCEH` | 219 | used by AIBrain, StoryMission5; extends `FPABHKLLBJI` |
| `ILFIBFEKPJD` | 201 | used by AIBrain, AIBrainColonialFighter; extends `FPABHKLLBJI` |
| `PNKGGOFBBJJ` | 174 | used by AIBrain; extends `DKEBFOCNOAL` |
| `AIOverloadDebug` | 159 | in battle; 1 nested |
| `OCJDFELAAOL` | 146 | used by AIBrain, StoryMission5; extends `FPABHKLLBJI` |
| `BAIGDIFKIIN` | 142 | used by AIBrain, AIBrainCylonFighter; extends `DKEBFOCNOAL` |
| `AEHINGNGCLM` | 138 | used by AIBrain; extends `DKEBFOCNOAL` |
| `AJKGDNJEJHP` | 133 | used by AIBrain; extends `DKEBFOCNOAL` |
| `DEJKEHHPKCJ` | 131 | used by AIBrain, AIBrainCylonFighter; extends `DKEBFOCNOAL` |
| `JJAGLEGKGHA` | 113 | used by AIBrain, AIBrainCylonFighter; extends `DKEBFOCNOAL` |
| `FJJNCIPDOEC` | 110 | used by AIBrain, AIBrainCylonFighter; extends `HOHOFFICPPC` |
| `EHIDGLFFFFM` | 105 | used by AIBrain; extends `DKEBFOCNOAL` |
| `AIBrainCylonStrategy` | 88 | Cylon campaign AI; extends `AIBrain`; in war_room, galactica_cic |
| `JDIAGDHDAKN` | 79 | used by AIBrain; extends `DKEBFOCNOAL` |
| `JNFKDHBLLDI` | 78 | used by AIBrain, AIBrainCylonStrategy; extends `FPABHKLLBJI` |
| `BL.AI.FPABHKLLBJI` | 40 | AI goal evaluator base |
| `AIOverlordTacticInfo` | 32 |  |
| `AIBrainDoNothing` | 31 | extends `AIBrainShip`; in prefabs in shared assets |
| `AIDebugMessageWidget` | 17 | in battle |
| `AIDebugPanel` | 15 | extends `PanelBase`; in battle |
| `APBIDGHLHFL` |  | enum: None, Dispersion, Suppression, Hostility, Blockade, Confusion |
| `BL.AI.IOFHFAJABNH` |  | enum: Inactive, Active, Completed, Failed |
| `BL.AI.LEJPCPOFMMM` |  | struct |
| `BL.AI.OIHIBJIOBNN` |  | struct |
| `HOBKJKCJPBM` |  | enum: Rise, Dive |
| `LIJOGFMFCBB` |  | used by AIOverlord, CollisionResolutionAgent; struct |
| `MMAFEEBLFHM` |  | used by AIDebugMessageWidget; struct |
| `OEHOOHDBMHH` |  | enum: Normal, HammerAndAnvil, Pincer |
| `PKEGMKGAAGJ` |  | used by CoordinatedReloadModule |

## Achievements

| Type | IL | Notes |
|---|---:|---|
| `BL.Achievements.Platforms.EDIOFBLIBLB` | 1473 | used by AchievementManager; 1 nested |
| `BL.Achievements.AchievementManager` | 1373 | in 8 scenes; 2 nested |
| `BL.Achievements.Platforms.MFFFHDNOLDO` | 992 | used by AchievementManager |
| `BL.Achievements.UnlockAllBlueprintsAchievement` | 830 | extends `AchievementBase`; in 8 scenes |
| `BL.Achievements.Platforms.JEIEDJMIEGD` | 815 |  |
| `BL.Achievements.AchievementBase` | 460 |  |
| `AchievementUnlockedPanel` | 408 | extends `PanelBase`; in war_room, battle, galactica_cic; 1 nested |
| `BL.Achievements.DestroyEnemyShipsAchievement` | 226 | extends `AchievementProgressBase`; in 8 scenes |
| `BL.Achievements.AchievementProgressBase` | 196 | extends `AchievementBase` |
| `BL.Achievements.BoardAchievement` | 194 | extends `BattleAchievementBase`; in 8 scenes |
| `BL.Achievements.FortifyColoniesAchievement` | 191 | extends `AchievementBase`; in 8 scenes |
| `BL.Achievements.UnlockBlueprintAchievement` | 179 | extends `AchievementBase`; in 8 scenes |
| `BL.Achievements.HackAchievement` | 136 | extends `BattleAchievementBase`; in 8 scenes |
| `BL.Achievements.CommandCreatedAchievement` | 131 | extends `BattleAchievementBase`; in 8 scenes |
| `BL.Achievements.DefeatAllSkirmishFleetsAchievement` | 124 | extends `BattleAchievementBase` |
| `BL.Achievements.WinBattleAchievement` | 121 | extends `BattleAchievementBase`; in 8 scenes |
| `BL.Achievements.StoryAchievement` | 104 | extends `AchievementBase`; in 8 scenes |
| `BL.Achievements.BattleAchievementBase` | 88 | extends `AchievementBase` |
| `BL.Achievements.CompleteCampaignAchievement` | 65 | extends `AchievementBase`; in 8 scenes |
| `BL.Achievements.Platforms.MLGMPJOCKHP` | 62 | extends `IUserStatsAndAchievementsRetrieveListener`; 2 nested |
| `BL.Achievements.AIKPAICGKCK` |  | used by AchievementManager |
| `BL.Achievements.DHDPJHABAOC` |  | used by AchievementManager; extends `MulticastDelegate` |
| `BL.Achievements.JBNLMBICBDJ` |  | enum: Trigger, Progress |

## Audio

| Type | IL | Notes |
|---|---:|---|
| `MusicTrackUnlockManager` | 5226 | extends `Singleton<MusicTrackUnlockManager>`; in main_menu, battle, main_menu_02; listens to MissionResuming, BattleInitialised, LoadingSaveGame; publishes MusicTrackChanged; 7 nested |
| `BattleBarkAgent` | 4675 | extends `BarkAgent`; in battle; listens to ScenarioStarting, ShipDamaged, AssetDestroyed, ShipPostureConfirmed +12; 1 nested |
| `FleetChatterAgent` | 4235 | in battle; listens to StartSimulation, Tick, IdentificationStatusChanged; 1 nested |
| `BarkAgent` | 2170 | 2 nested |
| `BattleMusicManager` | 1603 | extends `MusicManagerBase`; in battle; 4 nested |
| `FleetChatterAudioSource` | 1024 | in battle; 2 nested |
| `AudioDistortionManager` | 692 | in battle |
| `JukeboxTrackSelectionWidget` | 636 | in 7 scenes; listens to ChangeUILanguage, MusicTrackChanged; 1 nested |
| `MusicManagerBase` | 619 | 2 nested |
| `RandomAudioSelector` | 596 | in story_mission_12, dlc4_mission_2, dlc6_mission_03, dlc7_mission_03, dlc7_mission_08 |
| `TestAudioCapture2` | 577 |  |
| `WEGOAudioSource` | 540 | in quorum_mission_3; listens to StartSimulation, EndSimulation, BattleComplete, StartReplay +2; 2 nested |
| `AudioRenderer` | 535 | 2 nested |
| `AudioMixerReconnect` | 430 | in 65 scenes |
| `UIAudioEffectsPlayer` | 410 | in 9 scenes; 2 nested |
| `JukeboxTrackWidget` | 354 | in main_menu, main_menu_02; listens to MusicTrackChanged |
| `MusicPlayer` | 254 | extends `MusicManagerBase`; in main_menu, multiplayer_setup, skirmish_setup, survival_setup, main_menu_02; 1 nested |
| `MenuButtonSoundFX` | 219 | in 9 scenes; 1 nested |
| `ShipAudio` | 213 | in 64 scenes |
| `BoardedAudio` | 181 | extends `WEGOAudioSource`; in 17 scenes; 1 nested |
| `TestAudioCapture` | 168 |  |
| `TriggerDetectedBarkSuppressor` | 158 | in quorum_mission_2, quorum_mission_7; listens to StartSimulation |
| `PauseAudioIfTimeScaleZero` | 97 | in prefabs in shared assets |
| `BarkDialogue` | 72 |  |
| `AudioStartPositionRandomiser` | 71 | in war_room, galactica_cic |
| `AudioMixerReference` | 51 | in battle |
| `Bark` | 34 |  |
| `BarkDescription` | 19 |  |
| `FleetChatterVariations` | 14 |  |
| `MusicTrackInfo` | 14 |  |
| `MusicTrackUnlockLevelInfo` | 14 |  |
| `BarkVariations` | 7 |  |
| `BattleBarkInfo` | 7 |  |
| `BattleBarkShipInfo` | 7 |  |
| `BattleJukeboxCondensedPanel` | 7 | extends `PanelBaseFade`; in battle |
| `FleetChatterReactionVoiceLine` | 7 |  |
| `FleetChatterUnit` | 7 |  |
| `FleetChatterUnitReaction` | 7 |  |
| `AIGNGOJICHG` |  | enum: None, NavigationOffline, FireControlOffline, EngineeringOffline, TechBayOffline, HangarOffline … (19) |
| `CEFBALDBING` |  | enum: BattleMenuNavigation, ConfirmMoveShipLocation, ConfirmMoveShipYawPitch, ShipCommandDial, FirewallDown, FirewallRestored … (16) |
| `CGCDJPJODBM` |  | enum: MainMenu, WarRoom, Battle |
| `LEGHBAGHBBC` |  | enum: Setup, Engagement, Cleanup |
| `LKCLPHGHMOM` |  | enum: HelanaAgathon, Clothos, Cain, SinonQuade, ShermanCottle, MarcusThoon … (20) |
| `NBKPAJKDJKM` |  | enum: None, Squadrons, Capitals, Battlestars, Carriers, Cruisers |
| `OGAGCNLPPAO` |  | enum: MainMenu, WarRoom, Battle, StoryBattle |

## Battle: core

| Type | IL | Notes |
|---|---:|---|
| `BattleManager` | 61950 | battle phases, orders, spawning, results; in battle; listens to AssetDestroyed, RequestEndTurn, ShipCreated, StartSimulation +9; publishes ScenarioStarting, ChangeActiveShip, ShipChangedTeams, RequestEndTurn +21; 57 nested |
| `ShipInfo` | 25721 | one ship, or the proxy unit of a squadron; extends `DestructableAssetInfo`; in 64 scenes; publishes ShipDamaged, ShipCreated, ShipAppeared, FightersDocked +5; 1 nested |
| `ShipStalk` | 6319 | in prefabs in shared assets; listens to ShipDamaged, AssetDestroyed, ShipChangedTeams, StartSimulation +22 |
| `FleetShip` | 3773 | one ship in saved data |
| `ControllableSatellite` | 3692 | in skirmish12_sp, skirmish14_sp; publishes SatelliteLinkBonusAdded, SatelliteLinkBonusRemoved, SatelliteCaptured; 1 nested |
| `ShipProjection` | 3450 | in 8 scenes; listens to EndSimulation, DestructableSelected, FTLInjectionStarted |
| `BattleShipSpawner` | 2679 | in battle; publishes ShipCreated; 5 nested |
| `ShipStatsManager` | 2676 | in battle; listens to ShipDamaged, AssetDestroyed, ShipMissed, ShipRepaired +3; 2 nested |
| `BIJOLPIPBLN` | 2642 | used by ShipInfo, PhotoMode, StealthModule |
| `JNLHLGGFCGH` | 2416 | used by FleetShip, BlueprintsPanel, ShipInfo; publishes SquadronGroupChanged |
| `KBHEGPGCPJC` | 2389 | used by ShipInfo, FireMultiMunitionsButtonWidget, FleetShip |
| `FleetGroup` | 2283 | one fleet in saved data; 3 nested |
| `BattleObjectAggregator` | 2165 | in battle; listens to ScenarioStarting, StartTeamUpdates, Tick, BattleInitialised |
| `ShipStockData` | 2150 | 2 nested |
| `WreckagePieces` | 2117 | in 72 scenes; listens to StartSimulation, EndSimulation, BattleComplete, Tick +5 |
| `Boardable` | 2032 | in dlc7_mission_01; listens to ScenarioStarting, AssetDestroyed, FightersLaunched, FightersDocked +7; publishes BoardableCharactersChanged; 1 nested |
| `ShipPCMCommandVisualiser` | 1924 | listens to CommandCreated, CommandRemoved; 2 nested |
| `ShipMaterialManager` | 1775 | in battle |
| `BattleCommandVisualiser` | 1459 | in prefabs in shared assets; 1 nested |
| `TargetManager` | 1432 | in battle; listens to StartSimulation, EndSimulation, StartReplay, EndReplay +2 |
| `BattleExperienceTracker` | 1358 | officer XP from a battle; in war_room, battle, galactica_cic; listens to ScenarioStarting, AssetDestroyed, BattleComplete; 1 nested |
| `BoardAction` | 1337 | extends `ActionBase`; in prefabs in shared assets; listens to ScenarioStarting, DestructableSelected |
| `FogOfWarAgent` | 1188 | DRADIS visibility and identification; in battle; listens to ShipCreated, Tick; publishes IdentificationStatusChanged; 1 nested |
| `ActionBase` | 1156 | publishes ActionMenuItemSelected; 4 nested |
| `DroneMovementAgent` | 1141 | in prefabs in shared assets; listens to StartSimulation, EndSimulation, Tick |
| `BattlePhasePositioning` | 1094 | in battle; publishes FTLInjectionStarted; 2 nested |
| `DroneBase` | 1065 | extends `DestructableAssetInfo` |
| `ShipFactoryMemTest` | 1007 | 1 nested |
| `ShipPose` | 883 | 3 nested |
| `LaunchPoint` | 756 | in 62 scenes |
| `JammingAction` | 754 | extends `ActionBase`; in prefabs in shared assets |
| `FleetCommander` | 627 | officer bonuses on a ship; in 62 scenes; listens to AssetDestroyed, ObjectiveSucceededV1 |
| `RadiusActionBase` | 627 | extends `ActionBase`; listens to ExitInputContext; 1 nested |
| `BattleFunctionMenu` | 584 | extends `PanelBase`; in battle; publishes RequestEndTurn |
| `MoveToLocationAction` | 572 | extends `ActionBase`; in prefabs in shared assets |
| `TemporaryMinijumps` | 553 | in dlc7_mission_07; listens to StartSimulation; 1 nested |
| `TranslateIfColliding` | 548 | in prefabs in shared assets |
| `Force` | 539 | in 75 scenes |
| `ShipMaterialInfo` | 520 | in dlc4_mission_7; listens to MissionResuming |
| `PulseWave` | 495 | in prefabs in shared assets |
| `PredictiveAuguryAction` | 477 | extends `ActionBase` |
| `ShipFactory` | 460 | ship type to prefab; extends `AssetBundleObjectFactoryBase<ShipFactoryTypeData,NDBFKAOICBG>`; in war_room, battle, story_mission_10, quorum_mission_5, galactica_cic; 1 nested |
| `DefendAction` | 457 | extends `ActionBase`; in prefabs in shared assets |
| `DirectCommandAction` | 407 | extends `ActionBase`; in 19 scenes; listens to StartTeamUpdates |
| `ChangeShipFaction` | 404 | listens to StartTeamUpdates, ObjectiveSucceededV1; 3 nested |
| `DroneVisualiser` | 396 | in prefabs in shared assets; listens to StartReplay, EndReplay |
| `PreGameRPCCalls` | 351 | extends `PunBehaviour`; in _startup |
| `TechnicalSupportAction` | 343 | extends `JuryRigBoosterAction`; in dlc6_mission_06, dlc7_mission_03 |
| `SpawnPointBase` | 301 |  |
| `DefendAtLocationAction` | 296 | extends `ActionBase`; in prefabs in shared assets |
| `ShipVeterancyRankEffectInfo` | 252 |  |
| `DamageTargetShips` | 235 | in war_room, battle, galactica_cic, tutorial_1, tutorial_3 |
| `MoveAction` | 230 | extends `ActionBase`; in 64 scenes |
| `BattleData` | 195 | in battle |
| `DespawnAfterDelay` | 182 | extends `SpawnEventProxy`; in prefabs in shared assets; 1 nested |
| `SubMenuAction` | 166 | extends `ActionBase`; in 45 scenes |
| `BattleSetupData` | 157 | hand-over into the battle scene; 1 nested |
| `ShipNamePlates` | 153 | in 20 scenes |
| `BIIHJLEDOAJ` | 150 | used by ShipProjection |
| `CylonSystemProcessesAction` | 114 | extends `ActionBase`; in 63 scenes |
| `BackAction` | 106 | extends `ActionBase`; in 64 scenes |
| `DeployableManager` | 104 | in battle |
| `PulseWaveEffectEvent` | 102 | extends `ReplayEventBase` |
| `MKEMCEHDIDF` | 88 | used by BattleManager |
| `MakeShipInfoUnkillable` | 78 | in prefabs in shared assets |
| `SpawnPoint` | 78 | in 15 scenes |
| `DroneAnimationChangeEvent` | 77 | extends `ReplayEventBase` |
| `FleetBuildData` | 72 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, galactica_cic |
| `AttachmentPoint` | 68 |  |
| `DeployableObjectFactory` | 65 | extends `ObjectFactoryBase<DeployableObjectFactorTypeData,IDKLPMIDIJK>`; in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `FleetCompositionData` | 62 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, galactica_cic; 2 nested |
| `FBEGGHEJCDK` | 25 | used by BattleManager |
| `ShipInspectorZoomLevel` | 25 | in main_menu_02 |
| `ShipTemporaryMinijumpInfo` | 22 |  |
| `FKAFGFLDIAF` | 14 | used by ShipInfo |
| `ShipQuadrant` | 14 | in 65 scenes |
| `BattleCasualty` | 7 |  |
| `BuildBay` | 7 | in prefabs in shared assets |
| `DeployableObjectFactorTypeData` | 7 | extends `ObjectFactoryTypeData<IDKLPMIDIJK>` |
| `FleetShipBattleStats` | 7 |  |
| `FleetShipDamageDecal` | 7 |  |
| `FleetShipKill` | 7 |  |
| `FleetShipMission` | 7 |  |
| `NMDKDOKOGAP` | 7 | used by FleetShip |
| `ScoutingOptionInfo` | 7 |  |
| `ShipFactoryTypeData` | 7 | extends `AssetBundleObjectFactoryTypeData<NDBFKAOICBG>` |
| `ShipVeterancyRankInfo` | 7 |  |
| `TargetAnimationInfo` | 7 |  |
| `AMPINHEIIDC` |  | used by FogOfWarAgent |
| `CHALPDPHDMK` |  | enum: OpenInputContext, ExitInputContext, RoundXStartedInCommandPhase, AnyRoundStartedInCommandPhase, EndTurn, ShipWidgetSelected … (44) |
| `CLIILHCOGOC` |  | used by BattleManager; struct |
| `DJKHHACPGBM` |  | enum: None, Defend, DirectCommand, DirectTurret, Move, Repairs … (25) |
| `EICDBAGPPMB` |  | enum: None, Rookie, Experienced, Veteran, Elite |
| `EMBEPNMCPAL` |  | used by BattleObjectAggregator, ObjectivesAgent; struct |
| `FCDINLOFEAC` |  | enum: AutoFire, TargetedFire, HoldFire |
| `FDOCIGJBFCE` |  | enum: None, Initialising, Positioning, Spawning, FTLIn, PrePlanning … (12) |
| `FleetBuildShipData` |  | struct |
| `FleetInfo` |  | struct |
| `FleetSkill` |  | struct |
| `FleetSpecInfo` |  | struct |
| `GNCBIKCCEII` |  | enum: Unknown, LocalHuman, CPU, Remote |
| `HNJPANPFAEO` |  | enum: None, Neutral, Colonial, Cylon, SagittaronSeparatist |
| `HOEKCCMCILH` |  | enum: None, RedPulseWave, BluePulseWave |
| `IJPBBCDDKHK` |  | enum: None, Weakest, Strongest, Civilian |
| `JABKBFLINIH` |  | enum: Standard, Elite, Command |
| `JCONDDKJEDG` |  | used by BattleShipSpawner; struct |
| `LEGGJFCDANN` |  | enum: Random, CloseToPlayerOne, CloseToBothPlayers |
| `NBBGAHALFMI` |  | enum: None, Spawned, FTLIn, Normal, Dead, FTLOut … (7) |
| `OHMGIJKLDEL` |  | used by BattleShipSpawner, EvacuateDaidalosObjectiveNode, SurvivalModeTracker; extends `MulticastDelegate` |
| `PFGIIBFBPIM` |  | used by BattleShipSpawner; struct |
| `ShipDefenceFactorValues` |  | struct |
| `ShipSaveData` |  | struct |
| `ShipSizeTradeInfo` |  | struct |

## Battle: hazards and environment

| Type | IL | Notes |
|---|---:|---|
| `EnvironmentGenerator` | 10433 | seeded battlefield scenery; in 16 scenes; 18 nested |
| `DestructableAssetInfo` | 2756 | in 46 scenes; publishes AssetDestroyed, AssetDamaged; 6 nested |
| `DestructableAreaOfEffectDetector` | 1625 | in prefabs in shared assets; publishes AreaOfEffectsAdded, AreaOfEffectsRemoved |
| `GAKLOKELEPI` | 1161 | used by ShipInfo; extends `FKAFGFLDIAF` |
| `ChaffCloudAgent` | 892 | in prefabs in shared assets; listens to FightersLaunched, FightersDocked |
| `ChaffCloudAction` | 850 | extends `ActionBase`; in prefabs in shared assets |
| `SkyboxFactory` | 753 | extends `AssetBundleObjectFactoryBase<SkyboxFactoryTypeData,LHJJNOOLOIH>`; in resource_skirmish; 3 nested |
| `DestructableAreaOfEffectDescription` | 692 | in prefabs in shared assets; 2 nested |
| `ECMFieldHazard` | 677 | extends `AnimatedRadiusEffectBase`; in prefabs in shared assets |
| `JammingFieldHazard` | 504 | extends `AnimatedRadiusEffectBase`; in prefabs in shared assets |
| `StartUp` | 491 | boot sequence; in _startup; 1 nested |
| `DebrisSpawner` | 484 | extends `DirectionalExplosion`; in prefabs in shared assets |
| `ChaffCloud` | 477 | extends `ExpandableBase`; in prefabs in shared assets |
| `Sun` | 434 | in multiplayer_setup, skirmish_setup, survival_setup, battle |
| `SphereCloudBase` | 404 | extends `RadiusInfo` |
| `DustCloudFactory` | 377 | extends `ObjectFactoryBase<DustCloudTypeData,CLENGECEANO>`; in multiplayer_setup, skirmish_setup, survival_setup, battle |
| `AsteroidCloudHazard` | 350 | extends `HazardBase`; in 11 scenes |
| `IonisedNebulaHazard` | 311 | extends `HazardBase`; in 7 scenes |
| `DustNebulaHazard` | 278 | extends `HazardBase`; in skirmish10_sp, skirmish12_sp, dlc5_mission_05, dlc6_mission_08, dlc7_mission_04 |
| `DustCloud` | 249 | extends `SphereCloudBase`; in 80 scenes |
| `DebrisHazard` | 242 | extends `ExpandableBase`; in prefabs in shared assets |
| `HazardBase` | 203 | extends `SphereCloudBase` |
| `Asteroid` | 173 | in 76 scenes |
| `AsteroidFactory` | 128 | 1 nested |
| `UseGraphicsSettingsOnStartup` | 116 |  |
| `DestructableAreaOfEffect` | 85 | in prefabs in shared assets |
| `PropulsionInfo` | 42 | in 64 scenes |
| `MPDGIIHFCOO` | 31 | used by DustCloudFactory, SphereCloudBase |
| `DestructableTargetOrder` | 28 | in dlc4_mission_9 |
| `DestructableTeamID` | 21 | in 11 scenes |
| `PropFactoryTypeData` | 14 | extends `ObjectFactoryTypeData<JCEJLPEKMNN>` |
| `PropTypeInfo` | 14 | in 28 scenes |
| `StarSystemObjectInfo` | 14 |  |
| `DustCloudTypeData` | 7 | extends `ObjectFactoryTypeData<CLENGECEANO>` |
| `PropFactory` | 7 | extends `ObjectFactoryBase<PropFactoryTypeData,JCEJLPEKMNN>`; in battle |
| `PropInfo` | 7 | extends `DestructableAssetInfo`; in 8 scenes |
| `PropProximityContraints` | 7 |  |
| `PropSpawnPoint` | 7 | extends `SpawnPointBase`; in 16 scenes |
| `SkyboxFactoryTypeData` | 7 | extends `AssetBundleObjectFactoryTypeData<LHJJNOOLOIH>` |
| `TestProperty` | 7 |  |
| `TestPropertyExample` | 7 |  |
| `CHDHPHFEMEP` |  | enum: Capital, Squadron |
| `CLENGECEANO` |  | enum: None, Blue, Blue2, Green, Green2, Amber … (33) |
| `CLFJAPAPGOE` |  | used by DestructableAreaOfEffectDetector |
| `COOBLIEKLAO` |  | enum: AsteroidCloud, DustNebula, IonisedNebula, Debris, ECMField, JammingField |
| `EKIMDONFFEH` |  | enum: None, Capital, Squadron, Munition |
| `EnvironmentFactorInfo` |  | struct |
| `HIBGEGMFCOC` |  | enum: None, DustNebula, IonisedNebula, AsteroidCloud, Minefield, SatelliteNetwork |
| `JCEJLPEKMNN` |  | environment props |
| `KEKIDKDCFGP` |  | enum: Accuracy, MaxSpeed, SquadronEvade, DestroyMunition, EnemyCapitalsCannotFocusFire, EnemiesCannotTargetMunitions … (13) |
| `LHJJNOOLOIH` |  | enum: None, BlueGreen, Caprica, Colorful, DarkNebula, Purple … (10) |
| `MJDBMOAEPIK` |  | enum: AllTeams, Allies, Enemies |
| `StartingColonyAlliance` |  | struct |
| `StartingColonyPopulation` |  | struct |

## Battle: missiles and mines

| Type | IL | Notes |
|---|---:|---|
| `Missile` | 6062 | missile and mine base component; extends `DestructableAssetInfo`; in prefabs in shared assets; publishes MissileCollision, MissileDetonate, MissileRedirected, MissileDamaged |
| `FireMissileAction` | 3820 | extends `ActionBase`; in 61 scenes; listens to StartTeamUpdates, CommandCreated, CommandRemoved |
| `MineDetector` | 2511 | in 10 scenes; listens to Tick, StartReplay, EndReplay; 1 nested |
| `MineVisualiser` | 1553 | in 10 scenes; listens to StartSimulation, EndSimulation, StartTeamUpdates, StartReplay +1; 1 nested |
| `HomingMineDetonator` | 1422 | extends `MineDetonator`; in prefabs in shared assets; listens to StartSimulation, EndSimulation, BattleComplete, Tick +1 |
| `MunitionFactoryModule` | 1384 | in 18 scenes; listens to StartSimulation, Tick, MissileSalvoLaunchComplete; publishes MunitionFactoryUpdated |
| `PCMVisualiser` | 1220 | in prefabs in shared assets |
| `EMPGenerator` | 1178 | in prefabs in shared assets |
| `MissileMoverTargetSeeking` | 1014 | extends `MissileMover`; in prefabs in shared assets |
| `MultiSplitMissile` | 973 | extends `Missile`; in prefabs in shared assets; 1 nested |
| `MissileDetonator` | 950 | in prefabs in shared assets; 3 nested |
| `MissileStickToTarget` | 871 | in prefabs in shared assets |
| `MissileDamage` | 868 | struct |
| `PCMDetector` | 831 | in prefabs in shared assets |
| `VirusMine` | 814 | extends `MineDetonator`; in prefabs in shared assets |
| `MissileManager` | 718 | missile registry and spawning; in battle; publishes MissileLaunched |
| `MissileMoverUnguidedSpiral` | 670 | extends `MissileMoverUnguided`; in prefabs in shared assets |
| `MineDetonator` | 663 |  |
| `ProximityDetonation` | 562 | in story_mission_12, quorum_mission_6; listens to Tick; publishes ProximityDeviceDetonated |
| `AreaOfEffectMine` | 536 | extends `MineDetonator` |
| `MissileMoverPCM` | 520 | extends `MissileMover`; in prefabs in shared assets |
| `MissileLauncher` | 497 | in 61 scenes |
| `MineCasing` | 457 | in prefabs in shared assets; listens to StartSimulation |
| `MinePingActivator` | 455 | in battle |
| `MunitionSubMenuAction` | 353 | extends `ActionBase`; in 38 scenes |
| `MissileMapIndicator` | 331 | in prefabs in shared assets |
| `RadiusEffectMineDetonator` | 291 | extends `MineDetonator` |
| `MissileMoverUnguided` | 271 | extends `MissileMover`; in prefabs in shared assets |
| `ProximityMineDetonator` | 260 | extends `MineDetonator`; in 9 scenes |
| `JOGNAFAJKDJ` | 254 | used by MissileMoverTargetSeeking, MultiSplitMissile |
| `MissileFactory` | 235 | extends `ObjectFactoryBase<MissileFactoryTypeData,LJPOLGLDKBA>`; in battle |
| `EMPMineDetonator` | 210 | extends `MineDetonator`; in quorum_mission_7 |
| `DirectionalMineDetonator` | 206 | extends `MineDetonator`; in prefabs in shared assets |
| `CICNEBMPHNG` | 195 | used by FireMissileAction, ResupplyMunitionAction |
| `MissileMover` | 181 |  |
| `MineExplodeDuringFtl` | 110 | in quorum_mission_7; listens to LastShipFtlIn |
| `ScramblerMine` | 109 | extends `AreaOfEffectMine`; in prefabs in shared assets |
| `NukeDetonation` | 93 | in prefabs in shared assets |
| `Mine` | 91 | extends `Missile`; in prefabs in shared assets |
| `SpawnerMineDetonator` | 57 | extends `MineDetonator` |
| `PCMDetonationEvent` | 52 | extends `ReplayEventBase` |
| `MissileMoverTargetWiggleInfo` | 39 |  |
| `MissileFactoryTypeData` | 22 | extends `ObjectFactoryTypeData<LJPOLGLDKBA>` |
| `DisplayMissileID` | 7 |  |
| `MissileNoFireZone` | 7 | in dlc6_mission_03 |
| `MunitionResupplyInfo` | 7 |  |
| `MunitionStockData` | 7 |  |
| `IDKLPMIDIJK` |  | enum: None, ChaffCloud, DebrisHazard, ECMFieldHazard, JammingFieldHazard |
| `KFILMGGOJGD` |  | used by PCMDetector, ProximityMineDetonator, HomingMineDetonator |
| `MNGOODOFBBF` |  | used by Missile; struct |
| `MineMaterials` |  | struct |
| `MissileLaunchSettings` |  | struct |
| `MunitionsSpent` |  | struct |
| `NAFCBLGOGBH` |  | enum: Unknown, Battlestar, ColonialCapital, ViperSquadron, Basestar, CylonCapital … (10) |

## Battle: movement and collision

| Type | IL | Notes |
|---|---:|---|
| `CollisionResolutionAgent` | 3383 | collision damage and bounce; in battle; listens to EndSimulation, CollisionDetected, FightersDocked; 3 nested |
| `PathIntersectionAgent` | 1448 | in battle; listens to StartSimulation, CollisionDetected, EnterInputContext; publishes ResetCollisionCheckers; 1 nested |
| `ShipMovementAgent` | 1338 | follows the precomputed path; extends `MovementAgent`; in 64 scenes |
| `Engines` | 1129 | in 64 scenes; listens to StartReplay, EndReplay, StartPhotoMode, EndPhotoMode |
| `CollisionAgent` | 741 | collision triggers; in 80 scenes; publishes CollisionDetected |
| `AnimatedJumpPath` | 643 | in prefabs in shared assets |
| `Engineering` | 643 | extends `SubSystemBase`; in 64 scenes; listens to MissionResuming |
| `CollisionCheck` | 620 | in 8 scenes; listens to ResetCollisionCheckers; 1 nested |
| `Thruster` | 288 |  |
| `MovementController` | 283 |  |
| `MovementAgent` | 143 |  |
| `PNJGMJNKJOO` | 135 | used by Engineering |
| `CollisionRadius` | 99 | in 30 scenes |
| `ManagedCollisionInfo` | 7 |  |

## Battle: ship systems

| Type | IL | Notes |
|---|---:|---|
| `DeployPlatingDrone` | 5816 | extends `DroneBase`; in prefabs in shared assets; publishes ArmourAdded; 1 nested |
| `BL.BSG.ShipPath` | 4823 | path points for the round; 1 nested |
| `CylonSubsystemProcessorModule` | 3593 | in 63 scenes; listens to ShipRepaired, ShipSubSystemDamaged, StartSimulation, EndSimulation +5; publishes ShipSubsystemPowerChanged, TotalSubsystemPowerChanged; 5 nested |
| `BoardingCombatAgent` | 3456 | boarding combat; in battle; listens to ScenarioStarting, Tick, ShipBoarded, BoardingShipRecalled; publishes BoardingPartyEliminated, BoardingPartySuccess, BoardingCombatStarted, BoardingCombatEnded; 1 nested |
| `SubSystemBase` | 2801 | listens to MissionResuming; publishes ShipRepaired, ShipSubSystemDamaged, ShipSubSystemDamagedDirectly, SubsystemMaxHealthEffectAdded +2; 6 nested |
| `FlakField` | 2727 | flak; in 10 scenes; listens to StartSimulation, EndSimulation, StartReplay, EndReplay; 1 nested |
| `HackTargetAction` | 2720 | extends `ActionBase`; in 48 scenes; listens to ExitInputContext; 1 nested |
| `RetreatAgent` | 2670 | FTL retreat; in 64 scenes; listens to StartSimulation, EndSimulation, StartTeamUpdates, BattleComplete +1; publishes ShipPostureChanged, ShipRetreatStateChange |
| `DRADISRangeRenderer` | 2658 | in 64 scenes; listens to ChangeActiveShip, ShipPostureChanged, StartSimulation, StartTeamUpdates +4 |
| `Jammer` | 2633 | missile jamming; in prefabs in shared assets; listens to AssetDestroyed, StartSimulation, EndSimulation, StartTeamUpdates +2 |
| `PLEDLAKMFLP` | 2577 | used by FireMultiMunitionsButtonWidget, FocusFireButtonWidget, ShipInfo; publishes DestructableSelected, ShipToggleMultiSelect, MultiFocusFireUsed |
| `ReinforcementAgent` | 2413 | in battle; listens to ScenarioStarting, AssetDestroyed, EndSimulation, SatelliteLinkBonusAdded +1; 1 nested |
| `DeployPlatingModule` | 2200 | in quorum_mission_1; listens to ScenarioStarting, Tick, BattleInitialised; publishes DroneLaunched, CommandCreated; 3 nested |
| `StandaloneInputModuleExtended` | 2084 | extends `StandaloneInputModule`; in 9 scenes; publishes UISelectedObjectChanged; 1 nested |
| `RSpamModule` | 2071 | in dlc6_mission_07, dlc6_mission_08, dlc7_mission_03, dlc7_mission_04, dlc7_mission_07; listens to AssetDestroyed, StartSimulation, Tick |
| `PaintTargetAction` | 1781 | extends `ActionBase`; in prefabs in shared assets; listens to ExitInputContext; 1 nested |
| `HackModule` | 1729 | hacking; in 48 scenes; publishes CommandCreated; 1 nested |
| `DeployPlatingAction` | 1710 | extends `ActionBase`; in quorum_mission_1; listens to ExitInputContext; 1 nested |
| `JuryRigBoosterModule` | 1681 | extends `RaptorControlModuleBase`; in dlc6_mission_06, dlc7_mission_03; listens to ScenarioStarting; publishes ShipPostureChanged, CommandCreated, SubsystemJuryRigBoostUpdated |
| `HLFDLFPBPDF` | 1592 | used by HackModule, MultiHackModule; publishes HackStatusChanged; 1 nested |
| `PaintTargetModule` | 1448 | in prefabs in shared assets; publishes CommandCreated |
| `SentryAgent` | 1361 | in prefabs in shared assets; 2 nested |
| `BombTargetModule` | 1316 | in prefabs in shared assets; listens to FightersLaunched, FighterLost, Tick; publishes CommandCreated; 1 nested |
| `MiniJumpAction` | 1280 | extends `ActionBase`; in 31 scenes |
| `Firewall` | 1255 | hacking defence; in 64 scenes; listens to AssetDestroyed, Tick, HackStatusChanged |
| `TurnaroundRepairBayModule` | 1235 | in 15 scenes; listens to Tick, EndTeamUpdates, CommandCreated, CommandRemoved; 1 nested |
| `HullRepairModule` | 1198 | in 18 scenes; publishes DroneLaunched; 1 nested |
| `RetreatAction` | 1194 | extends `ActionBase`; in 64 scenes |
| `JuryRigBoosterAction` | 1169 | extends `ActionBase`; listens to ExitInputContext; 1 nested |
| `HullRepairDrone` | 1154 | extends `DroneBase`; in prefabs in shared assets |
| `RepairCrew` | 1060 | subsystem repairs; in 64 scenes; publishes IrradiatedStatusAdded; 3 nested |
| `HullRepairAction` | 1028 | extends `ActionBase`; in 18 scenes |
| `BeamModuleBase` | 1020 | extends `RadiusModuleBase`; listens to EndTeamUpdates, CommandCreated, CommandRemoved |
| `ArmourInfo` | 972 | six-quadrant armour; in 64 scenes; publishes ShipExtraPlatingAdding |
| `FlakFieldAction` | 907 | extends `ActionBase`; in 10 scenes; listens to StartTeamUpdates |
| `StabilisationModule` | 901 | in prefabs in shared assets; listens to StartSimulation, Tick |
| `StealthAction` | 838 | extends `ActionBase` |
| `MultiHackModule` | 830 | in prefabs in shared assets; 1 nested |
| `BombTargetAction` | 811 | extends `ActionBase`; in prefabs in shared assets |
| `BL.BSG.Navigation` | 808 | extends `SubSystemBase`; in 64 scenes; listens to MissionResuming |
| `RSpamAction` | 802 | extends `ActionBase`; in dlc6_mission_07, dlc6_mission_08, dlc7_mission_03, dlc7_mission_04, dlc7_mission_07; listens to ExitInputContext; 1 nested |
| `MOHJOCPMDMP` | 799 | used by ControllableSatellite, TechLab, FireControl |
| `FTLEffect` | 794 | in 64 scenes; listens to StartReplay, EndReplay |
| `CoordinatedReloadAction` | 792 | extends `ActionBase`; in 18 scenes |
| `TechLab` | 767 | extends `SubSystemBase`; in 64 scenes |
| `StealthModule` | 752 | stealth; listens to StartSimulation, Tick; publishes CommandCreated, StealthChanged |
| `DisarmAction` | 732 | extends `ActionBase`; in prefabs in shared assets; 1 nested |
| `Posture` | 726 | power posture and boosts; in 16 scenes |
| `TurnaroundRepairBayAction` | 715 | extends `ActionBase`; in 15 scenes |
| `RepairAction` | 708 | extends `ActionBase`; in 64 scenes |
| `DisarmAgent` | 697 | in prefabs in shared assets |
| `MiniJumpAgent` | 684 | tactical jump; in 64 scenes; listens to EndSimulation |
| `BoostFirewallsAction` | 651 | extends `ActionBase`; in prefabs in shared assets |
| `CoordinatedReloadModule` | 649 | in 18 scenes; listens to EndSimulation, Tick |
| `RelayOrdersAction` | 647 | extends `ActionBase`; in dlc6_mission_03, dlc7_mission_08 |
| `MachineLearningMatrixAction` | 644 | extends `RadiusActionBase`; in 13 scenes; listens to ExitInputContext |
| `Armory` | 643 | extends `SubSystemBase`; in 64 scenes |
| `CIC` | 638 | extends `SubSystemBase`; in 64 scenes |
| `RadiusModuleBase` | 609 |  |
| `ReinforcementAction` | 552 | extends `ActionBase`; in dlc6_mission_06, dlc7_mission_03 |
| `BattleCrewVeterencyTracker` | 522 | in battle; listens to ScenarioStarting, BattleComplete |
| `RepairSubsystemAction` | 513 | extends `ActionBase`; in 64 scenes |
| `MinimapRadarLines` | 503 |  |
| `FTLEffectObject` | 469 | in prefabs in shared assets; 1 nested |
| `FireControl` | 446 | extends `SubSystemBase`; in 64 scenes |
| `SentryTargetPriorityAction` | 389 | extends `ActionBase`; in prefabs in shared assets |
| `MachineLearningMatrixModule` | 388 | extends `BeamModuleBase`; in 13 scenes; listens to ShipDamaged, Tick; publishes SquadronEvadeBonusChanged, CommandCreated |
| `SetShipRelayOrdersAvailable` | 378 | in dlc6_mission_03, dlc6_mission_04, dlc6_mission_05, dlc6_mission_06, dlc6_mission_07; listens to ScenarioStarting |
| `HackBeam` | 363 | in prefabs in shared assets |
| `RelayOrderModule` | 357 | extends `MultiRaptorControlModuleBase`; in dlc6_mission_03, dlc7_mission_08; publishes RelayOrdersSent |
| `ReinforcementModule` | 340 | extends `MultiRaptorControlModuleBase`; in dlc6_mission_06, dlc7_mission_03 |
| `PredictiveAuguryModule` | 263 |  |
| `RegenerativeHullResinModule` | 255 | listens to Tick |
| `BL.BSG.Health` | 249 |  |
| `BoardingPoint` | 248 | in 73 scenes |
| `ChaffRocket` | 245 |  |
| `ReinforcementFleetData` | 237 | in battle; 1 nested |
| `RepairSubMenuAction` | 234 | extends `ActionBase` |
| `AttachmentPointsModule` | 233 | in 64 scenes |
| `TemporaryMiniJumpAction` | 222 | extends `MiniJumpAction` |
| `KDLIFPGJMJP` | 142 | used by TechLab |
| `ReinforcementMarines` | 142 | in prefabs in shared assets |
| `DMAGLIDCNEF` | 134 | used by Armory |
| `BoardingAttack` | 120 |  |
| `KFGFMNDEPHL` | 113 | used by FireControl |
| `LIANBOOOKIL` | 98 | used by Navigation |
| `ArmorSegmentsTool` | 76 |  |
| `ChaffLauncher` | 75 |  |
| `CEKMFALNKKO` | 37 | used by CIC |
| `BoardingParty` | 7 |  |
| `CrewVeterancyRankInfo` | 7 |  |
| `FTLCooldownForDifficulty` | 7 |  |
| `<Module>` |  |  |
| `ALIHNIHODGD` |  | enum: CommanderBonus, SatelliteLink |
| `ColonialBoardingPenaltyInfo` |  | struct |
| `DFIPECIGNPJ` |  | enum: EMP, AreaOfEffect |
| `DifficultyRepairsInfo` |  | struct |
| `FNNELAKDMLJ` |  | used by DisarmAgent, DestructableAssetInfo |
| `HullArmorRepairInfo` |  | struct |
| `NCICOBNCMNO` |  | enum: None, CIC, Navigation, FireControl, Engineering, TechBay … (8) |
| `PCGNDNONNGL` |  | enum: Missile, Turret, Hacking, Boarding, Defend |
| `POBBGLKJHHE` |  | enum: None, Infiltrate, Damage |
| `PPMHACCLPHE` |  | enum: None, Port, Starboard, Fore, Aft, Top … (10) |
| `PlatingSpent` |  | struct |

## Battle: simulation

| Type | IL | Notes |
|---|---:|---|
| `BL.WEGO.BattleSimulation` | 6427 | the 10 ticks per second round simulation; extends `SimulationBase<BattleCommandInfo,IIBHFHBJGFE>`; in battle; publishes StartSimulation, EndSimulation, Tick, NewBattleRound; 1 nested |
| `BL.WEGO.BattleCommandInfo` | 1829 | one queued battle order |
| `IOGALIEMFMI` | 1201 | fighter launch executor; publishes FightersLaunched |
| `MOJBPAOMBKP` | 1179 | missile salvo executor; publishes MissileSalvoLaunchComplete |
| `FNCONDJENBE` | 722 | used by StrategySimulation, BattleSimulation; publishes JumpComplete |
| `BL.WEGO.StrategySimulation` | 619 | extends `SimulationBase<BMGLJDHNJDG,LPGJPOOFIHC>`; in war_room, galactica_cic; 1 nested |
| `PGGABFHDMGL` | 149 | used by BattleSimulation, StrategySimulation |
| `BL.WEGO.SimulationBase`2` | 148 |  |
| `ELAGPMCJBLA` | 53 | immediate command executor |
| `BL.WEGO.BMGLJDHNJDG` | 44 | used by WarRoomManager, StrategySimulation |
| `BL.WEGO.BBGDMLOPOEA` |  | used by StrategySimulation |
| `BL.WEGO.BMFKIGGOINE` |  | command executor interface |
| `BL.WEGO.FAJPGNHKHHL` |  |  |
| `BL.WEGO.IIBHFHBJGFE` |  | enum of battle commands |
| `BL.WEGO.LPGJPOOFIHC` |  | enum: AssignCommander, MoveFleet, SplitFleet, StartFleetBuild |
| `BL.WEGO.OEADCBPMFKK` |  | used by BattleSimulation |

## Battle: squadrons and fighters

| Type | IL | Notes |
|---|---:|---|
| `FighterSquadron` | 10922 | squadron state on the proxy ship; in prefabs in shared assets; listens to ScenarioStarting, AssetDestroyed, StartReplay, EndReplay; publishes FighterLost, FightersDocked, ShipBoarded, DockingShipRecalled +1; 4 nested |
| `SquadronMovementAgent` | 7299 | extends `MovementAgent`; in prefabs in shared assets; listens to EndSimulation; 1 nested |
| `FighterMovementAgent` | 3400 | extends `ShipMovementAgent`; 1 nested |
| `RaptorControlModuleBase` | 1805 | listens to AssetDestroyed, StartSimulation, Tick, StartReplay +2; 1 nested |
| `LaunchFightersAction` | 1587 | extends `ActionBase`; in 62 scenes; listens to StartTeamUpdates, CommandCreated, CommandRemoved; publishes UIChanged, DestructableSelected |
| `LaunchAllFightersAction` | 1232 | extends `ActionBase`; in 44 scenes; listens to StartTeamUpdates, CommandCreated, CommandRemoved; 2 nested |
| `MultiRaptorControlModuleBase` | 1140 | extends `RaptorControlModuleBase` |
| `RecallFightersAction` | 1099 | extends `ActionBase`; in prefabs in shared assets; 1 nested |
| `CopySquadronWeaponRotation` | 1039 | listens to StartSimulation, EndSimulation, BattleComplete, Tick +3; 1 nested |
| `SquadronWeaponInfo` | 686 | extends `WeaponInfo`; in prefabs in shared assets |
| `RaptorChangeReinforcementTargetAction` | 456 | extends `ActionBase`; in prefabs in shared assets |
| `AssignSquadronGroupAction` | 375 | extends `ActionBase`; in prefabs in shared assets |
| `FailIfNoAliveRaptors` | 360 | in 16 scenes; listens to Tick |
| `SquadronFactory` | 325 | extends `ObjectFactoryBase<SquadronFactoryTypeData,MEAAHENKKPG>`; in battle |
| `Hangar` | 243 | extends `SubSystemBase`; in 62 scenes |
| `LODCOOAIDBC` | 56 | used by Hangar |
| `SquadronFactoryTypeData` | 7 | extends `ObjectFactoryTypeData<MEAAHENKKPG>` |
| `SquadronStockData` | 7 |  |
| `ALGMLOMDNJB` |  | used by FighterSquadron, BattleSaveAgent, ChaffCloudAgent |
| `DFEOHENNJCL` |  | enum: NextToMothership, AtBottom, DontShow |
| `FighterAutoCamOffset` |  | struct |
| `FighterCasualties` |  | struct |

## Battle: weapons

| Type | IL | Notes |
|---|---:|---|
| `WeaponInfo` | 4098 | turret weapon: targeting, hit chance, damage; in prefabs in shared assets; publishes ShipMissed; 1 nested |
| `WeaponVisualisationController` | 3164 | in prefabs in shared assets; 1 nested |
| `BIDHIFBDHAA` | 2716 | used by WeaponMountPoint; 1 nested |
| `WeaponMountPoint` | 2378 | in 64 scenes |
| `ProjectileManager` | 2212 | in battle; listens to StartSimulation, EndSimulation, BattleComplete, StartReplay +2; 1 nested |
| `Projectile` | 1071 | in prefabs in shared assets |
| `TurretTargetTracker` | 998 | in prefabs in shared assets; 2 nested |
| `WeaponsTarget` | 835 | in 72 scenes |
| `TurretBattery` | 533 | in 64 scenes; 1 nested |
| `TurretTrackingTest` | 320 |  |
| `IHGOLBGHBFL` | 287 | hit chance and range penalty formulas |
| `ShipInspectorWeapon` | 114 | extends `ShipQuadrant`; in main_menu_02 |
| `TurretTargettingAction` | 98 | extends `ActionBase`; in 64 scenes |
| `ProjectileSpawnInfo` | 18 |  |
| `Weapons` | 9 | in 64 scenes |
| `BeamConnectionPoint` | 7 | in dlc6_mission_07, dlc6_mission_08, dlc7_mission_03, dlc7_mission_04, dlc7_mission_07 |
| `PLCNNLKIDHH` | 7 | used by ProjectileManager, Projectile, WeaponVisualisationController |
| `ProjectileSaveInfo` | 7 |  |
| `WeaponFactory` | 7 | extends `ObjectFactoryBase<WeaponObjectType,EGMNIMDCPGL>`; in war_room, battle, galactica_cic |
| `WeaponObjectType` | 7 | extends `ObjectFactoryTypeData<EGMNIMDCPGL>` |
| `ADFAPMFMCDL` |  | enum: Closest, Capital, Squadron |
| `EGMNIMDCPGL` |  | enum: ColonialLightTurret, ColonialFixedCannon, ColonialMediumTurret, ColonialHeavyTurret, ColonialRailgun, CylonLightTurret … (26) |
| `HMKCMFKHBGE` |  | enum: None, ColonialTracerTiny, ColonialTracerSmall, ColonialTracerMedium, ColonialTracerLarge, ColonialRailgunBullet … (10) |

## Camera and cinematics

| Type | IL | Notes |
|---|---:|---|
| `DocoCamera` | 3397 | extends `CameraBase`; in battle; publishes NewCutsceneCamera; 3 nested |
| `CameraBase` | 2326 | 1 nested |
| `OrbitCamera` | 1781 | extends `CameraBase`; in multiplayer_setup, skirmish_setup, survival_setup, battle |
| `CameraManager` | 1500 | switches camera modes; in multiplayer_setup, skirmish_setup, survival_setup, battle; listens to StartSimulation, EndSimulation; publishes ChangeActiveCamera, CameraTargetChanged; 1 nested |
| `Cinematics` | 1452 | in 13 scenes; 3 nested |
| `CinematicsBrowserWidget` | 1336 | in main_menu, main_menu_02; 2 nested |
| `MapCamera` | 1257 | extends `CameraBase`; in battle |
| `CameraFlyController` | 1237 |  |
| `CameraCollisionAgent` | 996 | in battle; 1 nested |
| `PositioningCamera` | 868 | extends `CameraBase`; in multiplayer_setup, skirmish_setup, survival_setup, battle |
| `CinematicCameraRotate` | 863 | in battle |
| `CameraRotateAgent` | 794 | extends `CameraControlBase`; in war_room, battle, galactica_cic |
| `CinematicCameraZoom` | 780 | in battle |
| `CutscenePanel` | 779 | extends `PanelBase`; in war_room, battle, galactica_cic; listens to NewCutsceneCamera |
| `CameraPanningAgent` | 690 | extends `CameraControlBase`; in battle |
| `CameraTargetFocusAgent` | 686 | extends `CameraControlBase`; in battle |
| `CaptureCamera` | 630 | in battle; 1 nested |
| `CinemachineSequenceCamera` | 484 | extends `CameraBase`; in battle; publishes NewCutsceneCamera |
| `CinematicBarsPanel` | 480 | extends `PanelBase`; in battle; 2 nested |
| `CameraDOFController` | 476 | in war_room, galactica_cic; 2 nested |
| `FaceCamera` | 412 | in 48 scenes; 1 nested |
| `CameraZoomAgent` | 389 | extends `CameraControlBase`; in battle |
| `FTLCamera` | 378 | extends `CameraBase`; in battle; listens to ShipAppeared |
| `CameraFlythroughAgent` | 330 | extends `CameraControlBase`; in battle |
| `HPKDHDEAGPA` | 312 | used by CameraPanningAgent, PositioningCamera, CameraFlythroughAgent |
| `CameraTargeting` | 287 |  |
| `CanvasGroupFadeWithCameraDistance` | 274 | in prefabs in shared assets |
| `CameraShake` | 248 |  |
| `FleetShipCinematicProxy` | 232 | in 28 scenes; listens to EndSimulation, LastShipFtlIn |
| `CameraFocusAgent` | 226 | in battle |
| `CinematicsTracker` | 212 | extends `FileTrackerBase<CinematicsTracker>`; in main_menu, main_menu_02 |
| `BELAECLEPNB` | 205 | used by CameraFlyController, SceneLoader |
| `CameraFacing3DLabel` | 156 | extends `Widget3DBase`; in battle |
| `CopyMainCameraFOV` | 150 | in battle |
| `ShipFocusCamera` | 145 | extends `CameraBase`; in multiplayer_setup, skirmish_setup, survival_setup, battle |
| `CameraFlythroughTargetFocusAgent` | 116 | extends `CameraTargetFocusAgent`; in battle |
| `CameraBounds` | 110 | in war_room, galactica_cic |
| `CinematicSelectWidget` | 78 | in main_menu, main_menu_02 |
| `PlayMovieXB1` | 78 | extends `ICinematic`; in 11 scenes |
| `CopyMainCameraPosition` | 61 | in dlc4_mission_11 |
| `OrbitCameraOverrideInfo` | 51 | in dlc5_mission_06 |
| `CameraControlBase` | 48 | extends `CameraBase` |
| `PlayMovieSwitch` | 41 | extends `ICinematic`; in 9 scenes |
| `EnableCameraDepthInForward` | 40 |  |
| `CMJAEAIKPLM` | 37 | used by CameraRotateAgent, MousePositionExample, MapCamera |
| `ICinematic` | 37 |  |
| `PlayMoviePS4` | 32 | extends `ICinematic`; in 13 scenes; 1 nested |
| `PlayMovieXB1Test` | 32 | extends `ICinematic`; in intro_dlc7, outro_dlc7; 1 nested |
| `ABBOKMNJBJO` | 15 | used by MousePositionExample, ShipDestinationSelector, MapCamera; struct |
| `CinematicInfo` | 14 |  |
| `CameraMovementSequence` | 7 |  |
| `BDOIHHIKLFF` |  | enum: None, Orbit, ShipFocus, Positioning, FTL, Map … (9) |
| `BOHPIFOANAG` |  | used by CutscenePanel, BattleManager |
| `CameraCinematicMovement` |  | struct |
| `CameraMovement` |  | struct; 1 nested |
| `CinematicSubTitle` |  | struct |
| `KCFEIGNOIEM` |  | used by CameraTargeting |

## Campaign

| Type | IL | Notes |
|---|---:|---|
| `WarRoomManager` | 18425 | campaign turn loop; in war_room, galactica_cic; listens to NewStoryMission; publishes RequestEndTurn, StartSimulation, EndSimulation, StartTeamUpdates +9; 10 nested |
| `BlueprintsPanel` | 5526 | extends `PanelBase3D`; in war_room, galactica_cic; publishes UIChanged, BlueprintUnlocked |
| `BattleQueueGenerator` | 5270 | builds the battle queue each turn; in war_room, galactica_cic; publishes NewBattleQueueItem; 7 nested |
| `MissionBriefingPanel` | 5098 | extends `PanelBase3D`; in war_room, galactica_cic |
| `MissionGenerator` | 4792 | resource missions; in war_room, galactica_cic; publishes NewStoryMission, NewMissionMarker; 3 nested |
| `CampaignState` | 4416 | the saved campaign; publishes ArticlesEnabledStateChanged, AllianceChanged, TyliumChanged, ReqPointsChanged; 5 nested |
| `BlueprintsShipInspector` | 3570 | in war_room, galactica_cic |
| `BlueprintSelectWidget` | 3213 | in war_room, galactica_cic |
| `WarRoomRewardsAgent` | 3034 | in war_room, galactica_cic; listens to StoryMissionCompleted, ResourceMissionCompleted; 2 nested |
| `HolographCamera` | 3003 | extends `CameraBase`; in war_room, galactica_cic; 2 nested |
| `OPHEFGLELFC` | 2935 | used by FleetGroupAcademyPanel, CommanderInfoPanel, PostBattleCommanderInfo |
| `BattleQueuePanel` | 2533 | extends `PanelBase`; in war_room, galactica_cic; publishes UIChanged, ProceedPressed; 1 nested |
| `CodexListWidget` | 2188 | in war_room, galactica_cic |
| `PlanetInfoPanel` | 2148 | extends `PanelBase`; in war_room, galactica_cic; publishes PlanetInfoUIOpened, PlanetInfoUIClosed |
| `CommanderSelectWidget` | 2123 | in war_room, galactica_cic |
| `CampaignManager` | 2003 | runs the campaign action script; in main_menu, war_room, battle, galactica_cic, main_menu_02; listens to ShowUserEngagement, UserEngagementComplete; 2 nested |
| `FPKIKHAIDJB` | 1986 | used by BattleQueuePanel, WarRoomManager; 1 nested |
| `WarRoomInputContextSelectDestination` | 1958 | extends `WarRoomInputContextBase`; in war_room, galactica_cic; listens to HoloInfoSelected; publishes CancelledJumpCommand; 1 nested |
| `WarRoomActiveFleetsManager` | 1910 | in war_room, galactica_cic; listens to FleetRemoved, FleetCreated; publishes FleetSetInactive; 2 nested |
| `StrategyBarkAgent` | 1908 | extends `BarkAgent`; in war_room, galactica_cic; listens to JumpComplete, EnterInputContext, ExitInputContext, NewMissionMarker +2 |
| `WarRoomInputContextChooseAction` | 1853 | extends `WarRoomInputContextBase`; in war_room, galactica_cic; listens to HoloInfoSelected; 2 nested |
| `GBEPGGLDNMC` | 1847 | used by BlueprintsPanel, BlueprintSelectWidget, BlueprintAnnouncementAction; 6 nested |
| `CampaignSelectionManager` | 1808 | campaign definitions; extends `Singleton<CampaignSelectionManager>`; in main_menu, war_room, battle, galactica_cic, main_menu_02; 7 nested |
| `CommanderFaceGenerator` | 1793 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `MissionObjective` | 1699 | 3 nested |
| `ResupplyMunitionModule` | 1689 | extends `RaptorControlModuleBase`; in quorum_mission_1; 1 nested |
| `PlanetIndexWidget` | 1669 | extends `HoloInfoHoverWidget`; in war_room, galactica_cic; listens to StartTeamUpdates, NewMissionMarker; 1 nested |
| `CBAPAELIBEE` | 1666 | used by fsDirectConverter`1, fsSerializer, BattleResumeAgent; extends `fsDirectConverter<MissionObjective>`; 1 nested |
| `NHIMOIOPFDA` | 1651 | fleet lookup; 2 nested |
| `HoloInfo` | 1637 | in war_room, galactica_cic; 2 nested |
| `CommanderInfoPanel` | 1608 | in war_room, galactica_cic |
| `NPDNDDCLGBM` | 1603 | used by MissionGenerator, FleetSelectAndEditWidget, MPCoOpEnemyFleetGenerator |
| `MissionMarkerManager` | 1596 | in war_room, galactica_cic; publishes NewMissionMarker, RemovingMissionMarker |
| `WarRoomCylonThreatManager` | 1595 | in war_room, galactica_cic; listens to StoryMissionCompleted, ResourceMissionCompleted, NewRoundStarted; publishes CylonThreatChanged; 2 nested |
| `MissionMarker` | 1575 | in prefabs in shared assets; listens to StartTeamUpdates, ArticlesEnabledStateChanged, CylonThreatChanged |
| `TyliumReportPanel` | 1528 | extends `PanelBase3D`; in war_room; listens to NewMissionMarker |
| `ResupplyMunitionAction` | 1477 | extends `ActionBase`; in quorum_mission_1; listens to StartTeamUpdates, ExitInputContext; 1 nested |
| `MissionBriefingScoutingWidget` | 1428 | in war_room, galactica_cic |
| `SkillSelectWidget` | 1414 | in war_room, galactica_cic; 1 nested |
| `BlueprintAnnouncementAction` | 1364 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02; listens to ExitInputContext; 1 nested |
| `HoloInfoFinder` | 1324 | in war_room, galactica_cic; listens to FleetRemoved, FleetCreated; 3 nested |
| `MissionIndexTabWidget` | 1314 | in war_room, galactica_cic; listens to NewMissionMarker, RemovingMissionMarker, NewAudioLogMarker, RemovingAudioLogMarker; 2 nested |
| `WarRoomMusicManager` | 1310 | extends `MusicManagerBase`; in war_room, galactica_cic; 5 nested |
| `CylonThreatPanel` | 1230 | extends `PanelBase`; in war_room, galactica_cic |
| `StrategyIndexPanel` | 1229 | extends `PanelBaseAnimated`; in war_room, galactica_cic; listens to ShipCreated, ShipTransferred, FleetRemoved, FleetCreated +2; publishes UIChanged; 1 nested |
| `BlueprintAdvisorySuggestion` | 1189 | extends `AdvisorySuggestionBase`; in war_room |
| `TradeShipWidget` | 1161 | in war_room, galactica_cic |
| `NAOGBEIJMDF` | 1147 | officer generator |
| `ACAKPLDDHJP` | 1086 | colony helper |
| `NavigationNodeGraph` | 1061 | in war_room, galactica_cic; 1 nested |
| `ColonyStatusWidget` | 1034 | in war_room |
| `CampaignOptionsWidget` | 906 | in main_menu, main_menu_02 |
| `ShipRepairsAdvisorySuggestion` | 884 | extends `AdvisorySuggestionBase`; in war_room; 3 nested |
| `AACHFGJHEEG` | 814 | fleet generation |
| `HoloInfoSelector` | 801 | in war_room, galactica_cic; publishes HoloInfoSelected; 1 nested |
| `HoloInfoHoverWidget` | 738 | listens to HoloInfoHovered, HoloInfoSelected; publishes HoloInfoHovered |
| `BattleQueueItem` | 734 | 1 nested |
| `AudioLogMarkerManager` | 727 | in war_room, galactica_cic; publishes NewAudioLogMarker, RemovingAudioLogMarker |
| `KPHLGEPFHGH` | 710 | used by WarRoomInputContextSelectDestination, BattleQueuePanel, ShipListIndexWidget; 1 nested |
| `BattleQueueShipList` | 635 | in war_room, galactica_cic |
| `QuorumCounterWidget` | 634 | in war_room, galactica_cic; listens to StartTeamUpdates |
| `SkillInfoWidget` | 592 | in war_room, galactica_cic |
| `StrategyMainPanel` | 589 | extends `PanelBaseAnimated`; in war_room, galactica_cic |
| `ResupplySlotWidget` | 588 | extends `ShipInfoSlotWidget`; in battle |
| `BBFHBDAFNDG` | 584 | used by ManualPhotonViewAllocator, TutorialCompletionTracker, GiveTeamFTLCommandNode |
| `InitialFleetSetup` | 581 | in war_room, galactica_cic |
| `MissionIndexWidget` | 559 | extends `HoloInfoHoverWidget`; in war_room, galactica_cic |
| `HoloInfoHoverer` | 498 | in war_room, galactica_cic; listens to HoloInfoHovered; publishes HoloInfoHovered |
| `DaidalosBonusWidget` | 493 | in war_room, galactica_cic |
| `AnchorPoint` | 490 | in war_room, galactica_cic; 1 nested |
| `BattleQueueItemWidget` | 486 | in war_room, galactica_cic |
| `WarRoomDataTables` | 462 | campaign balance tables; in war_room, galactica_cic |
| `OfficerAdvisorySuggestion` | 411 | extends `AdvisorySuggestionBase`; in war_room |
| `PlanetPositioner` | 409 | in multiplayer_setup, skirmish_setup, survival_setup, battle |
| `TradeToColonyWidget` | 392 | in war_room, galactica_cic |
| `AnchorNavigationLine` | 390 | in war_room |
| `CodexSelectWidget` | 383 | in war_room, galactica_cic |
| `LJBFCDLMPLK` | 379 | used by HoloInfoFinder; struct |
| `AudioLogMarker` | 362 | in prefabs in shared assets |
| `WarRoomInputContextProcessBattleQueue` | 331 | extends `InputContextBase`; in war_room, galactica_cic |
| `CampaignSelectWidget` | 324 | in main_menu, main_menu_02 |
| `ImportedInfoWidget` | 317 | in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `WarRoomFunctionMenuPanel` | 298 | extends `PanelBase`; in war_room, galactica_cic |
| `NKDMJACAEKB` | 296 | used by PositionShipsPanel, BattleQueueGenerator, MissionBriefingPanel |
| `WarRoomCrewVeterencyWidget` | 288 | extends `CrewVeterencyWidgetBase`; in war_room, galactica_cic |
| `CylonAIGoalsAdvisorySuggestion` | 286 | extends `AdvisorySuggestionBase`; in war_room |
| `CylonMovementAdvisorySuggestion` | 283 | extends `AdvisorySuggestionBase`; in war_room |
| `CommanderData` | 276 | one officer in saved data |
| `BuildShipsAdvisorySuggestion` | 270 | extends `AdvisorySuggestionBase`; in war_room |
| `CylonThreatLogWidget` | 261 | in war_room, galactica_cic |
| `StatModifier` | 261 | struct |
| `ResourceMissionAdvisorySuggestion` | 256 | extends `AdvisorySuggestionBase`; in war_room |
| `BJNEBLFPIBA` | 253 | used by SkillSelectWidget, PromotionSelectWidget, TutorialHighlightObject; 1 nested |
| `AdvisorySuggestionBase` | 248 |  |
| `PlanetHazardRiskWidget` | 238 | in war_room, galactica_cic |
| `ColonyIconFactory` | 228 | in war_room, galactica_cic |
| `CommanderFaceData` | 223 |  |
| `ColoniesInNeedOfAidAdvisorySuggestion` | 222 | extends `AdvisorySuggestionBase`; in war_room |
| `WarRoomInputContextEconomyReport` | 221 | extends `WarRoomInputContextBase`; in war_room, galactica_cic |
| `QuorumAdvisorySuggestion` | 216 | extends `AdvisorySuggestionBase`; in war_room |
| `DaidalosBonus` | 178 | struct; 2 nested |
| `QuorumBoxWidget` | 178 | extends `HoloInfoHoverWidget` |
| `AllianceInfo` | 175 | struct |
| `WarRoomInputContextCommander` | 164 | extends `WarRoomInputContextBase`; in war_room, galactica_cic |
| `CodexDataTables` | 163 | in war_room, galactica_cic |
| `IKMNIKAIDBB` | 162 | used by MissionBriefingPanel, BlueprintSelectWidget, ShipInfoWidget |
| `WarRoomInputContextMissionBriefing` | 161 | extends `InputContextBase`; in war_room, galactica_cic |
| `WarRoomInputContextBlueprints` | 158 | extends `WarRoomInputContextBase`; in war_room, galactica_cic |
| `WarRoomInputContextBuildShips` | 158 | extends `WarRoomInputContextBase`; in war_room, galactica_cic |
| `HoloInfoDetectClick` | 157 | in war_room, galactica_cic |
| `DynamicActivityDescription` | 153 | struct |
| `WarRoomInputContextFunctionMenu` | 151 | extends `WarRoomInputContextBase`; in war_room, galactica_cic |
| `WarRoomInputContextSimulation` | 136 | extends `InputContextBase`; in war_room, galactica_cic |
| `ActivityFeedInfo` | 116 | struct |
| `RPCounter` | 109 | extends `AnimatedCounter`; in war_room, galactica_cic; listens to ReqPointsChanged |
| `TyliumCounter` | 109 | extends `AnimatedCounter`; in war_room, galactica_cic; listens to TyliumChanged |
| `ImportInfoItemWidget` | 107 | in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `HologramEffect` | 90 | extends `PostEffectsBase` |
| `MissionIconFactory` | 89 | in war_room, galactica_cic |
| `CaptainSkill` | 88 | struct; 1 nested |
| `FlagRotator` | 88 |  |
| `ResourceMissionObjectiveData` | 88 | 2 nested |
| `ColonyTylium` | 84 | struct |
| `ColonyPopulationInfo` | 82 | struct |
| `BlueprintMunitionUnlock` | 79 | extends `CHDPKHPONLG<LJPOLGLDKBA>` |
| `BlueprintShipUnlock` | 79 | extends `CHDPKHPONLG<NDBFKAOICBG>` |
| `BlueprintSquadronUnlock` | 79 | extends `CHDPKHPONLG<MEAAHENKKPG>` |
| `Skill` | 78 | struct |
| `CylonThreatModifiers` | 53 | struct |
| `WarRoomInputContextBase` | 42 | extends `InputContextBase` |
| `ResourceMissionData` | 32 |  |
| `ACDMIEEEMCJ` | 26 |  |
| `MissionRewardsExtra` | 25 | 1 nested |
| `ColonyStatus` | 14 |  |
| `StoryMissionInfo` | 14 | struct; 2 nested |
| `WarRoomInputContextHideUI` | 13 | extends `WarRoomInputContextBase` |
| `BlueprintCampaignInfo` | 7 |  |
| `BlueprintDiscountInfo` | 7 |  |
| `BlueprintInfo` | 7 |  |
| `BuildShipQueueItem` | 7 |  |
| `CampaignOptions` | 7 |  |
| `CampaignStateInfo` | 7 |  |
| `ColonyIconFactoryTypeData` | 7 |  |
| `FleetModelFactory` | 7 | extends `ObjectFactoryBase<FleetModelTypeData,NDBFKAOICBG>`; in war_room, galactica_cic |
| `FleetModelTypeData` | 7 | extends `ObjectFactoryTypeData<NDBFKAOICBG>` |
| `InitialCommanderSetup` | 7 | in war_room, galactica_cic |
| `LeadershipIntervalForDifficulty` | 7 |  |
| `ResupplyCostsForDifficulty` | 7 |  |
| `StoryMissionRewardsExtra` | 7 |  |
| `ACNFPAIJCOL` |  | enum: Capital, Munition, Squadron, Battlestar |
| `ALKKEAENNKB` |  | enum: Tylium, RequisitionPoints, CylonThreat |
| `AllianceGainsAndLoses` |  | struct |
| `AllianceStatus` |  | struct; 1 nested |
| `AllianceStatusDescription` |  | struct |
| `AudioLogInfo` |  | struct |
| `BAGKNLCJHDA` |  | enum: None, Hacking, Gunship, Carrier, Cruiser, Basestar |
| `CMDNJNALCMK` |  | used by BattleQueuePanel; struct |
| `CodexDataBlock` |  | struct |
| `ColonyActivityDescription` |  | struct |
| `ColonyCatgeory` |  | struct |
| `CommandSkill` |  | struct |
| `CommanderColonyFleetSpecInfo` |  | struct |
| `CommanderColonyOriginInfo` |  | struct |
| `CommanderSpawnInfo` |  | struct; 1 nested |
| `DDODCGAHHJG` |  | enum: Easy, Normal, Hard, ExtraHard |
| `DPOJFMJDBOE` |  | enum: None, Deadlock1, Deadlock2, Deadlock3, Deadlock4, BrokenAlliance1 … (7) |
| `DaidalosBonusCategory` |  | struct |
| `DamageModifierValues` |  | struct |
| `DefenceFactorValues` |  | struct |
| `EAMANNMIMLO` |  | enum: TyliumFromFortified, Leadership, XPGain, PitchControl, YawControl, MaxSpeed … (21) |
| `EKFPDOHIFMG` |  | enum: Type1, Type2, Type3 |
| `ELDMEJCGPEH` |  | enum: None, Alpha, Beta, Gamma, Delta |
| `EODMJJEPBNL` |  | enum: Male, Female, Robot |
| `FCCDKBHGPFO` |  | enum: Daidalos, Galactica |
| `FDINMFBDPPG` |  | enum: None, Caprica, Gemenon, Tauron, Picon, Virgon … (13) |
| `GODMLLCBJAN` |  | enum: None, CommandPoint, FleetGroup, Captain |
| `IELLCACJPOC` |  | enum: StoryMission, ResourceMission, CampaignRandomEncounter, MultiplayerSkirmish_PvP, MultiplayerSkirmish_CoOp, SingleplayerSkirmish … (8) |
| `JDNNDNGDGDM` |  | enum: Short, Medium, Long |
| `JHMGJIFJOJB` |  | enum: Locked, Available, Purchased, Unavailable |
| `LGDOIPCNEJI` |  | enum: None, SupplyCosts, TyliumFromFortified, CommanderPromotionCosts, ShipBuildCosts, BlueprintCosts … (12) |
| `LJPOLGLDKBA` |  | enum: None, ColonialGuidedBallistic, CylonGuidedBallistic, ColonialTorpedo, CylonTorpedo, ColonialArmourPiecer … (31) |
| `LMBMMJKKJCF` |  | enum: Undefined, EliminateAllTargets, Patrol, Escort, AttackSingleTarget, Defend … (19) |
| `MEAAHENKKPG` |  | enum: None, ColonialViperMk1Squadron, ColonialViperMk2Squadron, ColonialRaptorSquadron, ColonialSweeperSquadron, ColonialAssaultRaptorSquadron … (22) |
| `MissionRewards` |  | struct |
| `NDBFKAOICBG` |  | enum: None, ColonialBattlestarJupiter, ColonialBattlestarArtemis, ColonialCarrierAtlas, ColonialCruiserRanger, ColonialAssualtAmazon … (68) |
| `NLACPOELCPH` |  | enum: FleetPoints, ModelViewer, SizeClass, Speed, TurnRate, MunitionReloadRate … (10) |
| `NNKFACMLCMM` |  | enum: Deadlock, Quorum, SinAndSacrifice, GalacticaRebirth, GhostFleet, Armistice |
| `OEIEMJHJKGM` |  | enum: Initialising, Planning, CommandExecution, GeneratingBattles, ResolveBattles |
| `PGPDKABPPIM` |  | enum: None, Season1, Season2 |
| `PLHBAHKLIML` |  | enum: Ship, Munition, Squadron |
| `PartneredColonyGroup` |  | struct |
| `ResupplyTimeForSupplyType` |  | struct |
| `RewardUnitType` |  | struct |
| `StarColony` |  | struct |
| `StatModifierList` |  | struct |
| `StoryMissionRewards` |  | struct |
| `StrategyAISettings` |  | struct |
| `SystemActivityDescription` |  | struct |
| `ThreatDifficultyTiers` |  | struct |
| `TradeInfo` |  | struct |
| `WarRoomRepairsInfo` |  | struct |
| `WinPowerBaseValues` |  | struct |

## Campaign: script actions

| Type | IL | Notes |
|---|---:|---|
| `PlayCinematicSequenceCampaignAction` | 1808 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02; 1 nested |
| `TransferGhostFleetCampaignAction` | 1173 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `AddStoryMissionCampaignAction` | 777 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `ChangeAnchorPointCampaignAction` | 641 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `WaitForEventCampaignAction` | 451 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02; listens to ScenarioClosing, StoryMissionCompleted; 1 nested |
| `ChangeCampaignFlagsCampaignAction` | 408 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02; 1 nested |
| `RemoveFleetCampaignAction` | 398 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `PlayCameraAnimationCampaignAction` | 385 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02; 1 nested |
| `LoadWarroomCampaignAction` | 302 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `RemoveShipCampaignAction` | 269 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `AddAudioLogCampaignAction` | 229 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `RemoveAudioLogCampaignAction` | 176 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `LoadMainMenuCampaignAction` | 173 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `CampaignActionBase` | 145 |  |
| `CampaignActionSet` | 136 | in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `WaitForWarroomReadyCampaignAction` | 92 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `SetRetreatOverrideCampaignAction` | 68 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `RemoveOfficerRecruitsCampaignAction` | 66 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `FinishCampaignCampaignAction` | 59 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02; publishes CampaignCompleted |
| `SetAIDestinationOverrideCampaignAction` | 55 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `RemoveResourceMissionsCampaignAction` | 44 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `EndTurnCampaignAction` | 34 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `NextActionSetCampaignAction` | 33 | extends `CampaignActionBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `ChangeCylonAICampaignAction` | 7 | extends `CampaignActionBase` |

## Data tables and factories

| Type | IL | Notes |
|---|---:|---|
| `GameData` | 1789 | persistent session state; in 17 scenes; publishes ChangeUILanguage; 1 nested |
| `TurnEcononyData` | 977 | 3 nested |
| `DummyData` | 862 | in battle; listens to ShipAppeared; 2 nested |
| `AssetBundleObjectFactoryTypeData`1` | 592 | 2 nested |
| `CollidableInfo` | 531 | in 80 scenes; listens to StartSimulation, EndSimulation, Tick |
| `AssetBundleObjectFactoryBase`2` | 423 |  |
| `ProjectionFactory` | 403 | extends `ObjectFactoryBase<ProjectionFactoryTypeData,NDBFKAOICBG>`; in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `ProjectionMaterialInfo` | 247 |  |
| `FXFactory` | 223 | extends `ObjectFactoryBase<FXFactoryTypeData,HOEKCCMCILH>`; in battle |
| `PointedAtGameObjectInfo` | 183 |  |
| `RadiusInfo` | 95 | in prefabs in shared assets |
| `VisualiserFactory` | 94 | in battle |
| `EvacueeInfo` | 55 |  |
| `ParticleSystemSnapshotData` | 40 |  |
| `ProcessingPowerModifierInfo` | 40 |  |
| `CoOpFleetBuildData` | 22 | extends `FleetBuildData`; in multiplayer_setup |
| `CommandNotificationInfo` | 21 | 1 nested |
| `WayPointInfo` | 14 |  |
| `AoEInfo` | 7 |  |
| `AttachmentInfo` | 7 |  |
| `CharacterInfo` | 7 |  |
| `CylonRankEffectInfo` | 7 |  |
| `DeathAnimationInfo` | 7 |  |
| `FXFactoryTypeData` | 7 | extends `ObjectFactoryTypeData<HOEKCCMCILH>` |
| `LoadingScreenHintInfo` | 7 |  |
| `ProjectionFactoryTypeData` | 7 | extends `ObjectFactoryTypeData<NDBFKAOICBG>` |
| `ScoreMultiplierPerDifficultyInfo` | 7 |  |
| `StoredGalleryInfo` | 7 |  |
| `ArmamentInfo` |  | struct |
| `CelestialBodyInfo` |  | struct |
| `CylonSystemProcessesInfo` |  | struct |
| `ExcitingEventInfo` |  | struct |
| `FocusFireInfo` |  | struct |
| `GraphicsOptionData` |  | struct; 1 nested |
| `IGLJHFOJJPA` |  | enum: Generic, SeasonOne, SeasonTwo |
| `JammingPenaltyInfo` |  | struct |
| `KHDCJEMLPLM` |  | enum: Static, Dynamic |
| `NewShipStatData` |  | struct |
| `PHAMMDHEOPJ` |  | enum: GraphicsPreset, ScreenResolution, AntiAliasing, TextureQuality, ModelQuality, VSync … (7) |
| `PersistentDamageData` |  | struct |
| `StoredReplayInfo` |  | struct |

## Debug and test

| Type | IL | Notes |
|---|---:|---|
| `PhotoMode` | 8467 | in battle; listens to CameraTargetChanged; publishes StartPhotoMode, EndPhotoMode; 9 nested |
| `BL.Debugging.AutoPlayerResourceUsageBase` | 3523 | 1 nested |
| `ScreenshotTool` | 3125 | 5 nested |
| `PhotoModePanel` | 1357 | extends `PanelBase`; in battle; 3 nested |
| `DHNMKJBOMNL` | 1260 | used by RuntimeTestRunner; 5 nested |
| `AutoplayerResourceUsageBSG` | 1110 | extends `AutoPlayerResourceUsageBase`; in _startup |
| `RuntimeTestRunner` | 894 |  |
| `SceneLoader` | 821 |  |
| `character_test` | 601 |  |
| `BL.Debugging.MemoryLogger` | 600 | in _startup |
| `ScreenshotToolMissile` | 589 |  |
| `FileTrackerBase`1` | 470 |  |
| `FPSCounter` | 430 |  |
| `AutoWinBattle` | 421 | in auto_win; publishes ScenarioClosing; 1 nested |
| `ScreenshotToolTurret` | 395 |  |
| `ScreenshotToolMissileLauncher` | 389 | 1 nested |
| `ScreenshotPreviewPanel` | 383 | extends `PanelBase`; in main_menu, battle, main_menu_02; 1 nested |
| `AutoSelectOnHoverGamepad` | 358 | in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `BL.Debugging.LDGINGCKFCD` | 334 | used by LoadingScreen, WarRoomManager; 2 nested |
| `test_planets` | 329 | 1 nested |
| `JLPNFFIGEPH` | 296 | extends `HHLDFPHIBEM<Queue<Int32>>`; 1 nested |
| `LHKAPPBNLDI` | 296 | extends `HHLDFPHIBEM<Stack<Int32>>`; 1 nested |
| `NCDBBGDLMNO` | 292 | extends `HHLDFPHIBEM<FBMNPEPBGBC<Nullable<TimeSpan>>>`; 1 nested |
| `BEKMJDLHDMC` | 283 | extends `HHLDFPHIBEM<FBMNPEPBGBC<Nullable<DateTimeOffset>>>`; 1 nested |
| `IBLAEJKPMFM` | 283 | extends `HHLDFPHIBEM<FBMNPEPBGBC<Nullable<DateTime>>>`; 1 nested |
| `GAAHLNBFGJC` | 259 | extends `HHLDFPHIBEM<List<Type>>`; 1 nested |
| `HLMHIJFOJLE` | 258 | extends `HHLDFPHIBEM<IDictionary<Int32,Int32>>`; 1 nested |
| `ExampleWheelController` | 231 | 1 nested |
| `FPPEEOLLFBB` | 219 | extends `HHLDFPHIBEM<IDictionary<String,Int32>>`; 1 nested |
| `PDDFHNEDEEK` | 207 | extends `HHLDFPHIBEM<IDictionary<String,String>>`; 1 nested |
| `AutoPlayerOptions` | 182 | 1 nested |
| `ScreenshotCameraFlythroughAgent` | 168 | extends `CameraControlBase` |
| `testinput` | 144 |  |
| `DebugSessionRecorder` | 130 | listens to CommandCreated; 4 nested |
| `DebugHelper` | 126 |  |
| `MousePositionExample` | 125 |  |
| `ScreenshotMissileOptions` | 109 |  |
| `DetectMonobehaviourMethods` | 101 |  |
| `DevConsolePanel` | 92 | extends `PanelBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02; 1 nested |
| `MNOKCGDKLHM` | 91 | used by ScreenshotToolMissileLauncher |
| `ScreenshotPlanetButtonWidget` | 89 |  |
| `AutoSelectOnHoverMouse` | 78 | in battle |
| `NavTest` | 46 |  |
| `AutoErrorDetectorBase` | 44 |  |
| `cue_test` | 42 |  |
| `ScreenshotButtonWidget` | 35 |  |
| `ScreenshotMapButtonWidget` | 35 |  |
| `ScreenshotShipButtonWidget` | 35 |  |
| `AutoPlayer` | 22 | in _startup; 1 nested |
| `HHLDFPHIBEM` | 22 | used by RuntimeTestRunner; 1 nested |
| `FBMNPEPBGBC` | 21 |  |
| `AutoErrorDetectorBSG` | 14 | extends `AutoErrorDetectorBase`; in _startup |
| `TestCompression` | 9 |  |
| `RemoteLogger` | 8 | in _startup |
| `DebugQuadrants` | 7 |  |
| `DevConsole` | 7 | in war_room, galactica_cic |
| `PhotoModeFlashEffectPanel` | 7 | extends `PanelBase`; in battle |
| `ProfilerStatsDisplay` | 7 | in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `AutoResolveInfo` |  | struct |
| `FAHENLDMEOL` |  | used by RuntimeTestRunner |
| `MGBAAJEPPLC` |  | enum: Sun, Caprica, Gemenon, Tauron, Picon, Virgon … (27) |
| `PBEEGOFFDBD` |  | struct |

## Foundation

| Type | IL | Notes |
|---|---:|---|
| `BL.Foundation.AEKKGDJGFBK` | 1444 | used by ControllerValues, CameraBase, DetectGamepadButtonHeld |
| `BL.Foundation.FPSManager` | 1429 | in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `BL.Foundation.LODGroup` | 1420 | in 64 scenes; 1 nested |
| `BL.Foundation.PIHEOJNHCED` | 1208 | used by CameraBase, ControllerValues, DetectGamepadButtonHeld |
| `BL.Foundation.GameEvents` | 1207 | the event bus |
| `BL.Foundation.ACJBOMDOGHD` | 1202 | used by CameraBase, ControllerValues, DetectGamepadButtonHeld |
| `BL.Foundation.MonoBehaviourEx` | 1031 | base class of almost every game component |
| `PriorityQueue`2` | 1027 | 1 nested |
| `BL.Foundation.IAJFAPPPNII` | 999 | used by CameraBase, ControllerValues, DetectGamepadButtonHeld |
| `BL.Foundation.ObjectPool` | 922 | in battle; 2 nested |
| `BL.Foundation.Lines` | 920 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `ShipInfoEventProxy` | 871 | in battle; listens to StartSimulation, EndSimulation, StartTeamUpdates, FightersLaunched +6 |
| `ForceEventProxy` | 734 | in battle; listens to StartSimulation, EndSimulation, BattleComplete, Tick +2 |
| `CommandIconWidgetEventProxy` | 569 | in battle; listens to AssetDestroyed, StartSimulation, DestructableSelected, CommandCreated +1 |
| `BattleCommandVisualiserEventProxy` | 551 | in battle; listens to StartSimulation, StartReplay, EndReplay, DestructableSelected +1 |
| `SquadronPrepBarWidgetEventProxy` | 475 | in battle; listens to StartSimulation, StartReplay, EndReplay, CommandRemoved |
| `MissileEventProxy` | 457 | in battle; listens to StartSimulation, EndSimulation, BattleComplete, StartReplay +1 |
| `MiscPrefabs` | 422 | in multiplayer_setup, skirmish_setup, survival_setup, battle |
| `BL.Foundation.GizmosEx` | 355 | in battle; 1 nested |
| `BL.Foundation.ObjectFactoryBase`2` | 335 | base for enum-keyed prefab factories |
| `TimedDestroy` | 328 | in prefabs in shared assets; 2 nested |
| `BL.Foundation.Singleton`1` | 321 |  |
| `StartEndReplayEventProxy` | 321 | in battle; listens to StartReplay, EndReplay |
| `StartEndSimulationEventProxy` | 321 | in battle; listens to StartSimulation, EndSimulation |
| `BL.Foundation.Lifetime` | 305 | in prefabs in shared assets; listens to Tick |
| `BL.Foundation.OAECGIKKJED` | 301 | used by MissionGenerator, FleetChatterAgent, EvacuateDaidalosObjectiveNode |
| `RecordableEventProxy` | 287 | in battle; listens to Tick, NewBattleRound |
| `BL.Foundation.DataTableBase`2` | 279 | base for enum-keyed data tables |
| `DestructableSelectedEventProxy` | 270 | in battle; listens to DestructableSelected |
| `MissileMapIndicatorEventProxy` | 268 | in battle; listens to EnterInputContext, ExitInputContext |
| `BattleCompleteEventProxy` | 261 | in battle; listens to BattleComplete |
| `TickEventProxy` | 254 | in battle; listens to Tick |
| `ScenarioStartingEventProxy` | 251 | in battle; listens to ScenarioStarting |
| `BL.Foundation.HJCDMMPFPNI` | 229 | used by ShipProjection, ObjectivesAgent, ShipPCMCommandVisualiser |
| `BL.Foundation.FCHCOEEHOII` | 145 | used by FleetChatterAudioSource, TooltipWidget, PredictiveAuguryAction; 2 nested |
| `BL.Foundation.MKHFBGBOJBF` | 142 | used by ShipStatsManager, NetworkedShipSyncManager, ShipInfo |
| `BL.Foundation.EventReceiverBehaviour` | 119 | base for components that listen to the bus |
| `BL.Foundation.GOPFDBALPFP` | 106 | used by GamepadAutoscroll |
| `SpawnEventProxy` | 101 | in prefabs in shared assets |
| `BL.Foundation.FFAFMFNGACG` | 96 | used by CylonSubsystemProcessorModule, ShipStatsManager, ShipInfoPanel |
| `BL.Foundation.HPJMIHIEOPL` | 96 | used by NetworkedShipSyncManager, BattleTooltipWidget, ArmourInfo |
| `TimedDeactivate` | 88 | in prefabs in shared assets |
| `BL.Foundation.CMJAEAIKPLM` | 82 | used by CameraRotateAgent, Cursor3D, StandaloneInputModuleExtended |
| `BL.Foundation.PDBCOMIFFPH` | 73 | payload of AssetDestroyed (attacker, asset, cause) |
| `BL.Foundation.HNDNAIHCJLL` | 67 | used by DestructableAssetInfo, NetworkedDestructableSyncManager, BattleTooltipWidget |
| `BL.Foundation.MPFHDDFPBMN` | 67 | used by Firewall, HackAchievement, BattleBarkAgent; 1 nested |
| `BL.Foundation.HHHAADKDJFH` | 52 | used by FogOfWarAgent, BattleBarkAgent, FleetChatterAgent |
| `BL.Foundation.DIGOCIIGEEE` | 51 | used by NetworkedShipSyncManager, ShipInfoPanel, ShipInfo |
| `BL.Foundation.MMLMPBAGAHH` | 51 | used by ShipStatsManager, NetworkedShipSyncManager, CylonSubsystemProcessorModule |
| `BL.Foundation.BNAPCBFDEBG` | 37 | used by Missile, NetworkedMissileSyncManager |
| `BL.Foundation.FNACMKFHCJC` | 37 | used by FighterSquadron, Boardable, ShipStalk |
| `BL.Foundation.IDKHBEOACHC` | 31 | used by TutorialManager |
| `BL.Foundation.EventReceiverNetworkBehaviour` | 30 |  |
| `BL.Foundation.FODMHAHJJJJ` | 29 | used by WeaponInfo, ShipStatsManager |
| `PriorityQueueItem`2` | 29 | struct |
| `BL.Foundation.POBMJFMOFOO` | 28 | extends `HLAAHPPEHNF` |
| `BL.Foundation.GOAOEHLBIHE` | 23 | used by Missile |
| `BL.Foundation.FLJLGBHKHJJ` | 22 | used by BattleManager, AIOverlord, ShipStalk |
| `BL.Foundation.HKBPFFJDONA` | 22 | used by BattleManager, ShipSelectorPanel, BattleShipSelectorAgent |
| `BL.Foundation.BBKODONCCID` | 14 | used by TutorialTrigger |
| `BL.Foundation.ACHEIHJFNPC` | 7 |  |
| `BL.Foundation.AFNNPLBLCIN` | 7 | extends `HLAAHPPEHNF` |
| `BL.Foundation.BIJPNHOENMB` | 7 | used by ShipInfo |
| `BL.Foundation.DFJGHEHLCCO` | 7 | used by SubSystemBase |
| `BL.Foundation.DPJEMMILFGO` | 7 |  |
| `BL.Foundation.DataTableObject`1` | 7 |  |
| `BL.Foundation.EJIAEOFMHEL` | 7 | extends `HLAAHPPEHNF` |
| `BL.Foundation.FAAHHMIIMKH` | 7 | used by WarRoomManager |
| `BL.Foundation.FBCPFOJPMPI` | 7 | used by MissileManager |
| `BL.Foundation.FOJLNPPPKLK` | 7 | used by SendTabChangedGameEvent |
| `BL.Foundation.GKGIBOJONMO` | 7 |  |
| `BL.Foundation.HHCGHGMGFPL` | 7 | extends `Attribute` |
| `BL.Foundation.HLAAHPPEHNF` | 7 | extends `Attribute` |
| `BL.Foundation.KADBHLADDJH` | 7 | used by Dialogue |
| `BL.Foundation.KDAFNAKEBPA` | 7 | extends `HLAAHPPEHNF` |
| `BL.Foundation.KGPPHAAGAOL` | 7 |  |
| `BL.Foundation.KMBKMPCALPO` | 7 | extends `HLAAHPPEHNF` |
| `BL.Foundation.KPFDOJKDIHL` | 7 | used by ActionMenu |
| `BL.Foundation.KPKJFDGFMCF` | 7 | extends `HLAAHPPEHNF` |
| `BL.Foundation.LAEGJNFLCLF` | 7 | used by RetreatAgent |
| `BL.Foundation.LCMNGPIGNBA` | 7 | used by WarRoomManager |
| `BL.Foundation.MEKIMFNDEDP` | 7 | extends `HLAAHPPEHNF` |
| `BL.Foundation.MHHBILHCGHD` | 7 | used by CampaignState |
| `BL.Foundation.MHOECJILPJK` | 7 | used by ControllableSatellite |
| `BL.Foundation.NKOOAFMKEGL` | 7 | used by Missile |
| `BL.Foundation.NPDLKIAOCMD` | 7 | used by Missile |
| `BL.Foundation.OBBDLKCFMKG` | 7 |  |
| `BL.Foundation.OEDNBOBBCFE` | 7 | extends `HLAAHPPEHNF` |
| `BL.Foundation.OFIDIJLAFGO` | 7 | extends `HLAAHPPEHNF` |
| `BL.Foundation.OGGPJHPMNLC` | 7 | used by BlueprintsPanel |
| `BL.Foundation.ObjectFactoryTypeData`1` | 7 |  |
| `BL.Foundation.ACMKEOOAIHD` |  | enum: Other, Ballistics, Munitions, Flak, Collision, ProximityDetonation |
| `BL.Foundation.BGBMODANNFJ` |  | enum: Left, Right |
| `BL.Foundation.BMNGGPIGHLI` |  | enum: Button0, Button1, Button2, Button3, LeftStickClick, RightStickClick … (10) |
| `BL.Foundation.CELGPNELNBA` |  | used by CameraBase, ControllerValues, DetectGamepadButtonHeld |
| `BL.Foundation.CPPMIBLDIBC` |  |  |
| `BL.Foundation.HMFMLKKCBDN` |  | enum of every bus event |
| `BL.Foundation.IPBCADEKGHM` |  | enum: Up, Down, Left, Right |
| `BL.Foundation.JLMHMBJLDOH` |  | used by ObjectPool |
| `BL.Foundation.KBEPCPKCKAM` |  |  |
| `BL.Foundation.NHKIMJOLGDC` |  | used by GameEvents |
| `BL.Foundation.PAPBDJEMGDD` |  | enum: None, Info, Warning, Error |

## Input

| Type | IL | Notes |
|---|---:|---|
| `GamepadActionMenuPrompts` | 3419 | in battle; listens to ShipPostureChanged, ActionMenuOpened; publishes ShipPostureChanged; 1 nested |
| `BattleInputContextChooseAction` | 3165 | extends `BattleInputContextBase`; in battle; listens to DestructableSelected; publishes UIChanged, DestructableSelected, ShipToggleMultiSelect |
| `BattleInputContextOverheadMap` | 2951 | extends `BattleInputContextBase`; in battle; publishes DestructableSelected; 1 nested |
| `KeyManager` | 2230 | in 8 scenes; 10 nested |
| `InputManagerBattle` | 1851 | extends `InputManagerBase`; in battle; publishes RequestEndTurn, DestructableSelected |
| `BattleInputContextChooseRepairSubsystem` | 1767 | extends `BattleInputContextBase`; in battle |
| `BattleInputContextChooseTargetSubsystem` | 1656 | extends `BattleInputContextBase`; in battle; publishes DestructableSelected; 1 nested |
| `SelectPanelOnGamepadButton` | 1456 | in war_room, galactica_cic; listens to UISelectedObjectChanged; 3 nested |
| `BattleInputContextChooseTarget` | 1449 | extends `BattleInputContextBase`; in battle; publishes DestructableSelected |
| `BattleInputContextCylonSystemProcesses` | 1424 | extends `BattleInputContextBase`; in battle; publishes ShipSubsystemPowerChanged |
| `BattleInputContextShipDestination` | 1381 | extends `BattleInputContextBase`; in battle; publishes UnitMovementCommandComplete, UnitYawPitchControlComplete; 1 nested |
| `BattleInputContextChoose3DLocation` | 1296 | extends `BattleInputContextBase`; in battle |
| `BattleInputContextTargetBase` | 1217 | extends `BattleInputContextBase`; publishes DestructableSelected; 1 nested |
| `KeyRemappingPanel` | 1198 | in 7 scenes |
| `BattleInputContextChooseMultiTarget` | 1157 | extends `BattleInputContextTargetBase`; in battle |
| `BattleInputContextChooseFlakLocation` | 1052 | extends `BattleInputContextBase`; in battle |
| `ShipMovementGamepadPrompts` | 982 | in battle; listens to EnterInputContext, ChangeControlScheme, DestructableSelected; 1 nested |
| `BattleInputContextReplay` | 953 | extends `BattleInputContextBase`; in battle |
| `ControllerValues` | 919 | in main_menu, main_menu_02 |
| `GamepadAutoscroll` | 744 | in 9 scenes; 1 nested |
| `BattleInputContextPostBattle` | 742 | extends `BattleInputContextBase`; in battle; publishes PostBattleTick, PostBattleTickComplete; 1 nested |
| `BattleInputContextChooseTargetQuadrant` | 729 | extends `BattleInputContextTargetBase`; in battle |
| `BattleInputContextShipMenu` | 701 | extends `BattleInputContextBase`; in battle |
| `GGDJPCBFAEK` | 653 | used by BattleManager, BattleInputContextChooseTargetSubsystem, BattleInputContextTargetBase |
| `BattleInputContextSimulation` | 617 | extends `BattleInputContextBase`; in battle |
| `BattleInputContextDirectCommand` | 600 | extends `InputContextBase`; in battle |
| `InputContextSaveGame` | 568 | extends `InputContextBase`; in war_room, battle, galactica_cic |
| `WindowSelectionIndicator` | 553 | in 9 scenes; 1 nested |
| `BattleInputContextChoose3DMultiLocation` | 518 | extends `BattleInputContextBase`; in battle |
| `InputManagerBase` | 517 | input context state machine; publishes UIChanged; 1 nested |
| `BattleInputContextChooseTargetMunition` | 428 | extends `BattleInputContextTargetBase`; in battle |
| `KeyRemappingWidget` | 419 | in 7 scenes |
| `GamepadShipSelectionWidget` | 411 | in battle |
| `FadeInMenuOnGamepadButton` | 374 | in 11 scenes |
| `InputManagerMPSetup` | 364 | extends `InputManagerBase`; in multiplayer_setup; 1 nested |
| `InputContextOptions` | 322 | extends `InputContextBase`; in war_room, battle, galactica_cic |
| `BattleInputContextTurretTargeting` | 283 | extends `BattleInputContextBase`; in battle |
| `ConsoleButtonImageFactory` | 266 | in 20 scenes |
| `DisableButtonIfInputContext` | 265 | listens to EnterInputContext |
| `DetectGamepadButtonPressed` | 243 | in 7 scenes |
| `BattleInputContextDisconnected` | 236 | extends `BattleInputContextBase`; in battle; publishes RequestEndTurn |
| `GamepadRightStickScroll` | 221 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, galactica_cic |
| `BattleInputContextSyncCommands` | 219 | extends `BattleInputContextBase`; in battle |
| `BattleInputContextFunctionMenu` | 195 | extends `InputContextBase`; in battle |
| `ConsoleTextureQualitySetup` | 176 | in battle; listens to ScenarioStarting |
| `InputContextBase` | 166 | one input mode; publishes EnterInputContext, ExitInputContext |
| `ActivateOnInputContext` | 139 | in war_room, battle, galactica_cic; listens to EnterInputContext |
| `BattleInputContextPositionShip` | 131 | extends `BattleInputContextBase`; in battle |
| `InputManagerWarRoom` | 94 | extends `InputManagerBase`; in war_room, galactica_cic |
| `BattleInputContextPrePlanning` | 86 | extends `BattleInputContextBase`; in battle |
| `UIToggleOnGamepadButtonPress` | 78 | in battle |
| `IDICKIJLAFF` | 75 | used by InputManagerBattle; struct |
| `BattleInputContextBase` | 45 | extends `InputContextBase` |
| `APJJJHMLNCG` | 7 | used by BattleInputContextChooseFlakLocation |
| `InputContextData` | 7 |  |
| `ADEMJMJBKOI` |  | used by BattleInputContextChoose3DLocation |
| `BHNOFHMPBFG` |  | enum: MouseAndKeyboard, Gamepad |
| `CBLMKLIJECF` |  | used by BattleInputContextChooseTargetQuadrant |
| `ConsoleButtonImageData` |  | struct |
| `DBDLDCDGPPH` |  | used by BattleInputContextChoose3DMultiLocation |
| `DFBKGHPFKEK` |  | used by BattleInputContextChooseMultiTarget |
| `EADOOGHLDFO` |  | used by BattleInputContextChooseTargetMunition |
| `ECPLEPGAKKH` |  | enum: None, Hover, LeftClick, RightClick, LeftStartDrag |
| `FBJNDNDGFCA` |  | enum: None, CameraForward, CameraBackward, CameraLeft, CameraRight, ZoomIn … (61) |
| `FEHMNJFCLOI` |  | enum: None, ChooseAction, FunctionMenu, Simulation, Options, SaveGame … (67) |
| `IOELPDOJADA` |  | used by BattleInputContextChooseTarget |
| `KCOPNHKEKEC` |  | used by BattleInputContextChooseFlakLocation |
| `KFCEEMJEEJM` |  | used by BattleInputContextChooseTargetSubsystem |
| `PKAOIKKHCCO` |  | enum: None, WarRoom, BattleCommandAny, BattleCommandCapitalOnly, BattleCommandSquadronOnly, BattleReplayOnly … (8) |

## Multiplayer

| Type | IL | Notes |
|---|---:|---|
| `NetworkedGameManager` | 13793 | multiplayer session and RPCs; extends `PunBehaviour`; in _startup; listens to StartTeamUpdates, BattleComplete, Tick, ShipBoarded +1; publishes BattleComplete, NetworkMatchListUpdated, JoinRoomFailed; 12 nested |
| `NetworkedShipSyncManager` | 8079 | host to client ship state; extends `PunBehaviour`; in _startup; listens to ShipDamaged, StartTeamUpdates, Tick, ShipSubSystemDamagedDirectly +5; 11 nested |
| `CBIFPCNHLMI` | 4689 | used by NetworkedGameManager, PlayerRoomIndexing, PhotonHandler; 1 nested |
| `NetworkedMissileSyncManager` | 3824 | extends `PunBehaviour`; in _startup; listens to MissileLaunched, MissileDetonate, BattleComplete, Tick +3; 5 nested |
| `DFFEDICDMFE` | 3351 | used by NetworkedGameManager, SurvivalModeTracker, PlayerProfilePanel |
| `MPChatPanel` | 2599 | extends `PanelBase`; in battle; 1 nested |
| `MultiplayerWinByForfeit` | 2371 | in _startup; publishes RequestEndTurn, MultiplayerReconnected; 2 nested |
| `MultiplayerStatusPanel` | 1606 | extends `PanelBase`; in battle |
| `NetworkedSquadronSimulationSyncManager` | 1519 | extends `PunBehaviour`; in _startup; listens to StartSimulation, Tick; 2 nested |
| `MatchMakingManager` | 1412 | extends `PunBehaviour`; in multiplayer_setup; publishes MultiplayerReady |
| `NetworkedDestructableSyncManager` | 1349 | extends `PunBehaviour`; in _startup; listens to AssetDestroyed, Tick, AssetDamaged; 2 nested |
| `MPSetupInputContextPublicLobby` | 1280 | extends `InputContextBase`; in multiplayer_setup; listens to NetworkMatchListUpdated; 1 nested |
| `NetworkCullingHandler` | 1253 |  |
| `MultiplayerBoundaryManager` | 1181 | in _startup; listens to EndSimulation, StartReplay, EndReplay |
| `PMFPPPJHJMH` | 1165 | used by NetworkedGameManager, SurvivalModeTracker, PlayerProfilePanel |
| `CIDJLMNKPON` | 1033 |  |
| `OENBNONHBHG` | 1025 | used by NetworkedGameManager, PlayerRoomIndexing, PhotonView |
| `FOFOBGCPDLK` | 929 | used by PhotonTransformView |
| `MPSDTest` | 915 | 2 nested |
| `HNDGCKJBNMH` | 824 | used by NetworkedGameManager, MPSetupInputContextPublicLobby, PreGamePanel |
| `NetworkedControllableSatelliteSyncManager` | 796 | extends `PunBehaviour`; in _startup; listens to Tick, SatelliteCaptured; 1 nested |
| `LobbyMatchWidget` | 790 | in multiplayer_setup |
| `MPPlatformSlitherine` | 787 | 2 nested |
| `BOBFMGGFJDF` | 711 | used by NetworkedGameManager, MultiplayerWinByForfeit, PlayerRoomIndexing; extends `HNDGCKJBNMH` |
| `MPSetupInputContentPractice` | 467 | extends `SkirmishSetupInputContextPreGame`; in multiplayer_setup |
| `MPChatTextOnlyWidget` | 413 | in battle; 1 nested |
| `MPSetupInputContextJoinMatch` | 379 | extends `InputContextBase`; in multiplayer_setup; listens to NetworkGameCanBegin, JoinRoomFailed |
| `AEANMCFNHPF` | 373 | used by MPChatPanel, NetworkedGameManager, VersionVisualiser |
| `MPCoOpEnemyFleetGenerator` | 318 | in multiplayer_setup |
| `MPDataTables` | 312 | in multiplayer_setup, skirmish_setup, survival_setup, battle; 2 nested |
| `ANDKGIJFEOA` | 275 | used by PunTurnManager |
| `MPSetupInputContextCreateMatch` | 242 | extends `InputContextBase`; in multiplayer_setup; listens to NetworkGameCanBegin |
| `NetworkDebugInfo` | 227 | in _startup |
| `MPSetupInputContextPreGame` | 200 | extends `InputContextBase`; in multiplayer_setup |
| `MPSetupInputContextFleetEdit` | 159 | extends `InputContextBase`; in multiplayer_setup |
| `MPSetupInputContextConnecting` | 158 | extends `InputContextBase`; in multiplayer_setup |
| `MPSetupInputContextPlayerProfile` | 154 | extends `InputContextBase`; in multiplayer_setup |
| `MpSetupInputContextPracticeInitial` | 146 | extends `InputContextBase`; in multiplayer_setup |
| `MPSetupInputContextWaitRankedMatch` | 142 | extends `InputContextBase`; in multiplayer_setup |
| `LELBFJABOPL` | 131 | used by NetworkedGameManager, PunTurnManager |
| `GKHLEEGFNGF` | 107 | used by NetworkedGameManager, MatchMakingManager |
| `MPSetupInputContextSetupLanding` | 105 | extends `InputContextBase`; in multiplayer_setup |
| `MPSetupInputContextWaitCreatedGame` | 95 | extends `InputContextBase`; in multiplayer_setup |
| `MPSetupInputContextWaitPrivateGame` | 95 | extends `InputContextBase`; in multiplayer_setup |
| `GAOHHAGIOKM` | 86 | used by ConnectAndJoinRandom, NetworkedGameManager |
| `MOMONAMOBAM` | 29 | used by PunTeams |
| `MultiplayerObjectiveTypeInfo` | 21 |  |
| `NetworkPlayerStatusChangeArgs` | 15 | struct |
| `BKMKDILLALD` | 14 |  |
| `MultiplayerDebugger` | 8 | in battle |
| `LIBEIMFPGAC` | 7 |  |
| `MultiplayerColourInfo` | 7 |  |
| `MultiplayerPropInfo` | 7 |  |
| `MultiplayerTeamColours` | 7 | in _startup |
| `BPONLDGNAHA` |  | used by NetworkedGameManager; struct; 1 nested |
| `EGIKGBAJKME` |  | enum: Undefined, Configuring, Syncing, Ready, Planning, Simulating … (7) |
| `HBGBNCKGKIM` |  | enum: Default, SqlLobby, AsyncRandomLobby |
| `HMFOMNGCDLK` |  | enum: Others, All, MasterClient |
| `JKAGJGODPCP` |  | enum: DoNotCache, MergeCache, ReplaceCache, RemoveCache, AddToRoomCache, AddToRoomCacheGlobal … (12) |
| `LAENBGOKOHD` |  | enum: None, Connected, Matching, Configuring, Battling |
| `MLKAPBLIIJB` |  | used by NetworkedGameManager, SurvivalModeTracker, PlayerProfilePanel |
| `MPPlayerStats` |  | struct |
| `PGBJAEMIPLP` |  | enum: FillRoom, SerialMatching, RandomMatching |
| `PPHIADCKEGM` |  | enum: ErrorsOnly, Informational, Full |

## Multiplayer: Slitherine service

| Type | IL | Notes |
|---|---:|---|
| `BL.SlitherinePBEM.SlitherineAPI` | 2744 | in _startup; 11 nested |
| `BL.SlitherinePBEM.LoginResponse` | 25 | extends `PBEMResponse` |
| `BL.SlitherinePBEM.PBEMResponse` | 25 |  |
| `BL.SlitherinePBEM.AchievementTemplateResponse` | 7 | extends `PBEMResponse` |
| `BL.SlitherinePBEM.AchievementValueResponse` | 7 | extends `PBEMResponse` |
| `BL.SlitherinePBEM.GeneralResponse` | 7 | extends `PBEMResponse` |
| `BL.SlitherinePBEM.ProfileResponse` | 7 | extends `PBEMResponse` |
| `BL.SlitherinePBEM.StatsTemplateResponse` | 7 | extends `PBEMResponse` |
| `BL.SlitherinePBEM.StatsValuesResponse` | 7 | extends `PBEMResponse` |
| `BL.SlitherinePBEM.AchievementsTemplateModel` |  | struct |
| `BL.SlitherinePBEM.AchievementsValuesModel` |  | struct |
| `BL.SlitherinePBEM.StatsProfile` |  | struct |
| `BL.SlitherinePBEM.StatsTemplateModel` |  | struct |
| `BL.SlitherinePBEM.StatsValueModel` |  | struct |

## Platform, DLC and boot

| Type | IL | Notes |
|---|---:|---|
| `LoadingScreen` | 3101 | scene transitions; in 9 scenes; 4 nested |
| `HOJMPFLMELO` | 625 | used by DRMManager; extends `HKEGNHBHKAP`; 1 nested |
| `MLKCCCGCKBK` | 398 | used by DRMManager; extends `HKEGNHBHKAP` |
| `DRMManager` | 287 | DLC ownership checks; in _startup, battle |
| `GogGalaxyManager` | 241 | GOG Galaxy client; extends `Singleton<GogGalaxyManager>`; in _startup |
| `PPPlatformSettings` | 206 | 1 nested |
| `GJGGPJCKBIO` | 189 | used by DRMManager; extends `HKEGNHBHKAP` |
| `Xb1UserEngagement` | 152 | in user_engagement; 2 nested |
| `CharacterDLCConfig` | 111 | extends `ScriptableObject`; in prefabs in shared assets; 1 nested |
| `PS4UserEngagement` | 108 | in user_engagement |
| `Xb1Presence` | 106 | in 8 scenes; 1 nested |
| `Xb1PLM` | 92 | in _startup |
| `XboxLiveAPI` | 63 | in _startup |
| `ShowIfNotPlatform` | 47 | in war_room, skirmish1_sp, skirmish1_sp_preview, skirmish16_sp, skirmish16_sp_preview, galactica_cic |
| `KGCDHIDBLNJ` | 10 | used by DRMManager; extends `HKEGNHBHKAP` |
| `NIHDMOBHFBD` | 10 | used by DRMManager; extends `HKEGNHBHKAP` |
| `HKEGNHBHKAP` | 7 | used by DRMManager |
| `PS4MultiplayerSession` | 7 |  |
| `PS4PLM` | 7 | in _startup |
| `Xb1Chat` | 7 |  |
| `PIIAHPIDPCP` |  | enum: None, NoController, NoUser |

## Replay

| Type | IL | Notes |
|---|---:|---|
| `ReplayAutoCam` | 7115 | in battle; 2 nested |
| `ReplayAgent` | 6965 | plays replays; in battle; publishes StartReplay, EndReplay, ReplayTick, ReplayPrevious; 5 nested |
| `RecorderAgent` | 5542 | records replay events; in battle; listens to ShipAppeared, EndSimulation, BattleComplete |
| `ReplayPanel` | 2609 | extends `PanelBase`; in battle; 2 nested |
| `ReplayRoundStorageAgent` | 2199 | writes replay rounds to storage; in battle; 2 nested |
| `Recordable` | 1269 | in 73 scenes |
| `ReplayEventBase` | 1144 |  |
| `ReplayStorageManager` | 991 | in _startup, battle; 1 nested |
| `ReplayBrowserWidget` | 944 | in main_menu, main_menu_02 |
| `TutorialEvent` | 852 | 4 nested |
| `ReplayableParticleEffect` | 715 | in prefabs in shared assets |
| `InputToEvent` | 540 |  |
| `ParticleSystemEvent` | 530 | extends `ReplayEventBase` |
| `ObjectStatusChangeEvent` | 398 | extends `ReplayEventBase` |
| `AEPEOPLFIAC` | 381 | used by RecorderAgent, ReplayRound |
| `ReplayUploader` | 311 | in battle; listens to StartReplay, EndReplay; 1 nested |
| `ReplayRound` | 278 |  |
| `MotionReplayEvent` | 229 | extends `ReplayEventBase` |
| `WeaponFireEvent` | 212 | extends `ReplayEventBase` |
| `SendTabChangedGameEvent` | 205 | in war_room, galactica_cic; publishes CylonThreatChanged, StrategyIndexTabChanged |
| `FtlEffectEvent` | 177 | extends `ReplayEventBase` |
| `BBBBPFCICBF` | 171 | used by ReplayAutoCam |
| `FleetChatterEvent` | 152 | extends `ReplayEventBase` |
| `HideInReplay` | 141 | in dlc4_mission_5, dlc5_mission_03, dlc5_mission_06, dlc5_mission_07, dlc6_mission_04; listens to StartReplay, EndReplay |
| `MissileDetonateEvent` | 126 | extends `ReplayEventBase` |
| `MissileLaunchEvent` | 101 | extends `ReplayEventBase` |
| `ChaffCloudEvent` | 77 | extends `ReplayEventBase` |
| `FlakExplosionEvent` | 77 | extends `ReplayEventBase` |
| `FlightPodEvent` | 77 | extends `ReplayEventBase` |
| `HackBeamEvent` | 77 | extends `ReplayEventBase` |
| `MineDetonateEvent` | 77 | extends `ReplayEventBase` |
| `ShipInvisibleStealthEvent` | 77 | extends `ReplayEventBase` |
| `ShipPhantomStateEvent` | 77 | extends `ReplayEventBase` |
| `ShipVisibleStateEvent` | 77 | extends `ReplayEventBase` |
| `SquadronLaunchEvent` | 77 | extends `ReplayEventBase` |
| `WreckageEvent` | 77 | extends `ReplayEventBase` |
| `RendererStatusChangeEvent` | 76 | extends `ReplayEventBase` |
| `CoordinatedReloadEffectEvent` | 52 | extends `ReplayEventBase` |
| `DamageFxUpdateEvent` | 52 | extends `ReplayEventBase` |
| `ECMFieldShrinkEvent` | 52 | extends `ReplayEventBase` |
| `MineEjectEvent` | 52 | extends `ReplayEventBase` |
| `MissileRedirectedEvent` | 52 | extends `ReplayEventBase` |
| `MissileSplitEvent` | 52 | extends `ReplayEventBase` |
| `ShipDetonationEvent` | 52 | extends `ReplayEventBase` |
| `F3DDummyEvent` | 20 |  |
| `ReplayRoundStorageValidator` | 15 | in battle |
| `AFGIDEGLNCJ` |  | used by Recordable |
| `GAMODNDJLPI` |  | enum: None, Visible, Unidentified, Invisible, Stealth, Phantom … (7) |
| `IHILBAMLPLF` |  | enum: None, Back, Board, ChaffCloud, Defend, DirectCommand … (45) |
| `KPEMDKEEECO` |  | enum: None, Armour, Hull, Destroyed |
| `NPPJNLLLBOM` |  | enum: Emit, Snapshot, Disable |
| `OEFDFMBMMOL` |  | enum: Motion, ObjectStatusChange, RendererStatusChange, ChangeMaterial, WeaponFire, LaunchMissile … (31) |

## Saves and files

| Type | IL | Notes |
|---|---:|---|
| `SaveAgent` | 5196 | campaign save slots; in main_menu, war_room, galactica_cic, main_menu_02; publishes AboutToLoadSaveGame, LoadingSaveGame; 12 nested |
| `BattleResumeAgent` | 3989 | restores a saved battle; in battle; publishes MissionResuming; 3 nested |
| `BattleSaveAgent` | 3141 | saves a battle in progress; in battle; publishes SaveProgress; 1 nested |
| `FleetGroupSaveLoadManager` | 2198 | in multiplayer_setup, skirmish_setup, survival_setup; 6 nested |
| `SaveGamePanel` | 1721 | extends `PanelBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02; 2 nested |
| `SaveGameAutoTester` | 802 | in main_menu, main_menu_02; 2 nested |
| `SaveGameWidget` | 775 | in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `UniqueId` | 731 | save and network ID of an object; in 75 scenes; 1 nested |
| `GameConfig` | 729 | player options, config.txt; 1 nested |
| `KMBCPIKDODJ` | 700 | used by fsDirectConverter`1, fsSerializer, BattleResumeAgent; extends `fsDirectConverter<GameObject>` |
| `MAKGFLFPJHH` | 684 | used by fsDirectConverter`1, BattleResumeAgent, BattleSaveAgent; extends `fsDirectConverter<ParticleSystem>` |
| `GFNNEPDNEMI` | 629 | used by fsDirectConverter`1, fsSerializer, BattleResumeAgent; extends `fsDirectConverter<Quaternion>` |
| `LONDJKNMCIL` | 507 | used by fsDirectConverter`1, fsSerializer, BattleResumeAgent; extends `fsDirectConverter<Vector3>` |
| `FBHINBGFCLB` | 436 | used by SaveAgent, SaveGamePanel, CampaignSelectWidget |
| `GraphicsConfig` | 398 | struct |
| `BL.FileIO.CAHCFFBMPMO` | 381 | save folder paths |
| `BL.FileIO.SerialisationHelper` | 324 |  |
| `FAGNIHIJCBG` | 318 | used by fsDirectConverter`1, fsSerializer, BattleResumeAgent; extends `fsDirectConverter<ManagedCollisionInfo>` |
| `BKFLCIEJAIB` | 267 | gzip helper |
| `SaveProgressPanel` | 216 | extends `PanelBase`; in battle; listens to SaveProgress |
| `GAPFPKBEOGO` | 156 | used by SaveGameAutoTester; 1 nested |
| `BL.FileIO.JBLLFMKGCBC` | 108 | local file; extends `GGLHCINCHEI` |
| `BL.FileIO.MHDFOBOEAHC` | 57 | Steam cloud file; extends `GGLHCINCHEI` |
| `BattleSaveObject` | 33 | in 43 scenes |
| `NHPGEKHGGGK` | 32 | used by BattleSaveAgent, BattleResumeAgent |
| `BL.FileIO.GGLHCINCHEI` | 30 | abstract file; 2 nested |
| `BattleSaveInfo` | 7 | in 72 scenes |
| `EHMPHOCOCPD` | 7 | used by BattleSaveAgent |
| `KJADAHHGPEE` | 7 | used by BattleSaveAgent |
| `KKALJLPOOKI` | 7 | used by BattleSaveAgent, CampaignState, BattleResumeAgent |
| `NJDIEGDAEHG` | 7 | used by BattleSaveAgent; extends `EHMPHOCOCPD` |
| `NNOKIJLKKEE` | 7 | used by BattleSaveAgent; extends `EHMPHOCOCPD` |
| `OBPFMGJGFHD` | 7 | used by BattleSaveAgent; extends `EHMPHOCOCPD` |
| `OGKPAAIADOH` | 7 | used by BattleResumeAgent, BattleSaveAgent; extends `EHMPHOCOCPD` |
| `SavedComponent` | 7 |  |
| `SavedParticle` | 7 |  |
| `BL.FileIO.HOLHIIJCOJK` |  | enum: SUCCESS, UNDEFINED_SAVE, UNDEFINED_LOAD, DISK_FULL |
| `BL.Persistence.FNPHIAODLGD` |  |  |
| `BL.Persistence.HGCJMKLDFJE` |  | save and load hook interface |
| `CILOGMLGGCC` |  | enum: CapitalsAndSquadrons, CapitalsOnly, SquadronsOnly |
| `GCMMMKDBCDH` |  | enum: MultiSelect, PanCamera |
| `MGJPBGOEJBO` |  | enum: Ship, Missile, Squadron, Other |

## Skirmish

| Type | IL | Notes |
|---|---:|---|
| `SkirmishScenePreview` | 2404 | in multiplayer_setup, skirmish_setup, survival_setup; publishes SkirmishPreviewMapChanged; 6 nested |
| `SkirmishSetupInputContextPreGame` | 1215 | extends `InputContextBase`; in skirmish_setup |
| `SkirmishCompletionTracker` | 666 | 2 nested |
| `SkirmishBarkSetWidget` | 592 | in 7 scenes |
| `SkirmishLandingPanel` | 573 | extends `PanelBase`; in skirmish_setup; listens to EnterInputContext |
| `SkirmishDataTables` | 278 | in multiplayer_setup, skirmish_setup, survival_setup, battle |
| `SkirmishSetupInputContextConnecting` | 240 | extends `InputContextBase`; in skirmish_setup |
| `InputManagerSkirmishSetup` | 227 | extends `InputManagerBase`; in skirmish_setup; 1 nested |
| `SkirmishPreviewTest` | 72 |  |
| `SkirmishSetupInputContextInitial` | 67 | extends `InputContextBase`; in skirmish_setup |
| `SkirmishMissionInfo` | 44 |  |

## Story missions and objectives

| Type | IL | Notes |
|---|---:|---|
| `ObjectivesAgent` | 12819 | runs objectives and mission result; in battle; listens to AssetDestroyed, StartTeamUpdates, MissionResuming, ObjectiveNodeActivated +2; publishes NewObjectiveV1, ObjectiveFailedV1, ObjectiveSucceededV1, ObjectiveRestored; 2 nested |
| `AIOverlordObjectives` | 3434 | in battle; 3 nested |
| `GalacticaStrategyStarSystems` | 2964 | in galactica_cic; listens to NewMissionMarker, RemovingMissionMarker; 2 nested |
| `EvacuateDaidalosObjectiveNode` | 2724 | extends `FlowControlEventReceiverNode`; listens to ScenarioStarting, AssetDestroyed, FightersLaunched, Tick; publishes NewObjectiveV1; 1 nested |
| `Scenario` | 2476 | per-mission scene settings; in 95 scenes; listens to ScenarioStarting, ShipAppeared, StartSimulation, NewObjectiveV1 +2; 3 nested |
| `QuorumMission5` | 1821 | extends `StoryMissionBase`; in quorum_mission_5; listens to StartSimulation, StartTeamUpdates, Tick, EndTeamUpdates; 1 nested |
| `StoryMission14` | 1677 | extends `StoryMissionBase`; in story_mission_14; listens to ShipCreated, StartTeamUpdates, FightersLaunched, NewObjectiveV1 +2; publishes ShipCreated; 1 nested |
| `SpawnBuildBayShip` | 1664 | extends `StoryMissionBase`; in story_mission_2, dlc4_mission_1, tutorial_2; listens to ScenarioStarting, ShipAppeared, StartTeamUpdates, FTLInjectionStarted; publishes ShipCreated; 3 nested |
| `StoryMission12` | 1646 | extends `StoryMissionBase`; in story_mission_12; listens to ScenarioStarting, AssetDestroyed, StartTeamUpdates, NewObjectiveV1 +3; publishes ShipCreated |
| `InterceptMunitionsObjectiveNode` | 1641 | extends `FlowControlEventReceiverNode`; listens to MissileLaunched, Tick, AIOverlordFinished; 2 nested |
| `ObjectivePanel` | 1442 | extends `PanelBase`; in battle; listens to StartTeamUpdates, NewObjectiveV1, ObjectiveFailedV1, ObjectiveSucceededV1 +1; 3 nested |
| `DestroyArgosCustomObjective` | 1117 | extends `CustomObjectiveBase`; in quorum_mission_8; listens to StartTeamUpdates |
| `LaunchSquadronNode` | 1008 | extends `FlowControlEventReceiverNode`; listens to ScenarioStarting, FightersLaunched, Tick; 1 nested |
| `PatrolRoute` | 994 | extends `StoryMissionBase`; in dlc4_mission_6, dlc6_mission_04; listens to ScenarioStarting, StartTeamUpdates, MissionResuming |
| `StoryMission10` | 917 | extends `StoryMissionBase`; in story_mission_10; listens to ScenarioStarting, ShipCreated, ShipAppeared, StartTeamUpdates +2 |
| `DialogueWidget` | 896 | extends `PanelBase`; in war_room, multiplayer_setup, skirmish_setup, battle, galactica_cic; 2 nested |
| `Dialogue` | 757 | in war_room, battle, galactica_cic; publishes NewDialogueLine |
| `PatrolObjectiveNode` | 747 | extends `FlowControlEventReceiverNode`; listens to Tick |
| `BoardTargetObjectiveNode` | 637 | extends `FlowControlEventReceiverNode`; listens to AssetDestroyed, ShipBoarded, ShipJumpedOut |
| `QuorumMission3` | 631 | extends `StoryMissionBase`; in quorum_mission_3; listens to ShipCreated, StartTeamUpdates; 1 nested |
| `GalacticaStrategyStoryMissions` | 571 | in galactica_cic; listens to NewMissionMarker, RemovingMissionMarker |
| `StoryMission8` | 536 | extends `StoryMissionBase`; in story_mission_8; listens to ShipCreated, StartSimulation, MissionResuming, StartPrePlanning |
| `RelayOrdersObjectiveNode` | 513 | extends `FlowControlEventReceiverNode`; listens to AssetDestroyed, StartTeamUpdates, RelayOrdersSent |
| `ScenarioLightingSetup` | 489 | in 98 scenes |
| `FindFrequencyObjectiveNode` | 443 | extends `FlowControlEventReceiverNode`; listens to Tick |
| `ChangeFactionNode` | 386 | extends `CallableActionNodeEx`; 1 nested |
| `AddFleetGroupAtEndOfMission` | 380 | extends `StoryMissionBase`; in dlc4_mission_2, dlc4_mission_5; listens to BattleComplete |
| `DisablePlayerShipsWithoutIDs` | 376 | in dlc6_mission_06 |
| `FailMissionNode` | 368 | extends `CallableActionNodeEx` |
| `DefendTargetNode` | 352 | extends `FlowControlEventReceiverNode`; listens to AssetDestroyed, Tick |
| `DestroyAssetsObjectiveNode` | 350 | extends `FlowControlEventReceiverNode`; listens to Tick |
| `StoryMission5` | 340 | extends `StoryMissionBase`; in story_mission_5; listens to ShipCreated |
| `StoryMissionBase` | 320 |  |
| `GalacticaStrategyGhostFleet` | 312 | in galactica_cic; 1 nested |
| `RoundStartingEventNode` | 309 | extends `EventNode`; listens to StartTeamUpdates, StartPrePlanning; 1 nested |
| `WaitForRetreatNode` | 300 | extends `FlowControlEventReceiverNode`; listens to AssetDestroyed, ShipJumpedOut |
| `DefaultObjectivesNode` | 299 | extends `FlowControlEventReceiverNode`; listens to AssetDestroyed |
| `MonitorHPNode` | 276 | extends `FlowControlEventReceiverNode`; listens to ShipDamaged, AssetDamaged; 1 nested |
| `DLC4M10DefendTargetFix` | 264 | in dlc4_mission_10; listens to MissionResuming |
| `WaitManyNode` | 263 | extends `FlowControlEventReceiverNode`; 1 nested |
| `FlowControlEventReceiverNode` | 247 | extends `FlowControlNode`; publishes ObjectiveNodeActivated, ObjectiveNodeDeactivated, ObjectiveNodeInitialised |
| `EliminateAllObjectiveNode` | 244 | extends `FlowControlEventReceiverNode`; listens to Tick |
| `AutoMiniJumpNode` | 234 | extends `FlowControlEventReceiverNode`; listens to StartSimulation, StartTeamUpdates |
| `ScenarioStartingEventNode` | 231 | extends `EventNode`; listens to ScenarioStarting |
| `SwitchBoolSavableNode` | 223 | extends `FlowControlEventReceiverNode` |
| `StoryMission11` | 216 | extends `StoryMissionBase`; in story_mission_11; listens to MissionResuming |
| `StoryMission3` | 197 | extends `StoryMissionBase`; in story_mission_3; listens to AssetDestroyed |
| `OpeningShot` | 187 | 1 nested |
| `WaitForBattlePhaseNode` | 187 | extends `FlowControlEventReceiverNode`; listens to BattlePhaseChanged |
| `MakeDestructableTargetableNode` | 186 | extends `CallableActionNodeEx` |
| `WaitForShipFTLOutNode` | 177 | extends `FlowControlEventReceiverNode`; listens to AssetDestroyed, ShipJumpedOut |
| `GiveTeamFTLCommandNode` | 175 | extends `CallableActionNodeEx` |
| `AutoIdentifyShips` | 171 | in story_mission_7, quorum_mission_3; listens to ShipAppeared; 1 nested |
| `WaitForTicksNode` | 166 | extends `FlowControlEventReceiverNode`; listens to Tick |
| `RecallCharactersNode` | 163 | extends `FlowControlEventReceiverNode`; listens to Tick |
| `CounterNode` | 157 | extends `FlowControlNode`; 1 nested |
| `DLC6M9Fix` | 152 | in dlc6_mission_09; listens to MissionResuming |
| `StoryMission6` | 151 | extends `StoryMissionBase`; in story_mission_6; listens to StartPrePlanning |
| `TemporaryMinijumpCommandNode` | 151 | extends `CallableActionNodeEx` |
| `EscortTechShipCustomObjective` | 147 | extends `CustomObjectiveBase`; in quorum_mission_6; listens to AssetDestroyed |
| `WaitForSpawnNode` | 142 | extends `FlowControlEventReceiverNode`; listens to ShipAppeared |
| `GenerateShipDecalsNode` | 128 | extends `CallableActionNodeEx` |
| `QuorumMission8` | 123 | extends `StoryMissionBase`; in quorum_mission_8; listens to MissionResuming |
| `OverrideShipHullAndArmourNode` | 117 | extends `CallableActionNodeEx` |
| `ObjectiveInfoWidget` | 108 | in battle |
| `SupressFightersAndMunitionsNode` | 100 | extends `CallableActionNodeEx` |
| `GalacticaStrategyMissionSlot` | 98 | in galactica_cic |
| `GiveFTLCommandNode` | 94 | extends `CallableActionNodeEx` |
| `SetShipName` | 92 | extends `StoryMissionBase`; in dlc4_mission_2, dlc6_mission_03, dlc6_mission_05, dlc6_mission_06, dlc7_mission_03, dlc7_mission_08; listens to ShipCreated |
| `SetIndentifiedStatusNode` | 90 | extends `CallableActionNodeEx` |
| `DestroyPropNode` | 88 | extends `CallableActionNodeEx` |
| `MakeUnkillableNode` | 83 | extends `CallableActionNodeEx` |
| `SpawnShipNextRoundNode` | 82 | extends `CallableActionNodeEx` |
| `DisplayObjectiveNode` | 75 | extends `CallableActionNodeEx` |
| `CustomObjectiveBase` | 73 |  |
| `EOCIENEHBDN` | 65 | used by ObjectivesAgent |
| `MakeTargetableHostileNode` | 64 | extends `CallableActionNodeEx` |
| `StoryMission1` | 63 | extends `StoryMissionBase`; in story_mission_1, tutorial_1 |
| `CreateCommanderEvent` | 61 | in war_room, battle, galactica_cic |
| `NavigationNode` | 56 |  |
| `UpdateUIOverrideSettingsNode` | 54 | extends `CallableActionNodeEx` |
| `BugFixNode` | 49 | extends `FlowControlEventReceiverNode` |
| `StartConversationNode` | 46 | extends `CallableActionNodeEx` |
| `RemoveObjectiveNode` | 45 | extends `CallableActionNodeEx` |
| `SetEngineVisibilityNode` | 42 | extends `CallableActionNodeEx` |
| `SendGameEventOnPress` | 38 |  |
| `SetShipMaterialColorNode` | 31 | extends `CallableActionNodeEx` |
| `SetWeaponFireModeNode` | 31 | extends `CallableActionNodeEx` |
| `CallableActionNodeEx` | 25 | extends `CallableActionNode` |
| `SetShipHiddenNode` | 25 | extends `CallableActionNodeEx` |
| `SetShowStalkNode` | 25 | extends `CallableActionNodeEx` |
| `Conversation` | 22 |  |
| `SucceedMissionNode` | 21 | extends `CallableActionNodeEx` |
| `JGNGPFJJGBK` | 7 | used by DisplayObjectiveNode, ObjectivesAgent |
| `MHKAFEHOFLF` | 7 | used by GalacticaStrategyStarSystems |
| `SpawnedObjectAlteration` | 7 |  |
| `ConversationTrigger` |  | struct |
| `DELGNAFCKBO` |  | used by ObjectivesAgent; struct |
| `DialogueLine` |  | struct |
| `GJDJFAHMDDD` |  | enum: Opening, NewObjective, RoundNo, EnemyAppears, Closing, Script |
| `INIAOINFNKD` |  | enum: Left, Right |
| `IPOJGJFGFNO` |  | enum: ObjectiveFailed, AllShipsDestroyed, ImportantShipDestroyed, CustomReason |
| `KAIANHEEAOC` |  | enum: Default, ShowTitleOnly |
| `MHDNEDEHFHL` |  | enum: InProgress, Succeeded, Failed |
| `MNPIJNLOIEK` |  | enum: Default, DestructableOnly |
| `StoryMissionDescription` |  | struct |

## Survival

| Type | IL | Notes |
|---|---:|---|
| `SurvivalModeTracker` | 9647 | survival run state and waves; in survival_setup; listens to ScenarioStarting, AssetDestroyed, EndSimulation, StartTeamUpdates +4; publishes SurvivalMapChosen; 2 nested |
| `SurvivalMapEffectsGenerator` | 4947 | in survival_setup; 4 nested |
| `SurvivalSaveAgent` | 2654 | in survival_setup; 3 nested |
| `SurvivalReinforcementAgent` | 2462 | in survival_setup; listens to ScenarioStarting, EndSimulation; 2 nested |
| `SurvivalEnemySpawner` | 1553 | in survival_setup; listens to ScenarioStarting, StartTeamUpdates; publishes ShipCreated; 2 nested |
| `SurvivalMapEffectElement` | 1516 |  |
| `SurvivalRepairPanel` | 1330 | extends `PanelBase`; in battle; listens to DetailsChangedPostWave; publishes UIChanged; 1 nested |
| `SurvivalJumpPanel` | 1315 | extends `PanelBase`; in battle; listens to SurvivalMapChosen; 1 nested |
| `SurvivalMapGenerator` | 1162 | in survival_setup; 2 nested |
| `SurvivalModeFTLConfiguration` | 962 | in survival_setup; listens to ScenarioStarting |
| `SurvivalTierPlanetDisplayWidget` | 818 | in survival_setup, battle; listens to SurvivalMapChosen |
| `SurvivalFinalScoreWidget` | 687 | in battle |
| `SurvivalWavesPanel` | 614 | extends `PanelBase`; in survival_setup, battle; 1 nested |
| `SurvivalSetupInputContextPreGame` | 573 | extends `InputContextBase`; in survival_setup |
| `SurvivalMapEffect` | 569 |  |
| `SurvivalSetupInputContextConnecting` | 523 | extends `InputContextBase`; in survival_setup |
| `SurvivalObjectivePanel` | 515 | extends `PanelBase`; in survival_setup |
| `SurvivalMap` | 499 |  |
| `SurvivalMapEffectWidget` | 360 | in battle |
| `SurvivalObjectiveWidget` | 352 | in battle |
| `SurvivalEnding` | 337 | in survival_setup; listens to ChangeActiveCamera |
| `SurvivalTabsPanel` | 293 | extends `TabPanel`; in survival_setup |
| `InputManagerSurvivalSetup` | 245 | extends `InputManagerBase`; in survival_setup; 1 nested |
| `SurvivalLandingPanel` | 230 | extends `SkirmishLandingPanel`; in survival_setup |
| `SurvivalSetupInputContextFleetEdit` | 227 | extends `InputContextBase`; in survival_setup |
| `SurvivalSetupInputContextObjective` | 224 | extends `InputContextBase`; in survival_setup |
| `SurvivalSetupInputContextPlayerProfile` | 202 | extends `InputContextBase`; in survival_setup |
| `SurvivalEndDialogueInfo` | 136 |  |
| `SurvivalSetupInputContextLanding` | 132 | extends `InputContextBase`; in survival_setup |
| `SurvivalMapNameGenerator` | 116 | in survival_setup |
| `SurvivalMapDetailsWidget` | 81 | in battle |
| `SurvivalWaveEffects` | 60 | 1 nested |
| `SurvivalDataTables` | 46 | in survival_setup, battle |
| `SurvivalMapEffectElementScoreTier` | 43 |  |
| `SurvivalNarrativeWidget` | 9 | in battle |
| `GJLGJHGGIMJ` | 7 | used by SurvivalEnemySpawner |
| `SurvivalBarkInfo` | 7 |  |
| `SurvivalCharacterLostBarkInfo` | 7 |  |
| `SurvivalGlobalEffectBarkInfo` | 7 |  |
| `SurvivalLeftBehindShip` | 7 |  |
| `SurvivalModeState` | 7 |  |
| `SurvivalSIGINTInfo` | 7 |  |
| `SurvivalSIGINTMapInfo` | 7 |  |
| `SurvivalSalvageReward` | 7 |  |
| `SurvivalSpawnPoint` | 7 | extends `SpawnPointBase`; in 15 scenes |
| `SurvivalSpoolFTLCost` | 7 |  |
| `SurvivalWaveEffectForDifficulty` | 7 |  |
| `BJOIKGGAPLM` |  | enum: None, Easy, Normal, Hard |
| `IKJHHIGLHJG` |  | enum: Salvage, FTLCooldown, ReinforcementCountdown, AdditionalReinforcements, InstantSIGINT, NoSIGINTInfo … (9) |
| `PJMAFLKCBHL` |  | enum: None, Respite, KnownCoordinates, SecretLocation, PreprocessedData, NetworkInhibitor … (14) |
| `SurvivalFleetBuildData` |  | struct |

## Tutorial

| Type | IL | Notes |
|---|---:|---|
| `TutorialManager` | 4572 | tutorial sequences; in war_room, battle, galactica_cic; listens to ScenarioStarting, StartSimulation, EndSimulation, StartTeamUpdates +42; publishes DisabledGamepadButtonsChanged, NewTutorialEvent |
| `TutorialHighlightObject` | 2367 | in 62 scenes; listens to StartSimulation, EndSimulation, StartReplay, EndReplay |
| `TutorialSequence` | 2138 | in war_room, battle, galactica_cic, tutorial_1, tutorial_2, tutorial_3; 3 nested |
| `TutorialTrigger` | 1494 |  |
| `TutorialCompletionTracker` | 1403 | in main_menu, war_room, battle, galactica_cic, main_menu_02; 4 nested |
| `TutorialEventCue` | 371 | 2 nested |
| `TutorialSequenceSceneLoader` | 154 | in tutorial_1, tutorial_2, tutorial_3; listens to ScenarioStarting, FTLInjectionStarted |
| `TutorialEventHighlight` | 60 |  |
| `FHFKJENJBMA` |  | enum: None, Button0, Button1, Button2, Button3, LeftStick … (22) |
| `ILKMHOGHCFJ` |  | enum: EndTurn, Done, BuildShipsButton, ManageFleetButton, BlueprintsButton, FleetAcademyButton … (54) |
| `TutorialCompletionInfo` |  | struct |

## Twitch

| Type | IL | Notes |
|---|---:|---|
| `BL.Twitch.EMEINCEBAAO` | 947 | 2 nested |
| `BL.Twitch.HHOFKEOMGEF` | 879 | used by TwitchClientManager; 5 nested |
| `BL.Twitch.AEFGBGFLFPM` | 287 | used by TwitchClientManager; 1 nested |
| `BL.Twitch.UpdateAgents.UpdateShipInfoAgent` | 223 | listens to EndSimulation |
| `BL.Twitch.NPHDFEADIEO` | 209 | used by TwitchClientManager |
| `BL.Twitch.TwitchClientManager` | 178 |  |
| `BL.Twitch.Models.AJFPFLHGFBD` | 101 | used by UpdateShipInfoAgent |
| `BL.Twitch.TwitchUITesting` | 30 |  |
| `BL.Twitch.FGHBBELOKFA` | 7 |  |

## UI

| Type | IL | Notes |
|---|---:|---|
| `FleetSelectAndEditWidget` | 7697 | in multiplayer_setup, skirmish_setup, survival_setup; listens to SkirmishPreviewMapChanged; 3 nested |
| `BDCIFOMGFOM` | 7519 | used by BattleManager, FleetShip, UnitInfoWidget; 4 nested |
| `ShipInfoWidget` | 7078 | in multiplayer_setup, skirmish_setup, survival_setup; publishes ShipWidgetSelected; 4 nested |
| `OptionsPanel` | 6589 | extends `PanelBase`; in 7 scenes; listens to ChangeUILanguage; publishes ChangeUILanguage, ChangeUIScale, ChangeControlScheme, UIChanged +2; 8 nested |
| `FleetIconPositioner` | 6204 | in war_room, galactica_cic; 9 nested |
| `ShipListIndexWidget` | 6110 | extends `PanelBaseAnimated`; in war_room, galactica_cic; listens to HoloInfoSelected, FleetCreated, FleetRepaired, FleetShipChanged; publishes UIChanged, ShipListOpened, FleetRepaired |
| `BuildShipsPanel` | 5441 | extends `PanelBase3D`; in war_room, galactica_cic; publishes UIChanged, ShipStartedBuilding, ShipRushed, BuildQueueSelectionChanged |
| `FleetGroupPanel` | 5406 | in multiplayer_setup, skirmish_setup, survival_setup; 2 nested |
| `ShipDestinationSelector` | 5323 | in 64 scenes; listens to ShipPostureChanged, ShipSubsystemPowerChanged, StartSimulation, EndSimulation +2; 1 nested |
| `FleetGroupAcademyPanel` | 5291 | extends `PanelBase3D`; in war_room, galactica_cic; publishes UIChanged, AccessedRecruitTab, AccessedActiveTab, RecruitedACommander +2; 1 nested |
| `ShipSelectorPanel` | 4560 | extends `PanelBase`; in battle; listens to ShipDamaged, AssetDestroyed, ShipChangedTeams, ShipCreated +9; publishes UIChanged, DestructableSelected, ShipToggleMultiSelect |
| `PreGamePanel` | 4181 | extends `PanelBase`; in multiplayer_setup; 1 nested |
| `BattleShipSelectorAgent` | 3825 | in battle; listens to StartReplay, EndReplay, EnterInputContext; publishes UIChanged, DestructableSelected, ShipToggleMultiSelect; 1 nested |
| `UnitInfoWidget` | 3801 | in war_room, galactica_cic; publishes FleetRepaired; 1 nested |
| `DialogPanel` | 3569 | extends `PanelBase`; in user_engagement, main_menu, war_room, battle, galactica_cic, main_menu_02; 8 nested |
| `MultiCursor3D` | 3130 | in prefabs in shared assets; 1 nested |
| `MovementReportPanel` | 3129 | extends `PanelBaseAnimated`; in war_room, galactica_cic; listens to StartSimulation, JumpComplete, NewBattleQueueItem, StoryMissionCompleted +6; 4 nested |
| `HealthBarWidget` | 3069 | in 42 scenes; 1 nested |
| `HLKDPMOGPBF` | 2977 | used by FleetSelectAndEditWidget, BattlePhasePositioning, FleetGroupPanel; publishes FTLInjectionMovementModeChanged; 5 nested |
| `PositionShipsPanel` | 2779 | extends `PanelBase`; in battle; 1 nested |
| `LIGEOBJBCGI` | 2741 | fleet factory; publishes ShipTransferred, FleetRemoved, FleetCreated, ShipAdded +1 |
| `SubsystemStatWidget` | 2664 | in battle; listens to StartSimulation, RepairsCompleted, DestructableSelected, CommandCreated +1 |
| `ShipInfoSlotWidget` | 2480 | extends `SlotSelectWidget`; in war_room, battle, galactica_cic; listens to CommandCreated, CommandRemoved |
| `PostWaveSurvivalCostsWidget` | 2291 | in battle; publishes DetailsChangedPostWave |
| `FleetSelectListWidget` | 2247 | in multiplayer_setup, skirmish_setup, survival_setup; listens to MultiplayerReady; 3 nested |
| `CommandIconWidget` | 2172 | in battle; 1 nested |
| `CreateMatchPanel` | 2163 | extends `PanelBase`; in multiplayer_setup; 1 nested |
| `ShipSelectorWidget` | 2146 | in battle; 1 nested |
| `MainMenuManager` | 2120 | in main_menu, main_menu_02; publishes ChangeUILanguage; 4 nested |
| `ColonialFleetIndexWidget` | 1971 | extends `FleetIndexWidget`; in war_room, galactica_cic; listens to FleetRepaired, FleetSetInactive; publishes FleetActiveToggled |
| `OverheadMapShipIcon` | 1940 | in prefabs in shared assets; listens to AssetDestroyed, EnterInputContext, ExitInputContext; publishes DestructableSelected |
| `GalleryBrowserWidget` | 1915 | in main_menu, main_menu_02; 1 nested |
| `FleetIndexTabWidget` | 1914 | publishes HoloInfoSelected; 3 nested |
| `FleetGroupPanelConnector` | 1888 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic; 3 nested |
| `SystemTabWidget` | 1835 | in war_room, galactica_cic; listens to HoloInfoSelected, FleetCreated; 3 nested |
| `FireMultiMunitionsButtonWidget` | 1814 | in battle; publishes MultiFireMunitionsUsed |
| `PrePracticePanel` | 1757 | extends `PanelBase`; in multiplayer_setup, skirmish_setup, survival_setup |
| `PromotionSelectWidget` | 1719 | in war_room, galactica_cic; publishes PromotedACommander |
| `Cursor3D` | 1680 | in prefabs in shared assets; 1 nested |
| `FleetSelectWidget` | 1618 | in multiplayer_setup, skirmish_setup, survival_setup; listens to FleetHoveredUI; publishes FleetHoveredUI; 1 nested |
| `ShipHealthWidgetBase` | 1583 | listens to AssetDestroyed |
| `ShipPostureWidget` | 1565 | in battle; listens to StartSimulation, StartTeamUpdates, StartReplay, EndReplay; publishes ShipPostureChanged |
| `BoardingWidget` | 1553 | in battle |
| `LatestNewsPanel` | 1526 | extends `PanelBaseFade`; in main_menu, main_menu_02; 3 nested |
| `PostWaveSlotWidget` | 1513 | in battle; publishes DetailsChangedPostWave |
| `SubsystemWidget` | 1486 | in battle |
| `PlayerProfilePanel` | 1469 | extends `PanelBase`; in multiplayer_setup, survival_setup |
| `CueWidget` | 1439 | in main_menu, war_room, battle, galactica_cic, main_menu_02; listens to ExitInputContext; 1 nested |
| `ScrollingCalendar` | 1427 |  |
| `FleetGroupNameWidget` | 1418 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, galactica_cic; publishes FleetChanged |
| `MinimapBlipWidget` | 1400 | 1 nested |
| `MapIndexTabWidget` | 1365 | in war_room, galactica_cic; 2 nested |
| `DLBLHJFIKJI` | 1354 | used by ShipDestinationSelector, DestroyArgosCustomObjective |
| `SliderValueWidget` | 1343 | in battle |
| `RepairHullDronesSlotButton` | 1296 | in battle; listens to DroneLaunched, CommandCreated, CommandRemoved |
| `PracticeInitialPanel` | 1294 | extends `PanelBase`; in multiplayer_setup, skirmish_setup |
| `MainMenuPanel` | 1290 | extends `PanelBase`; in main_menu, main_menu_02; 1 nested |
| `PostWaveShipRepairWidget` | 1288 | in battle; publishes DetailsChangedPostWave |
| `RepairBaySlotButton` | 1229 | in battle; listens to FightersLaunched, FightersDocked |
| `ShipNameToggleWidget` | 1224 | in war_room, galactica_cic; listens to FleetShipChanged; publishes FleetShipChanged |
| `ExpandableBase` | 1192 | listens to StartSimulation, EndSimulation, BattleComplete, Tick +2 |
| `WaitPrivateGameWidget` | 1192 | extends `PanelBase`; in multiplayer_setup; 2 nested |
| `VideoBrowserPanel` | 1169 | extends `PanelBase`; in main_menu, main_menu_02; 3 nested |
| `NavigationHelper` | 1166 | in 7 scenes |
| `CapitalShipHealthWidget` | 1086 | extends `ShipHealthWidgetBase`; in battle |
| `JoinMatchPanel` | 1074 | extends `PanelBase`; in multiplayer_setup; 1 nested |
| `FleetShipNameWidget` | 1062 | in war_room, galactica_cic; listens to FleetShipChanged; publishes FleetShipChanged |
| `TargetWidget` | 1039 | in battle |
| `UnitArmorWidget` | 1033 | in war_room, galactica_cic; publishes FleetRepaired |
| `Ship3DLabel` | 1019 | in battle; 4 nested |
| `LaunchMultiSquadronsButtonWidget` | 1006 | in battle; publishes MultiLaunchSquadronsUsed |
| `PublicLobbyPanel` | 991 | extends `DisableInteractionPanel`; in multiplayer_setup; listens to JoinRoomFailed; 1 nested |
| `ChangeResolutionWidget` | 982 | in 7 scenes; 2 nested |
| `BuildQueueWidget` | 974 |  |
| `PanelBase` | 963 | UI panel base; publishes UIChanged; 1 nested |
| `DataTables` | 952 | shared battle and officer tables; in war_room, battle, galactica_cic; 3 nested |
| `NewFleetWidget` | 951 | in multiplayer_setup, skirmish_setup, survival_setup |
| `ShipNameWidget` | 944 |  |
| `ArmorValuesWidget` | 937 | in war_room, battle, galactica_cic |
| `GraphicsOptionWidget` | 921 | in 7 scenes |
| `WeaponInfoWidget` | 908 | in battle |
| `UnitHistoryWidget` | 882 | in war_room, galactica_cic |
| `FleetNameWidget` | 874 | extends `ToggleSelectWidget`; in war_room, galactica_cic |
| `ShipDataTable` | 865 | ship statistics table; extends `DataTableBase<ShipDataTableObject,NDBFKAOICBG>`; in 10 scenes |
| `HoveredPlanetPanel` | 860 | extends `PanelBase`; in war_room, galactica_cic; listens to HoloInfoHovered; 2 nested |
| `TacticalMapWidget` | 848 | in war_room, galactica_cic; listens to ShipTransferred, ShipAdded, ShipDetachedWarRoom |
| `TeamColourSelectionWidget` | 827 | in multiplayer_setup; 1 nested |
| `TechnicalSupportWidget` | 806 | in battle; listens to SubsystemJuryRigBoostUpdated |
| `DirectCommandPanel` | 803 | extends `PanelBase`; in battle; listens to ShipPostureChanged; publishes ShipPostureConfirmed; 1 nested |
| `FocusFireButtonWidget` | 795 | in battle |
| `RetreatIconWidget` | 764 | in battle; listens to AssetDestroyed, DestructableSelected, ShipRetreatStateChange |
| `JumpLocationPanel` | 763 | extends `PanelBase`; in war_room, galactica_cic; 2 nested |
| `FleetShipListWidget` | 734 | in prefabs in shared assets |
| `UserEngagementUI` | 729 | extends `PanelBase`; in user_engagement; publishes UserEngagementComplete; 1 nested |
| `AvailableShipWidget` | 725 |  |
| `Credits` | 706 | in main_menu, main_menu_02; 1 nested |
| `ShipDescriptionDisplayWidget` | 703 | in multiplayer_setup, skirmish_setup, survival_setup |
| `UISimpleWidgetList` | 697 | in 8 scenes |
| `TabWindows` | 695 | in battle; 3 nested |
| `ScreenSpaceCanvas` | 687 |  |
| `MainMenuJukeboxFullPanel` | 682 | extends `PanelBase`; in main_menu, main_menu_02 |
| `HorizontalScrollingText` | 681 | in war_room, galactica_cic |
| `PresetSelector` | 678 |  |
| `Ship3DLabelManager` | 665 | in battle |
| `OAKHDHCKNIA` | 661 | used by GalleryBrowserWidget, PhotoMode, LoadingScreen; 1 nested |
| `CuePanel` | 650 | extends `PanelBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02; listens to StartSimulation, EndSimulation, StartReplay, EndReplay; 2 nested |
| `Ship3DLabelCanvas` | 648 | in battle |
| `RadioPlayWidget` | 625 | in war_room, galactica_cic; listens to NewDialogueLine |
| `ShortcutKeyWidget` | 607 | in battle |
| `SatelliteLinkWidget` | 606 | in battle; listens to SatelliteLinkBonusAdded, SatelliteLinkBonusRemoved |
| `SquadronShipHealthWidget` | 605 | extends `ShipHealthWidgetBase`; in battle; listens to SquadronGroupChanged |
| `MultiSelectionFilterWidget` | 600 | in battle; listens to MainOptionsChanged |
| `PowerTransmissionWidget` | 598 | in battle; listens to TotalSubsystemPowerChanged |
| `TurretFocusFireStatWidget` | 598 | in battle |
| `RepairSubsystemPanel` | 595 | extends `PanelBase`; in battle |
| `MunitionFactoryWidget` | 592 | in battle; listens to Tick, MunitionFactoryUpdated |
| `FlagWidget` | 570 | extends `HoloInfoHoverWidget`; in war_room, galactica_cic |
| `WaitCreatedGameWidget` | 570 | extends `PanelBase`; in multiplayer_setup; 1 nested |
| `DisconnectedPanel` | 569 | extends `PanelBase`; in battle; 1 nested |
| `DestructableAreaOfEffectTooltip` | 566 | in battle |
| `RepairSubsystemTooltip` | 566 | in battle |
| `FleetIcon` | 561 | in prefabs in shared assets |
| `MinimapPanel` | 551 | extends `PanelBase`; listens to AssetDestroyed, ShipCreated; 2 nested |
| `ShipSelectorShipWidget` | 543 |  |
| `StoredScreenshotWidget` | 542 | in main_menu, main_menu_02 |
| `CombatNotificationPanel` | 522 | extends `PanelBase`; in war_room, battle, galactica_cic; 1 nested |
| `SetupLandingPanel` | 518 | extends `TabPanel`; in multiplayer_setup |
| `RegenerativeHullResinWidget` | 511 | in battle; listens to Tick; 1 nested |
| `SquadronPrepBarWidget` | 508 | extends `Widget3DBase`; in battle |
| `StealthBatteryWidget` | 504 | in battle; listens to ShipPostureChanged, CommandCreated, CommandRemoved |
| `ShipJumpStatusWidget` | 498 | in battle |
| `DestructableToggleWidget` | 489 | in battle; 1 nested |
| `EndTurnPanel` | 487 | extends `PanelBase`; in battle; publishes UIChanged; 1 nested |
| `MultiTargetSelectPanel` | 478 | extends `PanelBase`; in battle; 2 nested |
| `CharacterPortrait` | 468 | 3 nested |
| `PPLPCCAPGAE` | 463 | used by MultiCursor3D, BattleCommandVisualiser, PCMVisualiser |
| `EMPRecoveryWidget` | 440 | in battle; listens to Tick |
| `FleetGroupSelectWidget` | 440 | in war_room, galactica_cic; 1 nested |
| `IrradiatedStatusWidget` | 436 | in battle; listens to IrradiatedStatusAdded |
| `DragSelectionBoxPanel` | 429 | extends `PanelBase`; in battle |
| `PropInfoWidget` | 420 | in 41 scenes; listens to AssetDestroyed, StartReplay, EndReplay, AssetDamaged +1 |
| `ProgressWidget` | 413 | in skirmish12_sp, skirmish14_sp |
| `INBMCMFCNCF` | 405 | used by TooltipWidget, BattleTooltipWidget |
| `FlagRowPanel` | 404 | extends `PanelBase`; in war_room, galactica_cic |
| `UsernamePasswordPanel` | 402 | extends `PanelBase`; in main_menu, main_menu_02; 1 nested |
| `UI3DPositioner` | 378 |  |
| `ScoutingOptionWidget` | 374 | in war_room, galactica_cic |
| `CylonFleetIndexWidget` | 372 | extends `FleetIndexWidget`; in war_room, galactica_cic |
| `ShipCrewVeterencyWidget` | 372 | extends `PanelBase`; in battle |
| `FleetGroupCommanderWidget` | 368 | in multiplayer_setup, skirmish_setup, survival_setup |
| `ShowBattleTooltipOnHover` | 365 | in multiplayer_setup, skirmish_setup, survival_setup, battle, dlc5_mission_03 |
| `RenameWidget` | 352 |  |
| `ShowTextPanelOnToggle` | 348 | in main_menu, main_menu_02; 1 nested |
| `TabPanel` | 345 | extends `DisableInteractionPanel`; 2 nested |
| `MunitionSupplyWidget` | 344 | in battle |
| `UIShowIfDLCActive` | 338 | in main_menu, main_menu_02; 1 nested |
| `PanelBaseAnimated` | 332 | extends `PanelBase`; 1 nested |
| `SecureNetworkPanel` | 325 | extends `PanelBase`; in battle |
| `EvadeBonusWidget` | 323 | in battle; listens to SquadronEvadeBonusChanged |
| `NewKeySelectorWidget` | 321 | in 7 scenes; 1 nested |
| `PanelBaseFade` | 317 | extends `PanelBase` |
| `UINavigationConnectSelectables` | 308 | in war_room, galactica_cic; 1 nested |
| `Highlightable` | 296 | in battle |
| `COMINTAdvisoryWidget` | 292 | in war_room |
| `BehaviourToggle` | 289 | 1 nested |
| `GameObjectToggle` | 289 | 1 nested |
| `PositioningShipSlotWidget` | 289 |  |
| `PageSelectorWidget` | 288 | in battle |
| `FleetIndexWidget` | 286 | extends `HoloInfoHoverWidget`; listens to FleetRemoved |
| `ShowPanelIfHoveredOrSelected` | 282 | in multiplayer_setup, skirmish_setup, survival_setup |
| `RankIconWidget` | 279 | in multiplayer_setup, survival_setup, battle |
| `SetLanguagePanel` | 278 | extends `PanelBase`; in main_menu, main_menu_02; publishes ChangeUILanguage |
| `DynamicallySizedScrollView` | 271 | extends `ScrollRect`; in war_room, galactica_cic |
| `SquadronDataTable` | 271 | squadron table; extends `DataTableBase<SquadronDataTableObject,MEAAHENKKPG>`; in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `WavelengthDisplayWidget` | 269 | in prefabs in shared assets |
| `NPCShipHealthWidget` | 268 | extends `ShipHealthWidgetBase`; in battle |
| `ScaleCanvasByAspectRatio` | 268 | in 8 scenes |
| `ShowTooltipOnHover` | 265 | in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `ADDNELGNJLG` | 264 | used by FleetGroupSelectWidget, CylonFleetIndexWidget, ColonialFleetIndexWidget |
| `UserProfilePanel` | 264 | extends `PanelBase`; in multiplayer_setup |
| `BadgePanel` | 260 | extends `PanelBase`; in battle |
| `CrewVeterencyWidgetBase` | 250 |  |
| `OnlyAllowCanvasGroupIfChooseActions` | 249 | in battle; listens to EnterInputContext |
| `HoverDescription` | 248 |  |
| `DisableButtonDuringSimulation` | 247 | listens to StartSimulation, EndSimulation, StartReplay, EndReplay +1 |
| `FilterCheckboxWidget` | 240 | in multiplayer_setup, skirmish_setup, survival_setup |
| `ShipCostBreakdownWidget` | 236 | in multiplayer_setup, skirmish_setup, survival_setup |
| `WorldSpaceCanvas` | 235 |  |
| `MainMenuJukeboxCondensedPanel` | 231 | extends `PanelBase`; in main_menu, main_menu_02; 1 nested |
| `FunctionMenuOptionWidget` | 230 |  |
| `ActivateWhenWidgetListFilled` | 223 |  |
| `FilterCheckboxGroupWidget` | 217 | in multiplayer_setup, skirmish_setup, survival_setup; 1 nested |
| `TooltipWidget` | 217 | extends `PanelBase`; in main_menu, war_room, battle, galactica_cic, main_menu_02 |
| `ColonialFleetIndexTabWidget` | 216 | extends `FleetIndexTabWidget`; in war_room, galactica_cic |
| `IconPanel` | 211 | extends `PanelBase`; in multiplayer_setup, skirmish_setup, survival_setup, battle |
| `HideUIWhenOutOfView` | 210 | in multiplayer_setup, skirmish_setup, survival_setup |
| `ResourceBarPanel` | 209 | extends `PanelBaseAnimated`; in war_room, galactica_cic |
| `ScaleReferenceResolutionByUIScale` | 206 | in war_room, battle, galactica_cic; listens to ChangeUIScale |
| `FleetEditPanel` | 204 | extends `PanelBase`; in multiplayer_setup, survival_setup |
| `SchematicWidget` | 198 | in war_room, galactica_cic |
| `SimulationProgressWidget` | 196 | extends `PanelBase`; in battle |
| `TeamColourWidget` | 196 | in multiplayer_setup |
| `ThresholdMarkerWidget` | 195 | in war_room, galactica_cic |
| `SubtitlePanel` | 193 | extends `PanelBase`; in 13 scenes |
| `CylonPenaltiesWidget` | 191 | in war_room |
| `KLFIKCLBJPG` | 190 | used by PositionShipsPanel |
| `CareerStatWidget` | 185 | in multiplayer_setup, survival_setup |
| `DirectCommandStatEffectWidget` | 185 | in battle |
| `CommandIconFactory` | 183 | in battle |
| `ActionIconFactory` | 182 | in multiplayer_setup, skirmish_setup, survival_setup, battle |
| `SearchBarWidget` | 182 | in 9 scenes; 1 nested |
| `UIEnableIfDLCActive` | 181 | in main_menu, main_menu_02 |
| `TooltipArmorWidget` | 177 | in battle |
| `LoadTutorialWidget` | 175 | in main_menu, main_menu_02 |
| `ConfirmDialogue` | 174 | in battle; 1 nested |
| `TextLocalizerCustomRepository` | 174 | in 7 scenes; listens to ChangeUILanguage |
| `ShipImageDataTable` | 170 | extends `DataTableBase<ShipImageDataTableObject,NDBFKAOICBG>`; in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `IBNCLAPFFFC` | 164 | used by FleetGroupNameWidget |
| `ActivateOtherObjectIfSelected` | 160 | in 7 scenes |
| `PanelBase3D` | 160 | extends `PanelBase` |
| `CopyGameObjectActiveState` | 155 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `AddShipToggleWidget` | 154 | in multiplayer_setup, skirmish_setup, survival_setup |
| `ShipDataTableObject` | 145 | extends `DataTableObject<NDBFKAOICBG>` |
| `TacticalMapIconWidget` | 144 | in war_room, galactica_cic |
| `FunctionsMenuPanelBase` | 137 | extends `PanelBase` |
| `DisableInteractionPanel` | 133 | extends `PanelBase` |
| `StoredReplayWidget` | 133 | in main_menu, main_menu_02 |
| `MissileDataTable` | 128 | munition table; extends `DataTableBase<MissileDataTableObject,LJPOLGLDKBA>`; in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `CGGCGIGABFN` | 127 | used by TurretFocusFireStatWidget |
| `IconDescriptionWidget` | 127 | in war_room |
| `RawImageCopy` | 123 | in main_menu, main_menu_02 |
| `SetLocalizedString` | 122 | in main_menu, dlc5_mission_03, main_menu_02; listens to ChangeUILanguage; 1 nested |
| `Widget3DBase` | 117 |  |
| `CylonFleetIndexTabWidget` | 110 | extends `FleetIndexTabWidget`; in war_room, galactica_cic |
| `UIToggleSpriteSwap` | 107 | in main_menu, main_menu_02 |
| `ShipClassIconFactory` | 105 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `RankLineWidget` | 104 | in war_room, galactica_cic |
| `BonusPenaltyWidget` | 102 | in war_room, galactica_cic |
| `StatusPanel` | 102 | extends `PanelBase`; in multiplayer_setup, skirmish_setup, survival_setup |
| `CEFDAKAPNFE` | 100 | used by MovementReportPanel, PlayCinematicSequenceCampaignAction, NewFleetWidget |
| `IKHJJIPHKID` | 98 | used by ShipListIndexWidget, ColonialFleetIndexWidget |
| `MainMenuCameraAnimation` | 98 | in main_menu, main_menu_02 |
| `BasicHorizontalLayoutGroup` | 92 | in battle |
| `CylonSystemProcessesPanel` | 91 | extends `PanelBase`; in battle |
| `ZoomToHoloInfoButton` | 90 | in war_room, galactica_cic |
| `DropdownCycle` | 88 | in multiplayer_setup |
| `WaitRankedMatchPanel` | 85 | extends `PanelBase`; in multiplayer_setup |
| `UIHideIfMultiplayerOrSkirmish` | 83 | in 7 scenes |
| `ShowTextPanelIfHoveredOrSelected` | 77 | extends `ShowPanelIfHoveredOrSelected`; in main_menu, main_menu_02 |
| `ScrollBeamTexture` | 73 | in dlc5_mission_03 |
| `NKDAGNJJENA` | 64 | used by ShipInfoWidget |
| `RankIconFactory` | 64 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `NameAndValueWidget` | 61 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `UIScaleCanvasReferenceResolutionIfConsole` | 60 | in 8 scenes |
| `CharacterPortraitRepo` | 59 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `ClickHandler` | 57 | 1 nested |
| `HeadTestUI` | 55 |  |
| `UIChangeToggleState` | 53 | in main_menu, main_menu_02 |
| `KMHJJLKFNCF` | 52 | used by BattleManager, WarRoomCrewVeterencyWidget, CylonFleetIndexWidget |
| `UIShowIfPlatform` | 50 | in 7 scenes |
| `UIHideInScenes` | 48 | in 7 scenes |
| `UIShowInScenes` | 48 | in 7 scenes |
| `OpenSelectedFleetPanel` | 47 |  |
| `FleetShipInfoWidget` | 46 |  |
| `TestFriendWidget` | 44 |  |
| `DisableTextureStreaming` | 37 | in war_room, galactica_cic |
| `OverheadMapPanel` | 37 | extends `PanelBase`; in battle |
| `MissileDataTableObject` | 36 | extends `DataTableObject<LJPOLGLDKBA>` |
| `CommandIconFactoryTypeData` | 34 | 1 nested |
| `UIHideInSinglePlayer` | 27 | in 7 scenes |
| `Xb1UserProfileSelector` | 26 | in main_menu, main_menu_02 |
| `BCMONGDJCFB` | 22 | used by FleetIndexTabWidget; struct; 1 nested |
| `SquadronDataTableObject` | 21 | extends `DataTableObject<MEAAHENKKPG>` |
| `OBEHHFGFHCH` | 12 | used by TyliumReportPanel, MapIndexTabWidget, FleetIndexTabWidget; struct |
| `BBEODPAENED` | 7 | scene transition context; 2 nested |
| `CommandIconRemoveRequirements` | 7 | 1 nested |
| `CreditLine` | 7 |  |
| `FadePanel` | 7 | extends `PanelBaseFade`; in multiplayer_setup, skirmish_setup, survival_setup, battle |
| `FunctionMenuOption` | 7 |  |
| `MainMenuBarkAgent` | 7 | extends `BarkAgent`; in main_menu, main_menu_02 |
| `MissileImageDataTable` | 7 | extends `DataTableBase<MissileImageDataTableObject,LJPOLGLDKBA>`; in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `MissileImageDataTableObject` | 7 | extends `DataTableObject<LJPOLGLDKBA>` |
| `PausedPanel` | 7 | extends `PanelBase`; in battle |
| `PerformanceDetailsPanel` | 7 | extends `PanelBase`; in main_menu, main_menu_02 |
| `RankIconFactoryTypeData` | 7 |  |
| `ReinforcementsLoadingPanel` | 7 | extends `PanelBase`; in battle |
| `ShipClassIconFactoryTypeData` | 7 |  |
| `ShipImageDataTableObject` | 7 | extends `DataTableObject<NDBFKAOICBG>` |
| `ShipSelectorColorInfo` | 7 |  |
| `ShowTooltipOnToggle` | 7 |  |
| `TemporaryXB1CursorFix` | 7 | in _startup |
| `TestInviteFriendWidget` | 7 | in multiplayer_setup |
| `UIDisableIfNotNetworkFeatures` | 7 | in main_menu, main_menu_02 |
| `WeaponDataTable` | 7 | weapon display table; extends `DataTableBase<WeaponDataTableObject,EGMNIMDCPGL>`; in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `WeaponDataTableObject` | 7 | extends `DataTableObject<EGMNIMDCPGL>` |
| `ActionIconData` |  | struct |
| `BAPEOPAGDAG` |  | enum: Unacquired, Acquiring, Acquired |
| `BJCPLJNNMJC` |  | enum: PlayerSelection, AISelection |
| `BKJAOFIMMJN` |  | used by WaitPrivateGameWidget; extends `MulticastDelegate` |
| `BLAKIBHFMHD` |  | enum: Colonial, Cylon, PlayerMade, Fleets4k, Fleets8k, Fleets12k … (7) |
| `CALDBMEDBHO` |  | used by WaitPrivateGameWidget; extends `MulticastDelegate` |
| `CECHAJEIOMK` |  | enum: LtColonel, Colonel, Commander, RearAdmiral |
| `CEGPCNOMGBD` |  | enum: FtlInjection, SelectedFleet, ManageFleetLeft, ManageFleetRight, AssignFleet, BuildShipsLeft … (9) |
| `CHJANFKPHFH` |  | used by WaitPrivateGameWidget; extends `MulticastDelegate` |
| `ELGKEJLKEMM` |  | enum: None, Firepower, SGUCampaign, Survival, SinAndSacrifice, Rebirth … (9) |
| `FEDNAJLFKEF` |  | enum: TurretRange, TurretAccuracy, MunitionSalvoSize, DamageReduction, SubsystemRepair, SquadronRepair … (28) |
| `GABEGKFIKFI` |  | enum: Undefined, Unguided, Target, PCM, AreaOfEffect, MultiTarget |
| `HCJINHPGLML` |  | used by ResupplyMunitionModule, PositioningShipSlotWidget, PostWaveSlotWidget; struct; 1 nested |
| `HJJANNPLHKH` |  | enum: ActiveCommanders, PromotionSelect, AssignSelect |
| `IKELJFOLMBF` |  | enum: Unlaunched, Launching, Launched |
| `MNKFPOAIBCF` |  | used by WaitPrivateGameWidget; extends `MulticastDelegate` |
| `PGHFLKNAJDF` |  | enum: None, Carrier, Cruiser, Gunship, Support, Squadron … (9) |

## UI: battle

| Type | IL | Notes |
|---|---:|---|
| `ShipInfoPanel` | 16077 | extends `PanelBase`; in battle; listens to ShipDamaged, AssetDestroyed, ShipRepaired, ShipPostureChanged +18; publishes UIChanged; 4 nested |
| `PostBattlePanel` | 4216 | extends `PanelBase`; in battle; listens to BattleComplete; publishes UIChanged, ProceedPressed; 2 nested |
| `ActionMenu` | 3797 | extends `PanelBase`; in battle; publishes UIChanged, ActionMenuOpened |
| `HeatMap3D` | 2962 | in battle; 3 nested |
| `SelectSubsystemWidget` | 2501 | extends `PanelBase`; in battle; publishes UIChanged; 2 nested |
| `BattleTooltipWidget` | 2407 | extends `PanelBase`; in battle; listens to ShipDamaged, AssetDestroyed, Tick, AssetDamaged +1; 1 nested |
| `QuadrantsDisplay` | 2339 | in 64 scenes; listens to StartSimulation, EndSimulation, StartReplay, EndReplay; 1 nested |
| `SlotInfoWidget` | 2169 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, galactica_cic; 1 nested |
| `PostBattleCommanderInfo` | 1830 | in battle; 1 nested |
| `SelectTargetWidget` | 1704 | extends `PanelBase`; in battle; 1 nested |
| `TurretTargetingPanel` | 1465 | extends `PanelBase`; in battle |
| `ActionMenuButton` | 1336 | in battle; 1 nested |
| `HeightVisualiser` | 1236 | in 21 scenes; listens to ShipAppeared, StartSimulation, EndSimulation, StartReplay +1 |
| `PostBattleCrewVeterencyWidget` | 1136 | extends `CrewVeterencyWidgetBase`; in battle; 1 nested |
| `PostBattleShipList` | 1065 | in battle |
| `BattleUIController` | 1059 | in battle; listens to StartSimulation, EndSimulation, BattleComplete |
| `HeightStalk` | 1025 | in prefabs in shared assets; listens to StartSimulation, StartTeamUpdates, StartReplay, EndReplay +1 |
| `QuadrantSelectWidget` | 977 | in battle |
| `PostBattleStats` | 784 | in battle |
| `LMPIMLHHKDN` | 755 | used by TurretFocusFireStatsPanel |
| `PointCounter` | 755 | in battle; 1 nested |
| `BattleUnitArmorWidget` | 713 | in battle; publishes DetailsChangedPostWave |
| `SlotSelectWidget` | 640 | in battle |
| `BattleNamePanel` | 628 | extends `PanelBase`; in battle; 1 nested |
| `GridRenderer` | 605 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic; listens to StartReplay, EndReplay |
| `OffScreenMouseIndicator` | 523 | in _startup |
| `SelectMunitionWidget` | 504 | extends `PanelBase`; in battle |
| `SelectFlakLocationWidget` | 503 | extends `PanelBase`; in battle |
| `PostBattleGraph` | 485 | in battle |
| `ShipInfoPanelCommandButtonWidget` | 457 | in battle |
| `QuadrantArmourDisplayWidget` | 419 | in battle |
| `Grid` | 390 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, battle, galactica_cic |
| `SelectionLocationWidget` | 337 | extends `PanelBase`; in battle |
| `SelectMultiTargetWidget` | 307 | extends `PanelBase`; in battle |
| `GridMultiFloors` | 282 | in dlc7_mission_07 |
| `PostBattleShipSelectorWidget` | 271 |  |
| `SelectQuadrantWidget` | 247 | extends `PanelBase`; in battle |
| `BattleOptionsWidget` | 234 | extends `PanelBase` |
| `TurretFocusFireStatsPanel` | 213 | extends `PanelBase`; in battle |
| `HPNDMHCACCL` | 212 | used by BattleUnitArmorWidget, UnitArmorWidget, WeaponInfoWidget |
| `PostBattleStatWidget` | 187 | in battle |
| `MoveModePrompts` | 136 | in battle; listens to FTLInjectionMovementModeChanged |
| `KCPIPBMAKDN` | 73 | used by QuadrantSelectWidget |
| `AHEFBENPLBP` | 7 | used by ShipInfoPanel, BoardingWidget, EMPRecoveryWidget |
| `BattleUIOverrideSettings` | 7 | in dlc4_mission_5, dlc4_mission_7 |
| `HighlightRing` | 7 |  |
| `BHHDFBNNPCK` |  | used by SelectMunitionWidget |
| `DHIPLIJGBGO` |  | used by SelectQuadrantWidget |
| `EJHPBKKNPFA` |  | used by SelectTargetWidget, DestructableToggleWidget |
| `KLCLOBBHGBI` |  | used by SelectionLocationWidget |
| `LGCHJDPFLNH` |  | enum: TopRight, TopLeft, BottomRight, BottomLeft |
| `MAMNNMLDDJG` |  | used by SelectSubsystemWidget |
| `OBAIGFKOEFC` |  | used by SelectTargetWidget |

## UI: framework

| Type | IL | Notes |
|---|---:|---|
| `BL.UI.UIWidgetList` | 5721 | in 9 scenes; 12 nested |
| `BL.UI.CollapsibleList` | 1726 | in war_room, galactica_cic; publishes UIChanged; 1 nested |
| `BL.UI.DetectGamepadButtonHeld` | 883 | in 20 scenes |
| `BL.UI.ShowGamepadIcon` | 785 | in 20 scenes; listens to DisabledGamepadButtonsChanged, UIChanged |
| `BL.UI.UIMultiPointLine` | 671 | in battle |
| `BL.UI.AnimateLayoutHeight` | 665 | in war_room, galactica_cic; 1 nested |
| `BL.UI.ConnectWidgetListToSelectable` | 662 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, galactica_cic |
| `BL.UI.ConnectWidgetListToFleetGroupPanel` | 553 | in multiplayer_setup, skirmish_setup, survival_setup |
| `BL.UI.UIFlippable` | 519 | in multiplayer_setup, skirmish_setup, survival_setup, battle; 2 nested |
| `BL.UI.UIScaleToFitContent` | 349 | 1 nested |
| `BL.UI.Extendable.DelayedHoverWidget` | 348 | 1 nested |
| `BL.UI.UIActiveIfOtherActive` | 178 | 1 nested |
| `BL.UI.ConnectWidgetListToOtherList` | 173 |  |
| `BL.UI.TextLocalizer` | 168 | in 20 scenes; listens to ChangeUILanguage |
| `BL.UI.ScrollViewMaxHeight` | 145 | in war_room, galactica_cic |
| `BL.UI.UIWidget` | 133 |  |
| `BL.UI.UIToggleIfSelected` | 112 | in war_room, multiplayer_setup, skirmish_setup, survival_setup, galactica_cic |
| `BL.UI.UIShowIfControlScheme` | 102 | in 20 scenes; listens to ChangeControlScheme |
| `BL.UI.Extendable.ToggleSelectWidget` | 101 |  |
| `BL.UI.UIOnGamepadButtonPressed` | 76 | in multiplayer_setup, skirmish_setup, survival_setup |
| `BL.UI.UICloseDropdownOnDisable` | 75 | in 8 scenes |
| `BL.UI.VersionVisualiser` | 55 | in main_menu, main_menu_02 |
| `BL.UI.UIOffsetIfConsole` | 19 | in 20 scenes |

## Visual effects

| Type | IL | Notes |
|---|---:|---|
| `EANDNKMFJOE` | 21700 | used by PhotonView, PhotonHandler, SupportLogging; extends `KGCFMDNHBIK`; 1 nested |
| `DamageDecals` | 4794 | in 64 scenes; listens to StartSimulation, EndSimulation, Tick, StartReplay +2; 10 nested |
| `KGCFMDNHBIK` | 3297 | extends `PhotonPeer`; 1 nested |
| `Explosions` | 3239 | in 72 scenes; listens to StartSimulation, EndSimulation, Tick, StartReplay +2; 3 nested |
| `CDIFMGFNEIE` | 1030 | used by PhotonHandler; 1 nested |
| `SelectTargetAction` | 954 | extends `ActionBase`; in prefabs in shared assets |
| `FlightPodAnimator` | 782 | in story_mission_12, dlc4_mission_2, dlc6_mission_03, dlc7_mission_08; listens to StartReplay, ReplayPrevious |
| `GEHGODKKFJP` | 764 | used by PhotonAnimatorView |
| `Trail` | 720 | listens to StartSimulation, EndSimulation, Tick |
| `FindFrequencyFXAgent` | 704 |  |
| `SoftNormalsToVertexColor` | 685 | 1 nested |
| `AnimatedRadiusEffectBase` | 587 | extends `RadiusEffectBase`; 1 nested |
| `PlayVideo` | 502 | extends `ICinematic`; in 13 scenes |
| `SupportLogging` | 497 |  |
| `Lightning` | 489 | in prefabs in shared assets |
| `MidgroundGeometryConfigurer` | 449 | in 50 scenes; listens to GraphicsOptionsChanged; 1 nested |
| `ParticleManager` | 447 | in battle; listens to StartSimulation, EndSimulation, BattleComplete, StartReplay +1 |
| `RingSpinner` | 363 | in main_menu, main_menu_02, dlc7_mission_01; listens to StartSimulation, EndSimulation, BattleComplete, StartReplay +1; 1 nested |
| `NNPGHHGOMLG` | 357 | extends `GKILHFGIBIH` |
| `Particle_force` | 343 |  |
| `DamageDecalsTest` | 319 | 1 nested |
| `JKENNLKDFPO` | 297 | extends `PlayableBehaviour` |
| `KLGLFAEDNEA` | 291 | used by PhotonHandler |
| `Particle_force_No_Gravity` | 291 |  |
| `AnimatedCounter` | 278 |  |
| `CopyRotationAxis` | 272 | in war_room, galactica_cic; 1 nested |
| `MLBHBHGDELI` | 260 | used by PhotonAnimatorView, PhotonRigidbodyView, PickupItem |
| `IMGLGBCJBPK` | 189 | used by PhotonTransformView |
| `JHHNHFNGBMM` | 178 | used by PhotonTransformView |
| `CopyLineRendererPositionAndScale` | 169 | in prefabs in shared assets |
| `MidgroundFog` | 141 | in 94 scenes |
| `ParticleSystemRandomBurst` | 140 | in skirmish5_sp_preview, skirmish12_sp_preview |
| `HLNIGGPNCMA` | 131 |  |
| `Spin` | 131 | in quorum_mission_6, dlc4_mission_5, dlc5_mission_03, dlc5_mission_06, dlc5_mission_07, dlc6_mission_04 |
| `Vector3InputField` | 131 |  |
| `NPOKKNLNHAH` | 129 |  |
| `PauseParticleSystemAtTime` | 127 |  |
| `RadiusEffectBase` | 100 |  |
| `DisableIfLowQuality` | 92 | in prefabs in shared assets |
| `CopyRotation` | 82 | in multiplayer_setup, skirmish_setup, survival_setup |
| `PlayTimeline` | 79 | extends `ICinematic` |
| `AEBLBBAMJBO` | 75 | extends `GKHLEEGFNGF` |
| `DPEJKFNOMHN` | 69 | used by PickupItemSimple, PickupItem; struct |
| `SetWorldOffset` | 68 | in prefabs in shared assets |
| `StemColoriser` | 58 |  |
| `RotatePlanet` | 56 |  |
| `RotateQuad` | 56 | in dlc5_mission_03, dlc6_mission_04 |
| `PlayParticlesClip` | 49 | extends `PlayableAsset`; in prefabs in shared assets |
| `KKHBDMJHDJA` | 35 | used by PhotonHandler, ConnectAndJoinRandom |
| `PlayParticlesTrack` | 20 | extends `TrackAsset`; in prefabs in shared assets |
| `SetCustomTeamColour` | 14 | in dlc7_mission_08 |
| `PlayParticlesBehaviour` | 8 | extends `PlayableBehaviour` |
| `DirectionalExplosion` | 7 |  |
| `BAMIJBALLOA` |  | enum: PayloadEncryption, DatagramEncryption |
| `CBBGDJJLKAB` |  | enum: Auth, AuthOnce, AuthOnceWss |
| `IJBLKJABAOL` |  |  |
| `IMAOENOGALA` |  | enum: Custom, Steam, Facebook, Oculus, PlayStation, Xbox … (9) |
| `KILKKPHFBMB` |  | enum: MasterServer, GameServer, NameServer |
| `NDMCKEHMJPE` |  | enum: CreateRoom, JoinRoom, JoinRandomRoom, JoinOrCreateRoom |
| `OJCCPCHMIEA` |  | enum: Uninitialized, PeerCreated, Queued, Authenticated, JoinedLobby, DisconnectingFromMasterserver … (21) |
| `OMPCHEEBICC` |  | enum: eu, us, asia, jp, au, usw … (13) |
| `ValueRangeDescription` |  | struct |

## Unplaced obfuscated types

| Type | IL | Notes |
|---|---:|---|
| `PBJBOLMBNPD` | 169 |  |
| `ADHKOPCPKMC` | 161 |  |
| `CHDPKHPONLG` | 152 |  |
| `FDHOPDMAMJD` | 99 | extends `HHLDFPHIBEM<Object>`; 5 nested |
| `KOLNJELPNKG` | 99 |  |
| `GEAJAHDLLGO` | 87 |  |
| `MBMPEABKGJL` | 73 | struct |
| `OFICBAEBKHE` | 73 |  |
| `HBABCNAJMNH` | 70 | 1 nested |
| `KGGEIOECIEG` | 42 |  |
| `NAMMINOGAFP` | 35 |  |
| `KNGPKFLOPLM` | 19 | extends `KeyedCollection<ANFBAFHBHME,MJOMCAPKFOF>` |
| `MJOMCAPKFOF` | 14 |  |
| `BMNKMMCBOCE` | 13 |  |
| `AGOBCGGLMMG` | 7 |  |
| `CKADAAJMNPH` | 7 | extends `HHLDFPHIBEM<BMNKMMCBOCE>`; 1 nested |
| `DIFBBOFLHFE` | 7 | extends `PropertyAttribute` |
| `DLNGOFMPNKH` | 7 |  |
| `EBALNOBLKMN` | 7 | extends `HHLDFPHIBEM<Object>`; 1 nested |
| `EEBGCFOCAHH` | 7 | extends `HHLDFPHIBEM<Guid>`; 1 nested |
| `FAIDCPNLJMG` | 7 |  |
| `FHJLJLAPMDP` | 7 | extends `Attribute` |
| `FJHHDGPONGI` | 7 |  |
| `FLAELHPALLA` | 7 |  |
| `FMAHPMILDKC` | 7 | extends `HHLDFPHIBEM<NAMMINOGAFP>`; 1 nested |
| `GJAFKAJFGEL` | 7 | extends `HHLDFPHIBEM<KJGDOKJOGOL>`; 1 nested |
| `HACBMKEFAOF` | 7 | extends `HHLDFPHIBEM<KNGPKFLOPLM>`; 1 nested |
| `HHKIFLGMKIN` | 7 | extends `HHLDFPHIBEM<IDictionary>`; 3 nested |
| `HKGPJCNLCGE` | 7 |  |
| `ILOJFIHHCHD` | 7 |  |
| `JDNMFFPPLMH` | 7 | extends `HHLDFPHIBEM<GEAJAHDLLGO>`; 1 nested |
| `KAHCGNJKAIJ` | 7 | extends `HHLDFPHIBEM<KOLNJELPNKG>`; 1 nested |
| `KELMELHICPN` | 7 | extends `HHLDFPHIBEM<FBNJJGOHOMI>`; 1 nested |
| `KMLNCIDCDIO` | 7 | extends `HHLDFPHIBEM<DateTime>`; 1 nested |
| `LBEAECHFMOF` | 7 | extends `HHLDFPHIBEM<Object>`; 1 nested |
| `LDIGLFCPCHC` | 7 | extends `HHLDFPHIBEM<AAEHIBKPHJC>`; 1 nested |
| `LPCMMFJHLEK` | 7 | extends `HHLDFPHIBEM<Type>`; 1 nested |
| `MALMILMMLHG` | 7 |  |
| `MLAPODBPNOC` | 7 |  |
| `MNJGMKOGNJI` | 7 |  |
| `NKHBNMPGLDH` | 7 | extends `HHLDFPHIBEM<DateTimeOffset>`; 1 nested |
| `NOLMAHBCCEE` | 7 |  |
| `OJPFPIGHIII` | 7 | extends `HHLDFPHIBEM<TimeSpan>`; 1 nested |
| `OOAHFJFINCB` | 7 |  |
| `PAHFAHHBIBI` | 7 | extends `HHLDFPHIBEM<FJHHDGPONGI>`; 1 nested |
| `PHIGDHLFADP` | 7 | extends `HLAAHPPEHNF` |
| `PJMJIEEGPJA` | 7 | 1 nested |
| `AAEHIBKPHJC` |  | enum: A, B, C, D, E |
| `AAPHMPLGHFF` |  | used by ScenarioStartingEventProxy |
| `ANFBAFHBHME` |  | enum: Null, Value1, Value2, Value3 |
| `APNENDDECOA` |  | enum: Default, CreateIfNotExists, JoinOrRejoin, RejoinOnly |
| `BGJDKFHEBDI` |  | struct |
| `BKMDKHFNJDK` |  | enum: Ok, Cancel |
| `CAFPMEPBAOL` |  | enum: All, Others, MasterClient, AllBuffered, OthersBuffered, AllViaServer … (7) |
| `CFKMMJLIEEH` |  | enum: InMapShipAndSelectorUI, JustSelectorUI, JustInMapShip |
| `CJHELBBBMCH` |  | enum: DisconnectByServerUserLimit, ExceptionOnConnect, DisconnectByServerTimeout, DisconnectByServerLogic, Exception, InvalidAuthentication … (12) |
| `CLMBECCAMLP` |  | struct |
| `DBMFFJKLIFL` |  |  |
| `EKJNDOPKAPA` |  | enum: Confirmed, Cancelled |
| `ELPMAKNKFBM` |  | enum: White, Red, Blue, Yellow |
| `FAAAPLBFGLG` |  | enum: RadialMenu, ShipInfoPanel, Both |
| `FBNJJGOHOMI` |  | enum: A, B, C, D, E |
| `FNHOFNEHIPA` |  | used by StartEndSimulationEventProxy |
| `GCJEKMODMFD` |  |  |
| `GDMMPIAJMCK` |  | enum: Disconnected, Connecting, Connected, Disconnecting, InitializingApplication |
| `GFHJMNJPKPC` |  | used by TickEventProxy |
| `HBFPBHCADLD` |  | enum: Apply, CalculateButDontApply |
| `HIBJIHLJFBE` |  |  |
| `HMMEHJDIGLH` |  | enum: WithinBoundary, InSlowDownZone, InNoFlyZone |
| `JNBEBANBGNN` |  | used by StartEndReplayEventProxy |
| `KGPCCBNMCNB` |  | enum: DoesntMatter, InDaidalosFleet, NotInDaidalosFleet |
| `KJGDOKJOGOL` |  |  |
| `KMPCHIGDLPP` |  | enum: Horizontal, Vertical, Grid |
| `LPEPNPBPCLL` |  | struct |
| `MFIOPGHMPIA` |  | used by BattleCompleteEventProxy |
| `MHAHFEDGFHF` |  |  |
| `MMNMNBGHOOC` |  |  |
| `NLCMKDIPOCG` |  | used by DestructableSelectedEventProxy |
| `NNKLILPAGIK` |  | enum: OnConnectedToPhoton, OnLeftRoom, OnMasterClientSwitched, OnPhotonCreateRoomFailed, OnPhotonJoinRoomFailed, OnCreatedRoom … (30) |
| `NPEKGNEEEKH` |  | struct |
| `OAKOPPDFDGD` |  | enum: None, Game, Actor, GameAndActor |
| `OFNFEENFOHF` |  | enum: CannotJump, PartialJump, FullJump, AllDestroyed |
| `OLPPOABKHKO` |  | enum: StartCampaign, CompleteAnimationSequence, CompleteStoryMission |
| `OMGHPFFDMDG` |  | enum: AnimationSequence, AddStoryMission, CustomEvent |
| `ONCNNELJGDJ` |  | enum: NotRequired, NotStarted, InProgress, Ready, Failed |
| `PBCEJCEFJLE` |  |  |
| `PCBAEIKDFOC` |  | enum: Create, Snaphot, Disable, DisableRenderer |
| `PEGDFBLNIPA` |  | enum: Spooling, Ready, TechBayOffline, Repairing, Destroyed, JumpedOut … (7) |
| `PKMLHAAGEDO` |  |  |

`BL.` stands for `BlackLab.`.


## Libraries in Assembly-CSharp

Third-party code, listed by namespace.

- **(no namespace)** (261): `<PrivateImplementationDetails>`, `ADOJIKHIJCN`, `BCHABGEFLBJ`, `BCPJNHHDLBM`, `BIDOBGBCOBP`, `CBPDGBEJJOP`, `COCNFMHGMOG`, `CPC_CameraPath`, `CPC_DEMO_UpDown`, `CPC_Point`, `CPC_Visual`, `CSHighlighterController`, `CV_Camera`, `CombineChildren`, `CompoundObjectController`, `ConcaveCollider`, `ConnectAndJoinRandom`, `Control`, `CullArea`, `EGMHGPPEIEI`, `EMMJDIPHFGB`, `F3DAudioController`, `F3DBeam`, `F3DBurnoutExample`, `F3DCurvedBeam`, `F3DDespawn`, `F3DFXController`, `F3DFlameThrower`, `F3DLightning`, `F3DMissile`, `F3DMissileLauncher`, `F3DNebula`, `F3DParticleScale`, `F3DPool`, `F3DPredictTrajectory`, `F3DProjectile`, `F3DPulsewave`, `F3DRandomize`, `F3DRift`, `F3DShotgun`, `F3DTime`, `F3DTrailExample`, `F3DTurnTable`, `F3DTurret`, `F3DWarpJump`, `F3DWarpJumpTunnel`, `F3DWarpTunnel`, `FCHCOEEHOII`, `FCHGMEPCDME`, `FFAHCNJJMFO`, `GotoWaypoint`, `HFDPBHOHHCO`, `HighlighterBase`, `HighlighterConstant`, `HighlighterFlashing`, `HighlighterInteractive`, `HighlighterItem`, `HighlighterOccluder`, `HighlighterRevealer`, `HighlighterSpectrum`, `HighlighterToggle`, `HighlightingPresetLoop`, `IODILGKHFKB`, `InRoomChat`, `KDCCPPFHGHA`, `KMGJBEPLJPJ`, `LOBJMHFDLNC`, `LPBMHIOHHJK`, `LowPassFilterDistanceModifier`, `ManualPhotonViewAllocator`, `MouseLook`, `MoveByKeys`, `NCEONAIKHDC`, `NDPIDPPLIMM`, `NKMHOMGNCML`, `OOGOBAJHKHM`, `OPHFOJCNAGO`, `OnClickDestroy`, `OnClickInstantiate`, `OnJoinedInstantiate`, `OnStartDelete`, `PFCNDPIIPKG`, `PIMGNGHKPCK`, `PJDAHPEHLON`, `PLFHNEIPHGM`, `PanWM`, `PhotonAnimatorView`, `PhotonHandler`, `PhotonLagSimulationGui`, `PhotonRigidbody2DView`, `PhotonRigidbodyView`, `PhotonStatsGui`, `PhotonTransformView`, `PhotonTransformViewPositionModel`, `PhotonTransformViewRotationModel`, `PhotonTransformViewScaleModel`, `PhotonView`, `PhysicsUpdateRate`, `PickupItem`, `PickupItemSimple`, `PickupItemSyncer`, `PunPlayerScores`, `PunTeams`, `PunTurnManager`, `QuitOnEscapeOrBack`, `RotationController`, `ServerSettings`, `SgtAdvancedBelt`, `SgtAtmosphere`, `SgtAtmosphereDepth`, `SgtAtmosphereLighting`, `SgtAtmosphereLights`, `SgtAtmosphereOuter`, `SgtAtmosphereScattering`, `SgtAtmosphereShadows`, `SgtAurora`, `SgtAuroraFadeNear`, `SgtAuroraMainTex`, `SgtAuroraModel`, `SgtAutoDestroy`, `SgtBelt`, `SgtBeltAsteroid`, `SgtBeltLighting`, `SgtBeltLights`, `SgtBeltShadows`, `SgtBoundsD`, `SgtBoundsL`, `SgtBox`, `SgtBoxStarfield`, `SgtCameraDepth`, `SgtCloudsphere`, `SgtCloudsphereDepth`, `SgtCloudsphereFade`, `SgtCloudsphereLighting`, `SgtCloudsphereLights`, `SgtCloudsphereModel`, `SgtCloudsphereShadows`, `SgtComponentPool`, `SgtCustomBelt`, `SgtCustomStarfield`, `SgtDebris`, `SgtDebrisGrid`, `SgtDebrisSpawner`, `SgtDebrisVelocity`, `SgtDebugMesh`, `SgtDepth`, `SgtDepthTextureMode`, `SgtDisplacedMesh`, `SgtEllipticalStarfield`, `SgtFlare`, `SgtFlareMaterial`, `SgtFlareMesh`, `SgtFlareModel`, `SgtGravityReceiver`, `SgtGravitySource`, `SgtGui`, `SgtHideWireframe`, `SgtJovian`, `SgtJovianDepth`, `SgtJovianLighting`, `SgtJovianLights`, `SgtJovianModel`, `SgtJovianScattering`, `SgtJovianShadows`, `SgtKeyboardMove`, `SgtKeyboardThruster`, `SgtLightning`, `SgtLightningSpawner`, `SgtMouseLook`, `SgtMouseLookFree`, `SgtMouseSpawn`, `SgtMouseZoom`, `SgtMove`, `SgtNebulaStarfield`, `SgtObjectPool`, `SgtObserver`, `SgtPointStar`, `SgtPointStarfield`, `SgtProceduralSystem`, `SgtProminence`, `SgtProminencePlane`, `SgtQuads`, `SgtQuadsModel`, `SgtRaycastDepth`, `SgtRing`, `SgtRingFade`, `SgtRingLighting`, `SgtRingLights`, `SgtRingMainTexFilter`, `SgtRingMesh`, `SgtRingModel`, `SgtRingShadow`, `SgtRingShadows`, `SgtRotate`, `SgtShadow`, `SgtShadowLayer`, `SgtShape`, `SgtShapeGroup`, `SgtSimpleBelt`, `SgtSimpleOrbit`, `SgtSimplex`, `SgtSineStarfield`, `SgtSingularity`, `SgtSingularityModel`, `SgtSkysphere`, `SgtSkysphereModel`, `SgtSnapToTerrain`, `SgtSpacetime`, `SgtSpacetimeBomb`, `SgtSpacetimeBombs`, `SgtSpacetimeWell`, `SgtSphere`, `SgtSphereShadow`, `SgtSpiralStarfield`, `SgtStarSurfaceNoiseGen`, `SgtStarfieldFadeFar`, `SgtStarfieldFadeNear`, `SgtStaticStar`, `SgtStaticStarfield`, `SgtTerrain`, `SgtTerrainCubeMaterials`, `SgtTerrainFace`, `SgtTerrainHeightmap`, `SgtTerrainMaterial`, `SgtTerrainModifier`, `SgtTerrainNeighbour`, `SgtTerrainObject`, `SgtTerrainPlane`, `SgtTerrainRidgedSimplex`, `SgtTerrainSimplex`, `SgtTerrainSpawner`, `SgtThruster`, `SgtThrusterRoll`, `SgtThrusterScale`, `SgtTwirl`, `SgtVector2D`, `SgtVector3D`, `SgtVector3L`, `SgtVelocity`, `ShowStatusWhenConnecting`, `SmoothSyncMovement`, `SteamManager`, `SupportLogger`, `TorchSlider`, `Torchelight`, `Torchslider2`, `VelociraptorController`, `debris_force`, `debris_force_big`, `demo_scene_control`, `demo_scene_control_old`, `destroy`, `fire_wiggle`, `flickering`, `gui`, `light_control`, `lookAt`, `smoke_force`, `smoky_explosion`, `sound_delay`, `wind_rot`
- **<PrivateImplementationDetails>{FE6E60D7-50FD-403C-BDB7-3D4433646CFA}** (1): `__BB_OBFUSCATOR_VERSION_1_24_7`
- **ColliderView** (12): `ANAKCKDCNPM`, `APLEAGNDPGB`, `BBKNMKBOAPG`, `CJNGENDAGJE`, `DHIAOPNLKIH`, `EGKHMCPMEHJ`, `EOKLJBGMBJM`, `GHMMCNJGIGI`, `HBHGLEJCLHP`, `HJHBCGIEAHG`, `JIPJDKPOPDD`, `NCCCOBCDONP`
- **DataPlatform** (2): `BIJHNDHBICH`, `GBPAMIILAMC`
- **ExitGames.Client.DemoParticle** (1): `OLFEPIBCGJP`
- **ExitGames.Client.GUI** (2): `ENLOKNPPOHK`, `MJOOEHEGNJI`
- **ExitGames.UtilityScripts** (5): `ButtonInsideScrollList`, `JANLKEOHBEH`, `PlayerRoomIndexing`, `TextButtonTransition`, `TextToggleIsOnTransition`
- **Flames** (1): `PanWM`
- **FlowCanvas** (24): `BinderConnection`, `BinderConnection`1`, `DynamicPortDefinition`, `Flow`, `FlowBreak`, `FlowGraph`, `FlowHandler`, `FlowInput`, `FlowNode`, `FlowOutput`, `FlowReturn`, `FlowScript`, `FlowScriptBase`, `FlowScriptController`, `IEditorMenuCallbackReceiver`, `Port`, `TypeConverter`, `ValueHandlerObject`, `ValueHandler`1`, `ValueInput`, `ValueInput`1`, `ValueOutput`, `ValueOutput`1`, `Wild`
- **FlowCanvas.Macros** (4): `Macro`, `MacroInputNode`, `MacroNodeWrapper`, `MacroOutputNode`
- **FlowCanvas.Nodes** (334): `AND`, `ANDMerge`, `AddComponent`1`, `AddDictionaryItem`1`, `AddListItem`1`, `AnimatorEvents`, `AnyEqual`, `AnyGreaterEqualThan`, `AnyGreaterThan`, `AnyLessEqualThan`, `AnyLessThan`, `AnyNotEqual`, `ApplicationPauseEvent`, `ApplicationQuitEvent`, `BaseReflectedConstructorNode`, `BaseReflectedExtractorNode`, `BaseReflectedFieldNode`, `BaseReflectedMethodNode`, `BooleanEqual`, `BooleanNotEqual`, `Break`, `Buffer`1`, `CSharpAutoCallbackEvent`, `CSharpEventCallback`, `Cache`1`, `CallableActionNode`, `CallableActionNodeBase`, `CallableActionNode`1`, `CallableActionNode`10`, `CallableActionNode`2`, `CallableActionNode`3`, `CallableActionNode`4`, `CallableActionNode`5`, `CallableActionNode`6`, `CallableActionNode`7`, `CallableActionNode`8`, `CallableActionNode`9`, `CallableFunctionNodeBase`, `CallableFunctionNode`1`, `CallableFunctionNode`10`, `CallableFunctionNode`11`, `CallableFunctionNode`2`, `CallableFunctionNode`3`, `CallableFunctionNode`4`, `CallableFunctionNode`5`, `CallableFunctionNode`6`, `CallableFunctionNode`7`, `CallableFunctionNode`8`, `CallableFunctionNode`9`, `CastTo`1`, `Cast`1`, `Chance`, `CharacterControllerEvents`, `ClearDictionary`, `ClearList`, `CodeEvent`, `CodeEventBase`, `CodeEvent`1`, `Collision2DEvents`, `CollisionEvents`, `ConditionalUpdateEvent`, `ConstructionEvent`, `ConvertTo`1`, `Cooldown`, `CoroutineState`, `CreateCollection`1`, `CreateDictionary`1`, `CustomEvent`, `CustomEvent`1`, `CustomFunctionCall`, `CustomFunctionEvent`, `CustomObjectWrapper`, `CustomObjectWrapper`1`, `DampFloat`, `DampVector3`, `DebugEvent`, `DelegateCallbackEvent`, `DeltaTimed`, `DeltaTimedVector3`, `DictionaryContainsKey`1`, `DisableEvent`, `DoOnce`, `Dummy`, `EnableEvent`, `EventNode`, `EventNode`1`, `EventUniversalDelegate`, `EventUniversalDelegate`1`, `EventUniversalDelegate`10`, `EventUniversalDelegate`2`, `EventUniversalDelegate`3`, `EventUniversalDelegate`4`, `EventUniversalDelegate`5`, `EventUniversalDelegate`6`, `EventUniversalDelegate`7`, `EventUniversalDelegate`8`, `EventUniversalDelegate`9`, `ExtractAnimationCurve`, `ExtractBounds`, `ExtractCollision`, `ExtractCollision2D`, `ExtractColor`, `ExtractContactPoint`, `ExtractContactPoint2D`, `ExtractKeyFrame`, `ExtractQuaternion`, `ExtractRay`, `ExtractRaycastHit`, `ExtractRaycastHit2D`, `ExtractRect`, `ExtractVector2`, `ExtractVector3`, `ExtractVector4`, `ExtractorNode`, `ExtractorNode`3`, `ExtractorNode`4`, `ExtractorNode`5`, `ExtractorNode`6`, `ExtractorNode`7`, `Finish`, `FixedUpdateEvent`, `FlipFlop`, `FloatAdd`, `FloatDivide`, `FloatEqual`, `FloatGreaterEqualThan`, `FloatGreaterThan`, `FloatInvert`, `FloatLessEqualThan`, `FloatLessThan`, `FloatModulo`, `FloatMultiply`, `FloatNotEqual`, `FloatSnap`, `FloatSubtract`, `FlowControlNode`, `ForEach`, `ForEach`1`, `ForLoop`, `GeneratedKeyAttribute`, `GetChildTransforms`, `GetComponent`1`, `GetDictionaryItem`1`, `GetFirstListItem`1`, `GetLastListItem`1`, `GetListItemIndex`, `GetListItem`1`, `GetOtherVariable`1`, `GetRandomListItem`1`, `GetSharpEvent`, `GetVariable`1`, `Identity`1`, `InputAxisEvent`, `InputButtonEvents`, `InputCustomAxisEvent`, `InsertListItem`1`, `Instantiate`1`, `IntegerAdd`, `IntegerDivide`, `IntegerEqual`, `IntegerGreaterEqualThan`, `IntegerGreaterThan`, `IntegerInvert`, `IntegerLessEqualThan`, `IntegerLessThan`, `IntegerModulo`, `IntegerMultiply`, `IntegerNotEqual`, `IntegerSnap`, `IntegerSubtract`, `IsNotNull`, `IsOfType`, `JitConstructorNode`, `JitExtractorNode`, `JitFieldNode`, `JitMethodNode`, `KeyboardEvents`, `LatchBool`, `LatchInt`, `LateUpdateEvent`, `LatentActionNode`, `LatentActionNodeBase`, `LatentActionNode`1`, `LatentActionNode`10`, `LatentActionNode`2`, `LatentActionNode`3`, `LatentActionNode`4`, `LatentActionNode`5`, `LatentActionNode`6`, `LatentActionNode`7`, `LatentActionNode`8`, `LatentActionNode`9`, `LogText`, `LogValue`, `Merge`, `MessageEventNode`1`, `MouseAgent2DEvents`, `MouseAgentEvents`, `MouseEvents`, `MousePickEvent`, `MoveTo`, `MultiToggle`, `NOT`, `NewBounds`, `NewColor`, `NewGameObject`, `NewQuaternion`, `NewRay`, `NewRect`, `NewScriptableObject`1`, `NewVector2`, `NewVector3`, `NewVector4`, `OR`, `ORMerge`, `ObjectStateEvents`, `OscillatorEvent`, `OwnerVariable`, `ParamDef`, `ParamMode`, `ParametresDef`, `ParticleCollision2DEvents`, `ParticleCollisionEvents`, `PickValue`1`, `PureFunctionNodeBase`, `PureFunctionNode`1`, `PureFunctionNode`10`, `PureFunctionNode`11`, `PureFunctionNode`2`, `PureFunctionNode`3`, `PureFunctionNode`4`, `PureFunctionNode`5`, `PureFunctionNode`6`, `PureFunctionNode`7`, `PureFunctionNode`8`, `PureFunctionNode`9`, `PureReflectedExtractorNode`, `PureReflectedFieldNode`, `PureReflectedMethodNode`, `PureReflectionConstructorNode`, `Random`, `ReadFlowParameter`1`, `ReflectedConstructorNodeWrapper`, `ReflectedDelegateEvent`, `ReflectedExtractorNodeWrapper`1`, `ReflectedFieldNodeWrapper`, `ReflectedMethodBaseNodeWrapper`, `ReflectedMethodNodeWrapper`, `ReflectedMethodRegistrationOptions`, `ReflectedNodesHelper`, `ReflectedUnityEvent`, `RelayValueInputBase`, `RelayValueInput`1`, `RelayValueOutputBase`, `RelayValueOutput`1`, `RemapFloat`, `RemapVector3`, `RemoveDictionaryKey`1`, `RemoveListItemAt`1`, `RemoveListItem`1`, `Return`, `SelectOnBool`1`, `SelectOnEnum`1`, `SelectOnInt`1`, `SelectOnString`1`, `SelectOnTag`1`, `SendEvent`, `SendEvent`1`, `SendGlobalEvent`, `SendGlobalEvent`1`, `Sequence`, `SetListItem`1`, `SetOtherVariable`1`, `SetVariable`1`, `SharpEvent`, `SharpEvent`1`, `ShuffleList`1`, `SimplexNode`, `SimplexNodeWrapper`1`, `Split`, `StartEvent`, `StaticCodeEvent`, `StaticCodeEventBase`, `StaticCodeEvent`1`, `SwitchBool`, `SwitchComparison`, `SwitchEnum`, `SwitchInt`, `SwitchString`, `SwitchTag`, `SwitchValue`1`, `TagVariable`, `ToArray`1`, `ToList`1`, `Toggle`, `TransformEvents`, `Trigger2DEvents`, `TriggerEvents`, `TryCatch`, `TryGetValue`1`, `UIButtonEvent`, `UIDropdownEvent`, `UIInputFieldEvent`, `UIPointerEvents`, `UIScrollbarEvent`, `UISliderEvent`, `UIToggleEvent`, `UnityEventAutoCallbackEvent`, `UnityEventCallbackEvent`, `UniversalDelegate`, `UniversalDelegateParam`, `UniversalDelegateParam`1`, `UniversalDelegateParam`2`, `UpdateEvent`, `VariableChangedEvent`, `VariableNode`, `Vector3Add`, `Vector3Divide`, `Vector3Equal`, `Vector3Invert`, `Vector3Multiply`, `Vector3NotEqual`, `Vector3Subtract`, `VisibilityEvents`, `Wait`, `WaitForEndOfFrame`, `WaitForOneFrame`, `WaitForPhysicsFrame`, `WaitUntil`, `WaitWhile`, `While`, `WriteFlowParameter`1`, `XOR`, `XORMerge`
- **FlowCanvas.Nodes.Legacy** (22): `PureReflectedFieldNode`, `PureReflectedMethodNode`, `ReflectedActionNode`, `ReflectedActionNode`1`, `ReflectedActionNode`2`, `ReflectedActionNode`3`, `ReflectedActionNode`4`, `ReflectedActionNode`5`, `ReflectedActionNode`6`, `ReflectedActionNode`7`, `ReflectedActionNode`8`, `ReflectedFieldNode`, `ReflectedFunctionNode`1`, `ReflectedFunctionNode`2`, `ReflectedFunctionNode`3`, `ReflectedFunctionNode`4`, `ReflectedFunctionNode`5`, `ReflectedFunctionNode`6`, `ReflectedFunctionNode`7`, `ReflectedFunctionNode`8`, `ReflectedFunctionNode`9`, `ReflectedMethodNode`
- **FlyingWormConsole3** (1): `ConsoleProRemoteServer`
- **FullSerializer** (29): `fsAotCompilationManager`, `fsAotConfiguration`, `fsAotVersionInfo`, `fsBaseConverter`, `fsConfig`, `fsContext`, `fsConverter`, `fsConverterRegistrar`, `fsData`, `fsDataType`, `fsDirectConverter`, `fsDirectConverter`1`, `fsDuplicateVersionNameException`, `fsForwardAttribute`, `fsGlobalConfig`, `fsIAotConverter`, `fsISerializationCallbacks`, `fsIgnoreAttribute`, `fsJsonParser`, `fsJsonPrinter`, `fsMemberSerialization`, `fsMetaType`, `fsMissingVersionConstructorException`, `fsObjectAttribute`, `fsObjectProcessor`, `fsPropertyAttribute`, `fsResult`, `fsSerializer`, `fsTypeExtensions`
- **FullSerializer.Internal** (24): `fsArrayConverter`, `fsCyclicReferenceManager`, `fsDateConverter`, `fsDictionaryConverter`, `fsEnumConverter`, `fsForwardConverter`, `fsGuidConverter`, `fsIEnumerableConverter`, `fsKeyValuePairConverter`, `fsMetaProperty`, `fsNullableConverter`, `fsOption`, `fsOption`1`, `fsPortableReflection`, `fsPrimitiveConverter`, `fsReflectedConverter`, `fsReflectionUtility`, `fsSerializationCallbackProcessor`, `fsSerializationCallbackReceiverProcessor`, `fsTypeCache`, `fsTypeConverter`, `fsVersionManager`, `fsVersionedType`, `fsWeakReferenceConverter`
- **FullSerializer.Internal.Converters** (1): `UnityEvent_Converter`
- **FullSerializer.Internal.DirectConverters** (9): `AnimationCurve_DirectConverter`, `Bounds_DirectConverter`, `GUIStyleState_DirectConverter`, `GUIStyle_DirectConverter`, `Gradient_DirectConverter`, `Keyframe_DirectConverter`, `LayerMask_DirectConverter`, `RectOffset_DirectConverter`, `Rect_DirectConverter`
- **GetXSTSTokenPlugin** (1): `KICEGKMNGPO`
- **Jacovone** (6): `DistributeOnPath`, `MEGIKFHCGFD`, `PathMagic`, `PathMagicAnimator`, `PathMagicJoint`, `Waypoint`
- **Jacovone.CameraTools** (1): `PathMagicFollower`
- **Jacovone.Meshes** (3): `PathMagicMesh`, `PathMagicRoad`, `PathMagicTorus`
- **LlockhamIndustries.Decals** (66): `Additive`, `AlbedoPropertyGroup`, `CameraData`, `CastMethod`, `CollisionCondition`, `CollisionData`, `CollisionPrinter`, `Cull`, `CursorPositioner`, `DecalMaskMethod`, `Deferred`, `DynamicDecalSettings`, `DynamicDecals`, `EmissivePropertyGroup`, `Fade`, `FadeType`, `FadeWrapMode`, `Forward`, `Frequency`, `Gloss`, `GlossPropertyGroup`, `GlossType`, `MaskMethod`, `Metallic`, `MetallicPropertyGroup`, `Modifier`, `ModifierManager`, `Multiplicative`, `NineSprite`, `NineSpritePiece`, `Normal`, `NormalPropertyGroup`, `ParticleCollisionPrinter`, `PoolInstance`, `PoolItem`, `Positioner`, `PrintParent`, `PrintSelection`, `Printer`, `PrinterOverlap`, `Projection`, `ProjectionBlocker`, `ProjectionData`, `ProjectionLayer`, `ProjectionPool`, `ProjectionProperty`, `ProjectionRenderer`, `ProjectionType`, `PropertyType`, `RandomScale`, `RayCollisionPrinter`, `RayPositioner`, `RayPrinter`, `RenderingPaths`, `ReplacementPass`, `RotationSource`, `SceneLayers`, `ShaderReplacement`, `ShaderReplacementType`, `ShapePropertyGroup`, `SheetAnimator`, `Specular`, `SpecularPropertyGroup`, `SystemPath`, `TransparencyType`, `Unlit`
- **LlockhamIndustries.ExtensionMethods** (7): `ArrayExtensionMethods`, `GameObjectExtensionMethods`, `IntExtensionMethods`, `LayerMaskExtensionMethods`, `TransformExtensionMethods`, `Vector2ExtensionMethods`, `Vector3ExtensionMethods`
- **LlockhamIndustries.Misc** (54): `AnimatedScale`, `Bleeder`, `Blood`, `BoxSelection`, `Cannon`, `ClampedAction`, `ClampedCursor`, `CollisionSpawner`, `DebugEntry`, `DebugManager`, `Destructable`, `DestructableManager`, `ExampleWeaponController`, `FirstPersonCharacterController`, `FreeCameraController`, `GenericCameraController`, `Goo`, `GooController`, `GooManager`, `GooType`, `HeightDestructor`, `HitScanWeaponController`, `LaserGuider`, `LaserSpawner`, `LiquidBody`, `LiquidSpawner`, `Locomotion`, `LocomotionAction`, `LocomotionController`, `LocomotionTarget`, `ParticleCollision`, `ParticleCollisionSpawner`, `ParticleDissipate`, `ParticleWeaponController`, `Press`, `ProjectileSpawner`, `Ragdoll`, `SceneFadeIn`, `SceneMenu`, `SceneSingleton`, `Selectable`, `SelectionController`, `Selector`, `SpawnAction`, `StarGenerator`, `TargetedCameraController`, `TestTrigger`, `TimedDestructor`, `Trap`, `TrapState`, `VSyncDisable`, `Weapon`, `WeaponController`, `WeaponState`
- **LlockhamIndustries.VR** (6): `Hand`, `MovementController`, `VRController`, `VRPlayspace`, `WeaponController`, `WeaponMode`
- **MidGroundBaker** (1): `MidGroundCluster`
- **NodeCanvas.Framework** (35): `ActionList`, `ActionTask`, `ActionTask`1`, `BBParameter`, `BBParameter`1`, `Blackboard`, `BlackboardOnlyAttribute`, `CanvasGroup`, `ConditionList`, `ConditionTask`, `ConditionTask`1`, `Connection`, `GlobalBlackboard`, `Graph`, `GraphInfoAttribute`, `GraphOwner`, `GraphOwner`1`, `IBlackboard`, `IGraphAssignable`, `IGraphElement`, `IInvokable`, `IReflectedWrapper`, `ISubParametersContainer`, `ISubTasksContainer`, `ITaskAssignable`, `ITaskAssignable`1`, `ITaskSystem`, `IUpdatable`, `Node`, `Status`, `Task`, `ToolbarMenuItemAttribute`, `Variable`, `VariableSeperator`, `Variable`1`
- **NodeCanvas.Framework.Internal** (28): `BBObjectParameter`, `BlackboardSource`, `GraphSerializationData`, `MissingAction`, `MissingBBParameterType`, `MissingCondition`, `MissingConnection`, `MissingNode`, `MissingVariableType`, `ReflectedAction`, `ReflectedActionWrapper`, `ReflectedAction`1`, `ReflectedAction`2`, `ReflectedAction`3`, `ReflectedAction`4`, `ReflectedAction`5`, `ReflectedAction`6`, `ReflectedFunctionWrapper`, `ReflectedFunction`1`, `ReflectedFunction`2`, `ReflectedFunction`3`, `ReflectedFunction`4`, `ReflectedFunction`5`, `ReflectedFunction`6`, `ReflectedFunction`7`, `ReflectedWrapper`, `TaskAgentParameter`, `fsBBParameterProcessor`
- **ParadoxNotion** (24): `Alignment2x2`, `Alignment3x3`, `ButtonKeys`, `CollisionTypes`, `ColorUtils`, `CompactStatus`, `CompareMethod`, `CurveUtils`, `EventData`, `EventData`1`, `GUIStyleUtils`, `HierarchyTree`, `MouseClickEvent`, `MouseInteractionTypes`, `OperationMethod`, `OperationTools`, `PlanarDirection`, `PlayDirections`, `PressTypes`, `RectUtils`, `ReflectionTools`, `StringUtils`, `TriggerTypes`, `TypeConverter`
- **ParadoxNotion.Design** (24): `CallbackAttribute`, `CategoryAttribute`, `ColorAttribute`, `DelayedFieldAttribute`, `DescriptionAttribute`, `DoNotListAttribute`, `DrawerAttribute`, `ExecutionPriorityAttribute`, `ExposeAsDefinitionAttribute`, `ExposeFieldAttribute`, `ForceObjectFieldAttribute`, `IconAttribute`, `LayerFieldAttribute`, `MinValueAttribute`, `NameAttribute`, `PopupFieldAttribute`, `ProtectedSingletonAttribute`, `RequiredFieldAttribute`, `ShowButtonAttribute`, `ShowIfAttribute`, `SliderFieldAttribute`, `SpoofAOTAttribute`, `TagFieldAttribute`, `TextAreaFieldAttribute`
- **ParadoxNotion.Internal** (1): `AOTDummy`
- **ParadoxNotion.Serialization** (11): `DeserializeFromAttribute`, `IMissingRecoverable`, `JSONSerializer`, `SerializedConstructorInfo`, `SerializedEventInfo`, `SerializedFieldInfo`, `SerializedMethodBaseInfo`, `SerializedMethodInfo`, `SerializedTypeInfo`, `fsRecoveryProcessor`2`, `fsUnityObjectConverter`
- **ParadoxNotion.Serialization.FullSerializer** (25): `fsAotCompilationManager`, `fsBaseConverter`, `fsConfig`, `fsContext`, `fsConverter`, `fsConverterRegistrar`, `fsData`, `fsDataType`, `fsDirectConverter`, `fsDirectConverter`1`, `fsDuplicateVersionNameException`, `fsForwardAttribute`, `fsGlobalConfig`, `fsIgnoreAttribute`, `fsJsonParser`, `fsJsonPrinter`, `fsMemberSerialization`, `fsMetaType`, `fsMissingVersionConstructorException`, `fsObjectAttribute`, `fsObjectProcessor`, `fsPropertyAttribute`, `fsResult`, `fsSerializer`, `fsTypeExtensions`
- **ParadoxNotion.Serialization.FullSerializer.Internal** (22): `fsArrayConverter`, `fsCyclicReferenceManager`, `fsDateConverter`, `fsDictionaryConverter`, `fsEnumConverter`, `fsForwardConverter`, `fsGuidConverter`, `fsIEnumerableConverter`, `fsKeyValuePairConverter`, `fsMetaProperty`, `fsNullableConverter`, `fsOption`, `fsOption`1`, `fsPortableReflection`, `fsPrimitiveConverter`, `fsReflectedConverter`, `fsReflectionUtility`, `fsTypeCache`, `fsTypeConverter`, `fsVersionManager`, `fsVersionedType`, `fsWeakReferenceConverter`
- **ParadoxNotion.Serialization.FullSerializer.Internal.DirectConverters** (9): `AnimationCurve_DirectConverter`, `Bounds_DirectConverter`, `GUIStyleState_DirectConverter`, `GUIStyle_DirectConverter`, `Gradient_DirectConverter`, `Keyframe_DirectConverter`, `LayerMask_DirectConverter`, `RectOffset_DirectConverter`, `Rect_DirectConverter`
- **ParadoxNotion.Services** (4): `Logger`, `MessageRouter`, `MonoManager`, `Threader`
- **Photon** (2): `MonoBehaviour`, `PunBehaviour`
- **Photon.Chat** (16): `ACLPCBANHAJ`, `AFALEPBDAEG`, `AFONAHLHBKK`, `BLDBFKACLKL`, `COPDCKKKLDO`, `CPENMJBHEPO`, `GMLBOBPMBBD`, `HKGPJCNLCGE`, `HLNIGGPNCMA`, `IMAOENOGALA`, `JAIOFHLCMMJ`, `JEFNFGPJOAA`, `MNJGMKOGNJI`, `NFEKFCOJCMM`, `NFIHFNGLABM`, `PDJOLGFILCI`
- **Photon.Realtime** (2): `BOFKLOOHHNA`, `GKILHFGIBIH`
- **RenderHeads.Media.AVProVideo** (43): `ADFOIOICBIK`, `AIHCNDHLMPL`, `ALANFFLLCFB`, `AMJJBMMKOEM`, `APAKOODNLOB`, `ApplyToMaterial`, `ApplyToMesh`, `AudioOutput`, `BBKOOBMFHGN`, `CKJFOBINEMM`, `CLNFNOKGHAE`, `CNDIJEIHIGH`, `CPHBBDJOFFN`, `CubemapCube`, `DebugOverlay`, `DisplayBackground`, `DisplayIMGUI`, `DisplayUGUI`, `FAJAGEHIPBG`, `FHOJIPLLKJK`, `GJHPHILNJMM`, `HKGPJCNLCGE`, `HPEPPLJILHL`, `IDNBLLPJDIP`, `JIHKGBOMAMD`, `JJGNMBEIEBE`, `LJLMGDPDLJE`, `LJPFMMANIKJ`, `LNAPIHHGDGC`, `MHOJJIONMLM`, `MediaPlayer`, `MediaPlayerEvent`, `MediaPlaylist`, `NBLGEJOKFIH`, `NEMMGFAPABP`, `NGKILJPNMKO`, `OHKHBILJEBB`, `POHDMJFHION`, `PlaylistMediaPlayer`, `StreamParser`, `StreamParserEvent`, `SubtitlesUGUI`, `UpdateStereoMaterial`
- **RenderHeads.Media.AVProVideo.Demos** (16): `AutoRotate`, `ChangeAudioTrack`, `ChangeStereoMode`, `ChangeVideoExample`, `DemoInfo`, `FrameExtract`, `LoadFromBuffer`, `LoadFromBufferInChunks`, `Mapping3D`, `NativeMediaOpen`, `PlaybackSync`, `SampleApp_Multiple`, `SimpleController`, `StartEndPoint`, `VCR`, `VideoTrigger`
- **Unity.IO.Compression** (27): `ABPOLFNPHGG`, `BNKFLLMEJMM`, `DECILBIMHDH`, `FEABOFBHHIN`, `FODJLMBIIFB`, `FPLCAKLKPLM`, `GBGHHHGPPPD`, `GEEJKJJNKCH`, `GIPMIDGCHKG`, `GLEFOFNHFAK`, `GLLBFIKGFEP`, `HADLBPHNGIE`, `HBLFPHLIIJG`, `IBCCEEHIOEO`, `InvalidDataException`, `JEBILNCNNNN`, `JLFOCOHBNJG`, `JNLOGEIGCAJ`, `KGNBMEAGIPD`, `MCNMHCDJNPG`, `MIAOCEPLMKM`, `NIDKKAMGBDK`, `NLEAGLAOENG`, `OHNDNDPLMBB`, `OHPEMPBNLCN`, `PBJNBIJEGIJ`, `PJFACKOJNMJ`
- **UnityEngine.EventSystems** (1): `GamePadInputModule`
- **UnityEngine.EventSystems.Extensions** (1): `AimerInputModule`
- **UnityEngine.PostProcessing** (47): `AMGPGKGBILJ`, `AmbientOcclusionModel`, `AntialiasingModel`, `BHIFJLNHCOK`, `BloomModel`, `BuiltinDebugViewsModel`, `CLNONPGCACF`, `CNLNCNEOKGP`, `CNOOONKMDFE`, `COFAFPCNGOA`, `ChromaticAberrationModel`, `ColorGradingCurve`, `ColorGradingModel`, `DFONIKCGEAP`, `DHMCOOJECNG`, `DepthOfFieldModel`, `DitheringModel`, `EFCMLGKHBJL`, `EyeAdaptationModel`, `FDOPIPGLPEB`, `FFKJJCJDJDE`, `FogModel`, `GHIFBGDMDEG`, `GOEGEHPEJLP`, `GrainModel`, `IBDDMLACJPI`, `IKPCILPNNKK`, `KCHNAICMNJC`, `KFECJEHNILD`, `KMMBFFGPAPE`, `MDLGFFMAGLL`, `MHCIMEOPPBE`, `MotionBlurModel`, `NAGELOPPHMN`, `NFBJEHAIBMK`, `OGCNHDLHIAK`, `PDBLPJPIFLC`, `PEHKNCNPJNO`, `PICCNLJOONC`, `PIKCMOCAMNL`, `PODKGCAABJM`, `PostProcessingBehaviour`, `PostProcessingModel`, `PostProcessingProfile`, `ScreenSpaceReflectionModel`, `UserLutModel`, `VignetteModel`
- **UnityEngine.UI** (3): `ExtensionsToggle`, `ExtensionsToggleGroup`, `ReturnKeyTriggersButton`
- **UnityEngine.UI.Extensions** (100): `AAFAHLEOHOC`, `AEIMDIPKPKJ`, `Accordion`, `AccordionElement`, `AutoCompleteComboBox`, `BFDJDPBLOGK`, `BOEOCOBICOL`, `BestFitOutline`, `BoundTooltipItem`, `BoundTooltipTrigger`, `CIPFJNLAAHF`, `CNHAGIGFPHI`, `ColorPickerTester`, `ComboBox`, `CurvedLayout`, `CurvedText`, `CylinderText`, `DiamondGraph`, `DragCorrector`, `DropDownList`, `DropDownListItem`, `EDNMBBHCKGC`, `ExampleSelectable`, `FPPHIAFCHFG`, `FlowLayoutGroup`, `Gradient`, `HFEKDFCOJEK`, `HSVPicker`, `HexRGB`, `HorizontalScrollSnap`, `HoverTooltip`, `HsvBoxSelector`, `HsvSliderPicker`, `IFCBPGMBPMJ`, `ININIBEADAM`, `ImageExtended`, `InputFieldEnterSubmit`, `InputFocus`, `JFLIJMFDOCD`, `JKOIHENAGED`, `JOFJMADOBCB`, `KNCIGFJJNBA`, `LJDDNKIBILI`, `LJHMFHLBCNP`, `LLOCLFBINPC`, `LetterSpacing`, `NFHGFMHELJB`, `NicerOutline`, `ObjectComponent`, `ObjectIdentifier`, `PDLKOBAGPEH`, `PKFPEOIACGH`, `PPIViewer`, `RadialLayout`, `RaycastMask`, `ReorderableList`, `ReorderableListContent`, `ReorderableListDebug`, `ReorderableListElement`, `RescaleDragPanel`, `RescalePanel`, `ResizePanel`, `SaveGame`, `SaveLoadMenu`, `SceneObject`, `ScrollConflictManager`, `ScrollRectEx`, `ScrollRectLinker`, `ScrollRectTweener`, `ScrollSnap`, `SelectionBox`, `ShineEffect`, `ShineEffector`, `SoftMaskScript`, `TabNavigationHelper`, `TileSizeFitter`, `ToolTip`, `UIAdditiveEffect`, `UICircle`, `UICornerCut`, `UIFlippable`, `UIImageCrop`, `UILineRenderer`, `UILineTextureRenderer`, `UILinearDodgeEffect`, `UIMesh`, `UIMultiplyEffect`, `UIParticleSystem`, `UIPolygon`, `UIPrimitiveBase`, `UIScreenEffect`, `UIScrollToSelection`, `UIScrollToSelectionXY`, `UISelectableExtension`, `UISoftAdditiveEffect`, `UIVerticalScroller`, `UIWindowBase`, `VRCursor`, `VRInputModule`, `VerticalScrollSnap`
- **UnityEngine.UI.Extensions.Tweens** (3): `GDKNPEDBAHG`, `GIDFFCFFJKH`, `KBFBILGHOMK`

## Assembly-CSharp-firstpass

Not obfuscated.

- **(no namespace)** (12): `<Module>`, `<PrivateImplementationDetails>`, `AssetBundleManager`, `BinarySerializer`, `DontDestroyOnLoadManager`, `MathUtils`, `PerPlatformHighlightSettings`, `RefMan`, `SteamUtilsEx`, `StoredProperties`, `VectorUtils`, `VoiceRepository`
- **Beebyte.Obfuscator** (6): `DoNotFakeAttribute`, `ObfuscateLiteralsAttribute`, `RenameAttribute`, `ReplaceLiteralsWithNameAttribute`, `SkipAttribute`, `SkipRenameAttribute`
- **BlackLab.Foundation** (13): `FloatCurveRange`, `FloatRange`, `GameObjectUtils`, `IRepository`1`, `IntRange`, `RandomEx`, `Range`1`, `RepositoryLanguage`, `RepositoryManager`2`, `StringUtils`, `TextField`, `TextRepository`, `TextRepositoryManager`
- **HighlightingSystem** (10): `AntiAliasing`, `BlurDirections`, `Highlighter`, `HighlighterBlocker`, `HighlighterRenderer`, `HighlightingBase`, `HighlightingBlitter`, `HighlightingPreset`, `HighlightingRenderer`, `ShaderPropertyID`
- **RenderHeads.Media.AVProMovieCapture** (17): `CaptureBase`, `CaptureFromCamera`, `CaptureFromCamera360`, `CaptureFromCamera360ODS`, `CaptureFromScreen`, `CaptureFromTexture`, `CaptureGUI`, `FileWriterType`, `ImageSequenceFormat`, `MP4FileProcessing`, `MotionBlur`, `MouseCursor`, `NativePlugin`, `StereoPacking`, `StopMode`, `UnityAudioCapture`, `Utils`
- **RenderHeads.Media.AVProMovieCapture.Demos** (5): `ScreenCaptureDemo`, `ScriptCaptureDemo`, `SurroundCaptureDemo`, `TextureCaptureDemo`, `WebcamCaptureDemo`
- **Steamworks** (351): `AccountID_t`, `AppId_t`, `AppProofOfPurchaseKeyResponse_t`, `AssociateWithClanResult_t`, `AudioPlayback_Status`, `AvatarImageLoaded_t`, `BroadcastUploadStart_t`, `BroadcastUploadStop_t`, `CCallbackBase`, `CCallbackBaseVTable`, `CGameID`, `CSteamID`, `CallResult`1`, `CallbackDispatcher`, `CallbackIdentities`, `CallbackIdentityAttribute`, `CallbackMsg_t`, `Callback`1`, `CheckFileSignature_t`, `ClanOfficerListResponse_t`, `ClientGameServerDeny_t`, `ClientUnifiedMessageHandle`, `ComputeNewPlayerCompatibilityResult_t`, `Constants`, `ControllerActionSetHandle_t`, `ControllerAnalogActionData_t`, `ControllerAnalogActionHandle_t`, `ControllerDigitalActionData_t`, `ControllerDigitalActionHandle_t`, `ControllerHandle_t`, `ControllerMotionData_t`, `CreateItemResult_t`, `DepotId_t`, `DlcInstalled_t`, `DllCheck`, `DownloadClanActivityCountsResult_t`, `DownloadItemResult_t`, `EAccountType`, `EAppOwnershipFlags`, `EAppReleaseState`, `EAppType`, `EAuthSessionResponse`, `EBeginAuthSessionResult`, `EBroadcastUploadResult`, `EChatEntryType`, `EChatMemberStateChange`, `EChatRoomEnterResponse`, `EChatSteamIDInstanceFlags`, `ECheckFileSignature`, `EControllerActionOrigin`, `EControllerSource`, `EControllerSourceMode`, `EDenyReason`, `EFailureType`, `EFriendFlags`, `EFriendRelationship`, `EGCResults`, `EGamepadTextInputLineMode`, `EGamepadTextInputMode`, `EHTMLKeyModifiers`, `EHTMLMouseButton`, `EHTTPMethod`, `EHTTPStatusCode`, `EItemPreviewType`, `EItemState`, `EItemStatistic`, `EItemUpdateStatus`, `ELaunchOptionType`, `ELeaderboardDataRequest`, `ELeaderboardDisplayType`, `ELeaderboardSortMethod`, `ELeaderboardUploadScoreMethod`, `ELobbyComparison`, `ELobbyDistanceFilter`, `ELobbyType`, `EMarketingMessageFlags`, `EMatchMakingServerResponse`, `EMouseCursor`, `ENotificationPosition`, `EOverlayToStoreFlag`, `EP2PSend`, `EP2PSessionError`, `EPersonaChange`, `EPersonaState`, `ERegisterActivationCodeResult`, `ERemoteStoragePlatform`, `ERemoteStoragePublishedFileVisibility`, `EResult`, `ESNetSocketConnectionType`, `ESNetSocketState`, `EServerMode`, `ESteamAPICallFailure`, `ESteamControllerLEDFlag`, `ESteamControllerPad`, `ESteamItemFlags`, `ESteamUserStatType`, `EUGCMatchingUGCType`, `EUGCQuery`, `EUGCReadAction`, `EUniverse`, `EUserHasLicenseForAppResult`, `EUserRestriction`, `EUserUGCList`, `EUserUGCListSortOrder`, `EVRHMDType`, `EVRScreenshotType`, `EVoiceResult`, `EWorkshopEnumerationType`, `EWorkshopFileAction`, `EWorkshopFileType`, `EWorkshopVideoProvider`, `EWorkshopVote`, `EncryptedAppTicketResponse_t`, `FavoritesListAccountsUpdated_t`, `FavoritesListChanged_t`, `FileDetailsResult_t`, `FriendGameInfo_t`, `FriendRichPresenceUpdate_t`, `FriendSessionStateInfo_t`, `FriendsEnumerateFollowingList_t`, `FriendsGetFollowerCount_t`, `FriendsGroupID_t`, `FriendsIsFollowing_t`, `GCMessageAvailable_t`, `GCMessageFailed_t`, `GSClientAchievementStatus_t`, `GSClientApprove_t`, `GSClientDeny_t`, `GSClientGroupStatus_t`, `GSClientKick_t`, `GSGameplayStats_t`, `GSPolicyResponse_t`, `GSReputation_t`, `GSStatsReceived_t`, `GSStatsStored_t`, `GSStatsUnloaded_t`, `GameConnectedChatJoin_t`, `GameConnectedChatLeave_t`, `GameConnectedClanChatMsg_t`, `GameConnectedFriendChatMsg_t`, `GameLobbyJoinRequested_t`, `GameOverlayActivated_t`, `GameRichPresenceJoinRequested_t`, `GameServer`, `GameServerChangeRequested_t`, `GameWebCallback_t`, `GamepadTextInputDismissed_t`, `GetAuthSessionTicketResponse_t`, `GetUserItemVoteResult_t`, `GetVideoURLResult_t`, `GlobalAchievementPercentagesReady_t`, `GlobalStatsReceived_t`, `HAuthTicket`, `HHTMLBrowser`, `HServerListRequest`, `HServerQuery`, `HSteamPipe`, `HSteamUser`, `HTML_BrowserReady_t`, `HTML_CanGoBackAndForward_t`, `HTML_ChangedTitle_t`, `HTML_CloseBrowser_t`, `HTML_FileOpenDialog_t`, `HTML_FinishedRequest_t`, `HTML_HideToolTip_t`, `HTML_HorizontalScroll_t`, `HTML_JSAlert_t`, `HTML_JSConfirm_t`, `HTML_LinkAtPosition_t`, `HTML_NeedsPaint_t`, `HTML_NewWindow_t`, `HTML_OpenLinkInNewTab_t`, `HTML_SearchResults_t`, `HTML_SetCursor_t`, `HTML_ShowToolTip_t`, `HTML_StartRequest_t`, `HTML_StatusText_t`, `HTML_URLChanged_t`, `HTML_UpdateToolTip_t`, `HTML_VerticalScroll_t`, `HTTPCookieContainerHandle`, `HTTPRequestCompleted_t`, `HTTPRequestDataReceived_t`, `HTTPRequestHandle`, `HTTPRequestHeadersReceived_t`, `IPCFailure_t`, `IPCountry_t`, `ISteamMatchmakingPingResponse`, `ISteamMatchmakingPlayersResponse`, `ISteamMatchmakingRulesResponse`, `ISteamMatchmakingServerListResponse`, `InteropHelp`, `ItemInstalled_t`, `JoinClanChatRoomCompletionResult_t`, `LeaderboardEntry_t`, `LeaderboardFindResult_t`, `LeaderboardScoreUploaded_t`, `LeaderboardScoresDownloaded_t`, `LeaderboardUGCSet_t`, `LicensesUpdated_t`, `LobbyChatMsg_t`, `LobbyChatUpdate_t`, `LobbyCreated_t`, `LobbyDataUpdate_t`, `LobbyEnter_t`, `LobbyGameCreated_t`, `LobbyInvite_t`, `LobbyKicked_t`, `LobbyMatchList_t`, `LowBatteryPower_t`, `MMKVPMarshaller`, `ManifestId_t`, `MatchMakingKeyValuePair_t`, `MicroTxnAuthorizationResponse_t`, `MusicPlayerRemoteToFront_t`, `MusicPlayerRemoteWillActivate_t`, `MusicPlayerRemoteWillDeactivate_t`, `MusicPlayerSelectsPlaylistEntry_t`, `MusicPlayerSelectsQueueEntry_t`, `MusicPlayerWantsLooped_t`, `MusicPlayerWantsPause_t`, `MusicPlayerWantsPlayNext_t`, `MusicPlayerWantsPlayPrevious_t`, `MusicPlayerWantsPlay_t`, `MusicPlayerWantsPlayingRepeatStatus_t`, `MusicPlayerWantsShuffled_t`, `MusicPlayerWantsVolume_t`, `MusicPlayerWillQuit_t`, `NativeMethods`, `NewLaunchQueryParameters_t`, `NumberOfCurrentPlayers_t`, `P2PSessionConnectFail_t`, `P2PSessionRequest_t`, `P2PSessionState_t`, `Packsize`, `PersonaStateChange_t`, `PlaybackStatusHasChanged_t`, `PublishedFileId_t`, `PublishedFileUpdateHandle_t`, `RegisterActivationCodeResponse_t`, `RemoteStorageAppSyncProgress_t`, `RemoteStorageAppSyncStatusCheck_t`, `RemoteStorageAppSyncedClient_t`, `RemoteStorageAppSyncedServer_t`, `RemoteStorageDeletePublishedFileResult_t`, `RemoteStorageDownloadUGCResult_t`, `RemoteStorageEnumeratePublishedFilesByUserActionResult_t`, `RemoteStorageEnumerateUserPublishedFilesResult_t`, `RemoteStorageEnumerateUserSharedWorkshopFilesResult_t`, `RemoteStorageEnumerateUserSubscribedFilesResult_t`, `RemoteStorageEnumerateWorkshopFilesResult_t`, `RemoteStorageFileReadAsyncComplete_t`, `RemoteStorageFileShareResult_t`, `RemoteStorageFileWriteAsyncComplete_t`, `RemoteStorageGetPublishedFileDetailsResult_t`, `RemoteStorageGetPublishedItemVoteDetailsResult_t`, `RemoteStoragePublishFileProgress_t`, `RemoteStoragePublishFileResult_t`, `RemoteStoragePublishedFileDeleted_t`, `RemoteStoragePublishedFileSubscribed_t`, `RemoteStoragePublishedFileUnsubscribed_t`, `RemoteStoragePublishedFileUpdated_t`, `RemoteStorageSetUserPublishedFileActionResult_t`, `RemoteStorageSubscribePublishedFileResult_t`, `RemoteStorageUnsubscribePublishedFileResult_t`, `RemoteStorageUpdatePublishedFileResult_t`, `RemoteStorageUpdateUserPublishedItemVoteResult_t`, `RemoteStorageUserVoteDetails_t`, `SNetListenSocket_t`, `SNetSocket_t`, `ScreenshotHandle`, `ScreenshotReady_t`, `ScreenshotRequested_t`, `SetPersonaNameResponse_t`, `SetUserItemVoteResult_t`, `SocketStatusCallback_t`, `StartPlaytimeTrackingResult_t`, `SteamAPI`, `SteamAPICallCompleted_t`, `SteamAPICall_t`, `SteamAPIWarningMessageHook_t`, `SteamAPI_CheckCallbackRegistered_t`, `SteamAPI_PostAPIResultInProcess_t`, `SteamAppInstalled_t`, `SteamAppList`, `SteamAppUninstalled_t`, `SteamApps`, `SteamClient`, `SteamController`, `SteamEncryptedAppTicket`, `SteamFriends`, `SteamGameServer`, `SteamGameServerHTTP`, `SteamGameServerInventory`, `SteamGameServerNetworking`, `SteamGameServerStats`, `SteamGameServerUGC`, `SteamGameServerUtils`, `SteamHTMLSurface`, `SteamHTTP`, `SteamInventory`, `SteamInventoryDefinitionUpdate_t`, `SteamInventoryEligiblePromoItemDefIDs_t`, `SteamInventoryFullUpdate_t`, `SteamInventoryResultReady_t`, `SteamInventoryResult_t`, `SteamItemDef_t`, `SteamItemDetails_t`, `SteamItemInstanceID_t`, `SteamLeaderboardEntries_t`, `SteamLeaderboard_t`, `SteamMatchmaking`, `SteamMatchmakingServers`, `SteamMusic`, `SteamMusicRemote`, `SteamNetworking`, `SteamParamStringArray_t`, `SteamRemoteStorage`, `SteamScreenshots`, `SteamServerConnectFailure_t`, `SteamServersConnected_t`, `SteamServersDisconnected_t`, `SteamShutdown_t`, `SteamUGC`, `SteamUGCDetails_t`, `SteamUGCQueryCompleted_t`, `SteamUGCRequestUGCDetailsResult_t`, `SteamUnifiedMessages`, `SteamUnifiedMessagesSendMethodResult_t`, `SteamUser`, `SteamUserStats`, `SteamUtils`, `SteamVideo`, `StopPlaytimeTrackingResult_t`, `StoreAuthURLResponse_t`, `SubmitItemUpdateResult_t`, `UGCFileWriteStreamHandle_t`, `UGCHandle_t`, `UGCQueryHandle_t`, `UGCUpdateHandle_t`, `UserAchievementIconFetched_t`, `UserAchievementStored_t`, `UserFavoriteItemsListChanged_t`, `UserStatsReceived_t`, `UserStatsStored_t`, `UserStatsUnloaded_t`, `ValidateAuthTicketResponse_t`, `Version`, `VolumeHasChanged_t`, `gameserveritem_t`, `servernetadr_t`
- **UnityStandardAssets.CinematicEffects** (13): `AmbientOcclusion`, `AntiAliasing`, `Bloom`, `DepthOfField`, `FXAA`, `IAntiAliasing`, `ImageEffectHelper`, `LensAberrations`, `MinAttribute`, `RenderTextureUtility`, `SMAA`, `ScreenSpaceReflection`, `TonemappingColorGrading`
- **UnityStandardAssets.ImageEffects** (43): `AAMode`, `Antialiasing`, `Bloom`, `BloomAndFlares`, `BloomOptimized`, `BloomScreenBlendMode`, `Blur`, `BlurOptimized`, `CameraMotionBlur`, `ColorCorrectionCurves`, `ColorCorrectionLookup`, `ColorCorrectionRamp`, `ContrastEnhance`, `ContrastStretch`, `CreaseShading`, `DepthOfField`, `DepthOfFieldDeprecated`, `EdgeDetection`, `Fisheye`, `GlobalFog`, `Grayscale`, `HDRBloomMode`, `ImageEffectBase`, `ImageEffects`, `LensflareStyle34`, `MotionBlur`, `NoiseAndGrain`, `NoiseAndScratches`, `PostEffectsBase`, `PostEffectsHelper`, `Quads`, `ScreenOverlay`, `ScreenSpaceAmbientObscurance`, `ScreenSpaceAmbientOcclusion`, `SepiaTone`, `SunShafts`, `TiltShift`, `Tonemapping`, `Triangles`, `TweakMode34`, `Twirl`, `VignetteAndChromaticAberration`, `Vortex`
