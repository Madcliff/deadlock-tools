# Engine events

<!-- Generated from the vanilla GOG 1.5.113 Assembly-CSharp.dll. See engine-map.md for the method. -->

Every event on the `GameEvents` bus (enum `BlackLab.Foundation.HMFMLKKCBDN`). How the bus works is in [engine-map.md](engine-map.md#the-event-bus).

The payload is the type the receivers cast to, or the type the publisher creates. Blank means none was found. Publishers and listeners are the ones that name the event directly, so scripted or indirect use can be missing.

| Value | Event | Payload | Published by | Heard by |
|---:|---|---|---|---|
| 0 | ScenarioStarting |  | `BattleManager` | `AIOverlord`, `BattleBarkAgent`, `BattleCrewVeterencyTracker`, `BattleExperienceTracker`, `BattleObjectAggregator`, `BoardAction`, `Boardable`, `BoardingCombatAgent`, `ConsoleTextureQualitySetup`, `DeployPlatingModule` +19 |
| 1 | ChangeActiveShip | `ShipInfo` | `BattleManager` | `DRADISRangeRenderer` |
| 2 | ShipDamaged | `MKHFBGBOJBF` | `ShipInfo` | `BattleBarkAgent`, `BattleTooltipWidget`, `MachineLearningMatrixModule`, `MonitorHPNode`, `NetworkedShipSyncManager`, `ShipInfoPanel`, `ShipSelectorPanel`, `ShipStalk`, `ShipStatsManager` |
| 3 | AssetDestroyed | `PDBCOMIFFPH` | `DestructableAssetInfo` | `AIOverlord`, `BattleBarkAgent`, `BattleExperienceTracker`, `BattleManager`, `BattleTooltipWidget`, `BoardTargetObjectiveNode`, `Boardable`, `CommandIconWidgetEventProxy`, `DefaultObjectivesNode`, `DefendTargetNode` +26 |
| 4 | ShipMissed | `FODMHAHJJJJ` | `WeaponInfo` | `ShipStatsManager` |
| 5 | ShipRepaired | `FFAFMFNGACG` | `SubSystemBase` | `CylonSubsystemProcessorModule`, `ShipInfoPanel`, `ShipStatsManager` |
| 6 | ShipSubSystemDamaged | `MMLMPBAGAHH` | `SubSystemBase` | `CylonSubsystemProcessorModule`, `ShipStatsManager` |
| 7 | ShipPostureChanged | `ShipInfo` | `GamepadActionMenuPrompts`, `JuryRigBoosterModule`, `RetreatAgent`, `ShipPostureWidget` | `DRADISRangeRenderer`, `DirectCommandPanel`, `GamepadActionMenuPrompts`, `ShipDestinationSelector`, `ShipInfoPanel`, `StealthBatteryWidget` |
| 8 | ShipPostureConfirmed | `ShipInfo` | `DirectCommandPanel` | `BattleBarkAgent` |
| 9 | ShipSubsystemPowerChanged | `ShipInfo` | `BattleInputContextCylonSystemProcesses`, `CylonSubsystemProcessorModule` | `ShipDestinationSelector` |
| 10 | ShipRouted |  |  | `BattleBarkAgent` |
| 11 | ShipRallied |  |  | `BattleBarkAgent` |
| 12 | ShipChangedTeams |  | `BattleManager` | `AIOverlord`, `ShipSelectorPanel`, `ShipStalk` |
| 13 | RequestEndTurn |  | `BattleFunctionMenu`, `BattleInputContextDisconnected`, `BattleManager`, `InputManagerBattle`, `MultiplayerWinByForfeit`, `WarRoomManager` | `BattleManager` |
| 14 | MissileLaunched | `FBCPFOJPMPI` | `MissileManager` | `InterceptMunitionsObjectiveNode`, `NetworkedMissileSyncManager`, `ShipStatsManager` |
| 15 | MissileCollision |  | `Missile` |  |
| 16 | MissileDetonate | `NPDLKIAOCMD` | `Missile` | `NetworkedMissileSyncManager` |
| 17 | ShipCreated | `GameObject` | `BattleManager`, `BattleShipSpawner`, `ShipInfo`, `SpawnBuildBayShip`, `StoryMission12`, `StoryMission14` +1 | `BattleManager`, `FogOfWarAgent`, `MinimapPanel`, `QuorumMission3`, `SetShipName`, `ShipSelectorPanel`, `StoryMission10`, `StoryMission14`, `StoryMission5`, `StoryMission8` +1 |
| 18 | ShipAppeared | `GameObject` | `ShipInfo` | `AIBrainShip`, `AIOverlord`, `AutoIdentifyShips`, `BattleBarkAgent`, `DummyData`, `FTLCamera`, `HeightVisualiser`, `RecorderAgent`, `Scenario`, `SpawnBuildBayShip` +2 |
| 19 | ShipRemoved | `ShipInfo` | `BattleManager` | `ShipSelectorPanel` |
| 20 | StartSimulation |  | `BattleSimulation`, `WarRoomManager` | `AutoMiniJumpNode`, `BattleBarkAgent`, `BattleCommandVisualiserEventProxy`, `BattleManager`, `BattleUIController`, `CameraManager`, `CollidableInfo`, `CommandIconWidgetEventProxy`, `CopySquadronWeaponRotation`, `CuePanel` +49 |
| 21 | EndSimulation |  | `BattleSimulation`, `WarRoomManager` | `BattleUIController`, `CameraManager`, `CollidableInfo`, `CollisionResolutionAgent`, `CoordinatedReloadModule`, `CopySquadronWeaponRotation`, `CuePanel`, `CylonSubsystemProcessorModule`, `DamageDecals`, `DisableButtonDuringSimulation` +35 |
| 22 | StartTeamUpdates | `int` | `BattleManager`, `WarRoomManager` | `AIOverlord`, `AutoMiniJumpNode`, `BattleBarkAgent`, `BattleObjectAggregator`, `ChangeShipFaction`, `DRADISRangeRenderer`, `DestroyArgosCustomObjective`, `DirectCommandAction`, `FireMissileAction`, `FlakFieldAction` +30 |
| 23 | CollisionDetected | `LIJOGFMFCBB` | `CollisionAgent` | `AIOverlord`, `CollisionResolutionAgent`, `PathIntersectionAgent` |
| 24 | FightersLaunched | `GameObject` | `IOGALIEMFMI` | `AIOverlord`, `BattleManager`, `Boardable`, `BombTargetModule`, `ChaffCloudAgent`, `EvacuateDaidalosObjectiveNode`, `LaunchSquadronNode`, `RepairBaySlotButton`, `ShipInfoEventProxy`, `ShipSelectorPanel` +1 |
| 25 | FighterLost | `ShipInfo` | `FighterSquadron` | `BombTargetModule`, `ShipInfoEventProxy`, `ShipSelectorPanel`, `ShipStatsManager`, `SurvivalModeTracker` |
| 26 | FightersDocked | `GameObject` | `FighterSquadron`, `ShipInfo` | `AIOverlord`, `BattleManager`, `Boardable`, `ChaffCloudAgent`, `CollisionResolutionAgent`, `RepairBaySlotButton`, `ShipSelectorPanel` |
| 27 | NewObjectiveV1 | `MissionObjective` | `EvacuateDaidalosObjectiveNode`, `ObjectivesAgent` | `ObjectivePanel`, `Scenario`, `StoryMission10`, `StoryMission12`, `StoryMission14` |
| 28 | ObjectiveFailedV1 | `MissionObjective` | `ObjectivesAgent` | `ObjectivePanel` |
| 29 | ObjectiveSucceededV1 | `MissionObjective` | `ObjectivesAgent` | `ChangeShipFaction`, `FleetCommander`, `ObjectivePanel` |
| 30 | BattleComplete | `bool` | `BattleManager`, `NetworkedGameManager` | `AddFleetGroupAtEndOfMission`, `BattleCompleteEventProxy`, `BattleCrewVeterencyTracker`, `BattleExperienceTracker`, `BattleUIController`, `CopySquadronWeaponRotation`, `ExpandableBase`, `ForceEventProxy`, `HomingMineDetonator`, `MissileEventProxy` +15 |
| 31 | Tick | `int` | `BattleSimulation` | `BattleManager`, `BattleObjectAggregator`, `BattleTooltipWidget`, `BoardingCombatAgent`, `BombTargetModule`, `CollidableInfo`, `CoordinatedReloadModule`, `CopySquadronWeaponRotation`, `DamageDecals`, `DefendTargetNode` +49 |
| 32 | StartReplay | `bool` | `ReplayAgent` | `BattleCommandVisualiserEventProxy`, `BattleManager`, `BattleShipSelectorAgent`, `CopySquadronWeaponRotation`, `CuePanel`, `DRADISRangeRenderer`, `DamageDecals`, `DisableButtonDuringSimulation`, `DroneVisualiser`, `Engines` +35 |
| 33 | EndReplay |  | `ReplayAgent` | `BattleCommandVisualiserEventProxy`, `BattleManager`, `BattleShipSelectorAgent`, `CopySquadronWeaponRotation`, `CuePanel`, `DRADISRangeRenderer`, `DamageDecals`, `DisableButtonDuringSimulation`, `DroneVisualiser`, `Engines` +32 |
| 34 | ChangeWeaponMode |  | `BattleManager` |  |
| 35 | IdentificationStatusChanged | `HHHAADKDJFH` | `FogOfWarAgent` | `BattleBarkAgent`, `FleetChatterAgent`, `ShipStalk`, `TutorialManager` |
| 36 | HackStatusChanged | `MPFHDDFPBMN` | `HLFDLFPBPDF` | `BattleBarkAgent`, `Firewall`, `ShipStalk` |
| 37 | ShipBoarded | `FNACMKFHCJC` | `FighterSquadron` | `AIBrainCylonFighter`, `BattleBarkAgent`, `BoardTargetObjectiveNode`, `Boardable`, `BoardingCombatAgent`, `NetworkedGameManager`, `ShipStalk`, `StoryMission14` |
| 38 | BoardingPartyEliminated | `ShipInfo` | `BoardingCombatAgent` | `Boardable`, `ShipStalk` |
| 39 | BoardingPartySuccess |  | `BoardingCombatAgent` | `Boardable`, `ShipStalk` |
| 40 | BoardingPartyRecalled | `ShipInfo` |  | `Boardable`, `ShipStalk` |
| 41 | DockingShipRecalled |  | `FighterSquadron` | `Boardable`, `ShipStalk` |
| 42 | ProximityDeviceDetonated |  | `ProximityDetonation` | `StoryMission12` |
| 43 | JumpComplete | `LCMNGPIGNBA` | `FNCONDJENBE`, `WarRoomManager` | `MovementReportPanel`, `StrategyBarkAgent` |
| 44 | NewBattleQueueItem |  | `BattleQueueGenerator` | `MovementReportPanel` |
| 45 | ObjectiveRestored |  | `ObjectivesAgent` | `ObjectivePanel` |
| 46 | RepairsCompleted |  | `ShipInfo` | `BattleBarkAgent`, `SubsystemStatWidget` |
| 47 | AssetDamaged | `HNDNAIHCJLL` | `DestructableAssetInfo` | `BattleTooltipWidget`, `MonitorHPNode`, `NetworkedDestructableSyncManager`, `PropInfoWidget`, `ShipInfoPanel` |
| 48 | MissionResuming |  | `BattleResumeAgent` | `Boardable`, `DLC4M10DefendTargetFix`, `DLC6M9Fix`, `Engineering`, `MusicTrackUnlockManager`, `Navigation`, `ObjectivesAgent`, `PatrolRoute`, `ProjectileManager`, `PropInfoWidget` +10 |
| 49 | ReplayTick |  | `ReplayAgent` | `CopySquadronWeaponRotation`, `DamageDecals`, `ShipInfoEventProxy`, `WreckagePieces` |
| 50 | ReplayPrevious |  | `ReplayAgent` | `FlightPodAnimator`, `WreckagePieces` |
| 51 | ChangeUILanguage | `RepositoryLanguage` | `GameData`, `MainMenuManager`, `OptionsPanel`, `SetLanguagePanel` | `JukeboxTrackSelectionWidget`, `OptionsPanel`, `SetLocalizedString`, `TextLocalizer`, `TextLocalizerCustomRepository` |
| 52 | ScenarioClosing |  | `AutoWinBattle`, `BattleManager` | `WaitForEventCampaignAction` |
| 53 | PostBattleTick |  | `BattleInputContextPostBattle` | `Explosions`, `ForceEventProxy`, `WreckagePieces` |
| 54 | StartPrePlanning | `int` | `BattleManager` | `RoundStartingEventNode`, `StoryMission6`, `StoryMission8` |
| 55 | PostBattleTickComplete |  | `BattleInputContextPostBattle` | `ForceEventProxy` |
| 56 | ShipSubSystemDamagedDirectly | `MMLMPBAGAHH` | `SubSystemBase` | `NetworkedShipSyncManager` |
| 57 | MultiplayerReconnected |  | `MultiplayerWinByForfeit` | `NetworkedShipSyncManager` |
| 58 | ChangeUIScale | `float` | `OptionsPanel` | `ScaleReferenceResolutionByUIScale` |
| 59 | AboutToLoadSaveGame |  | `SaveAgent` | `TutorialManager` |
| 60 | DisabledGamepadButtonsChanged | `IDKHBEOACHC` | `TutorialManager` | `ShowGamepadIcon` |
| 61 | SquadronGroupChanged | `FighterSquadron` | `JNLHLGGFCGH` | `ShipInfoPanel`, `ShipStalk`, `SquadronShipHealthWidget` |
| 62 | ShipHullRepaired | `DIGOCIIGEEE` | `ShipInfo` | `NetworkedShipSyncManager`, `ShipInfoPanel` |
| 63 | ShipExtraPlatingAdding | `HPJMIHIEOPL` | `ArmourInfo` | `BattleTooltipWidget`, `NetworkedShipSyncManager` |
| 64 | EndTeamUpdates |  | `BattleManager` | `BeamModuleBase`, `QuorumMission5`, `TurnaroundRepairBayModule` |
| 65 | LastShipFtlIn |  | `BattleManager` | `FleetShipCinematicProxy`, `MineExplodeDuringFtl` |
| 66 | BoardingCombatStarted |  | `BoardingCombatAgent` | `CylonSubsystemProcessorModule`, `ShipStalk` |
| 67 | BoardingCombatEnded |  | `BoardingCombatAgent` | `CylonSubsystemProcessorModule` |
| 68 | MissileRedirected | `NKOOAFMKEGL` | `Missile` | `NetworkedMissileSyncManager` |
| 69 | MissileSalvoLaunchComplete | `ACHEIHJFNPC` | `MOJBPAOMBKP` | `MunitionFactoryModule` |
| 70 | MunitionResupplied | `BIJPNHOENMB` | `ShipInfo` |  |
| 71 | MunitionFactoryUpdated |  | `MunitionFactoryModule` | `MunitionFactoryWidget` |
| 72 | FTLInjectionMovementModeChanged | `bool` | `HLKDPMOGPBF` | `MoveModePrompts` |
| 73 | DetailsChangedPostWave |  | `BattleUnitArmorWidget`, `PostWaveShipRepairWidget`, `PostWaveSlotWidget`, `PostWaveSurvivalCostsWidget` | `SurvivalRepairPanel` |
| 74 | SatelliteLinkBonusAdded | `MHOECJILPJK` | `ControllableSatellite` | `ReinforcementAgent`, `SatelliteLinkWidget` |
| 75 | SatelliteLinkBonusRemoved | `MHOECJILPJK` | `ControllableSatellite` | `ReinforcementAgent`, `SatelliteLinkWidget` |
| 76 | BattleInitialised |  | `BattleManager` | `BattleObjectAggregator`, `DeployPlatingModule`, `MusicTrackUnlockManager`, `Scenario`, `SurvivalModeTracker` |
| 77 | MusicTrackChanged | `MusicTrackInfo` | `MusicTrackUnlockManager` | `JukeboxTrackSelectionWidget`, `JukeboxTrackWidget` |
| 78 | LoadingSaveGame |  | `SaveAgent` | `MusicTrackUnlockManager` |
| 79 | SquadronEvadeBonusChanged | `ShipInfo` | `MachineLearningMatrixModule` | `EvadeBonusWidget` |
| 80 | TotalSubsystemPowerChanged | `ShipInfo` | `CylonSubsystemProcessorModule` | `PowerTransmissionWidget`, `ShipDestinationSelector` |
| 81 | ObjectiveNodeActivated | `FlowControlEventReceiverNode` | `FlowControlEventReceiverNode` | `ObjectivesAgent` |
| 82 | ObjectiveNodeDeactivated |  | `FlowControlEventReceiverNode` | `ObjectivesAgent` |
| 83 | BattlePhaseChanged |  | `BattleManager` | `WaitForBattlePhaseNode` |
| 84 | ShipJumpedOut |  | `ShipInfo` | `BoardTargetObjectiveNode`, `WaitForRetreatNode`, `WaitForShipFTLOutNode` |
| 85 | ObjectiveNodeInitialised |  | `FlowControlEventReceiverNode` | `ObjectivesAgent` |
| 86 | BoardingShipRecalled |  | `FighterSquadron` | `Boardable`, `BoardingCombatAgent` |
| 87 | BoardableCharactersChanged | `Boardable` | `Boardable` | `ShipInfoPanel` |
| 88 | MissileDamaged | `BNAPCBFDEBG` | `Missile` | `NetworkedMissileSyncManager` |
| 89 | NewBattleRound |  | `BattleSimulation` | `RecordableEventProxy` |
| 90 | SubsystemMaxHealthEffectAdded | `DFJGHEHLCCO` | `SubSystemBase` | `CylonSubsystemProcessorModule`, `NetworkedShipSyncManager`, `ShipStalk` |
| 91 | SubsystemMaxHealthEffectRemoved | `DFJGHEHLCCO` | `SubSystemBase` | `CylonSubsystemProcessorModule`, `NetworkedShipSyncManager`, `ShipStalk` |
| 92 | SubsystemMaxHealthEffectExpired | `DFJGHEHLCCO` | `SubSystemBase` | `CylonSubsystemProcessorModule`, `ShipStalk` |
| 93 | SatelliteCaptured | `MHOECJILPJK` | `ControllableSatellite` | `NetworkedControllableSatelliteSyncManager` |
| 1000 | EnterInputContext | `FEHMNJFCLOI` | `InputContextBase` | `ActivateOnInputContext`, `BattleShipSelectorAgent`, `DRADISRangeRenderer`, `DisableButtonDuringSimulation`, `DisableButtonIfInputContext`, `MissileMapIndicatorEventProxy`, `OnlyAllowCanvasGroupIfChooseActions`, `OverheadMapShipIcon`, `PathIntersectionAgent`, `ShipMovementGamepadPrompts` +4 |
| 1001 | ExitInputContext | `FEHMNJFCLOI` | `InputContextBase` | `BlueprintAnnouncementAction`, `CueWidget`, `DRADISRangeRenderer`, `DeployPlatingAction`, `HackTargetAction`, `JuryRigBoosterAction`, `MachineLearningMatrixAction`, `MissileMapIndicatorEventProxy`, `OverheadMapShipIcon`, `PaintTargetAction` +6 |
| 1002 | ShipWidgetSelected |  | `ShipInfoWidget` | `TutorialManager` |
| 1003 | ShipTransferred | `DPJEMMILFGO` | `LIGEOBJBCGI` | `StrategyIndexPanel`, `TacticalMapWidget`, `TutorialManager` |
| 1004 | ChangeControlScheme |  | `OptionsPanel` | `ShipMovementGamepadPrompts`, `UIShowIfControlScheme` |
| 1005 | SaveProgress | `float` | `BattleSaveAgent` | `SaveProgressPanel` |
| 1006 | UIChanged |  | `AIWorkingMessageDisplay`, `ActionMenu`, `BattleInputContextChooseAction`, `BattleManager`, `BattleQueuePanel`, `BattleShipSelectorAgent` +16 | `ShowGamepadIcon`, `TutorialManager` |
| 1007 | UISelectedObjectChanged | `GameObject` | `StandaloneInputModuleExtended` | `SelectPanelOnGamepadButton` |
| 1008 | ShowUserEngagement |  |  | `BattleManager`, `CampaignManager`, `NetworkedGameManager` |
| 1009 | UserEngagementComplete |  | `UserEngagementUI` | `CampaignManager` |
| 1010 | ArmourAdded | `ShipInfo` | `DeployPlatingDrone` | `ShipInfoPanel` |
| 1011 | DroneLaunched | `DroneBase` | `DeployPlatingModule`, `HullRepairModule` | `RepairHullDronesSlotButton`, `ShipInfoPanel` |
| 1012 | AIOverlordGoalsFinished |  |  |  |
| 1013 | SurvivalMapChosen |  | `SurvivalModeTracker` | `SurvivalJumpPanel`, `SurvivalTierPlanetDisplayWidget` |
| 1014 | SurvivalShipAdded | `ShipInfo` | `BattleManager` | `BattleBarkAgent`, `SurvivalModeTracker` |
| 1015 | AIOverlordFinished |  | `AIOverlord` | `InterceptMunitionsObjectiveNode` |
| 2000 | SelectedShipInManageFleet |  |  | `TutorialManager` |
| 2001 | AccessedRecruitTab |  | `FleetGroupAcademyPanel` | `TutorialManager` |
| 2002 | AccessedActiveTab |  | `FleetGroupAcademyPanel` | `TutorialManager` |
| 2003 | RecruitedACommander |  | `FleetGroupAcademyPanel` | `TutorialManager` |
| 2004 | AssignedACommander |  | `FleetGroupAcademyPanel` | `TutorialManager` |
| 2005 | AccessedPromotionInAcademy |  | `FleetGroupAcademyPanel` | `TutorialManager` |
| 2006 | PromotedACommander |  | `PromotionSelectWidget` | `TutorialManager` |
| 2007 | NewStoryMission | `int` | `MissionGenerator` | `TutorialManager`, `WarRoomManager` |
| 2008 | ShipStartedBuilding | `BuildShipQueueItem` | `BuildShipsPanel` | `TutorialManager` |
| 2009 | ShipRushed |  | `BuildShipsPanel` | `TutorialManager` |
| 2010 | BlueprintUnlocked | `OGGPJHPMNLC` | `BlueprintsPanel` | `TutorialManager` |
| 2011 | StoryMissionCompleted | `int` | `WarRoomManager` | `MovementReportPanel`, `TutorialManager`, `WaitForEventCampaignAction`, `WarRoomCylonThreatManager`, `WarRoomRewardsAgent` |
| 2012 | HoloInfoHovered | `HoloInfo` | `HoloInfoHoverWidget`, `HoloInfoHoverer` | `HoloInfoHoverWidget`, `HoloInfoHoverer`, `HoveredPlanetPanel` |
| 2013 | HoloInfoSelected | `HoloInfo` | `FleetIndexTabWidget`, `HoloInfoSelector` | `HoloInfoHoverWidget`, `ShipListIndexWidget`, `SystemTabWidget`, `WarRoomInputContextChooseAction`, `WarRoomInputContextSelectDestination` |
| 2014 | FleetRemoved | `FleetGroup` | `LIGEOBJBCGI` | `FleetIndexWidget`, `HoloInfoFinder`, `StrategyIndexPanel`, `WarRoomActiveFleetsManager` |
| 2015 | FleetCreated | `FleetGroup` | `LIGEOBJBCGI`, `WarRoomManager` | `HoloInfoFinder`, `ShipListIndexWidget`, `StrategyIndexPanel`, `SystemTabWidget`, `WarRoomActiveFleetsManager` |
| 2016 | NewMissionMarker | `MissionMarker` | `MissionGenerator`, `MissionMarkerManager` | `GalacticaStrategyStarSystems`, `GalacticaStrategyStoryMissions`, `MissionIndexTabWidget`, `PlanetIndexWidget`, `StrategyBarkAgent`, `TyliumReportPanel` |
| 2017 | ArticlesEnabledStateChanged | `bool` | `CampaignState` | `MissionMarker`, `MovementReportPanel`, `StrategyBarkAgent`, `TutorialManager` |
| 2018 | AllianceChanged | `MHHBILHCGHD` | `CampaignState` | `MovementReportPanel` |
| 2019 | ResourceMissionCompleted | `FAAHHMIIMKH` | `WarRoomManager` | `MovementReportPanel`, `WarRoomCylonThreatManager`, `WarRoomRewardsAgent` |
| 2020 | SkirmishCompleted | `FAAHHMIIMKH` | `WarRoomManager` | `MovementReportPanel` |
| 2021 | CommanderDestroyed |  | `WarRoomManager` | `MovementReportPanel` |
| 2022 | CampaignCompleted |  | `FinishCampaignCampaignAction` |  |
| 2023 | ColonyStatusChanged | `ColonyStatus` | `WarRoomManager` |  |
| 2024 | ShipAdded | `KGPPHAAGAOL` | `LIGEOBJBCGI` | `MovementReportPanel`, `TacticalMapWidget` |
| 2025 | FleetChanged |  | `FleetGroupNameWidget` | `StrategyIndexPanel` |
| 2026 | ResetCollisionCheckers |  | `BattleManager`, `PathIntersectionAgent` | `CollisionCheck` |
| 2027 | ProceedPressed |  | `BattleQueuePanel`, `PostBattlePanel` | `TutorialManager` |
| 2028 | RemovingMissionMarker |  | `MissionMarkerManager` | `GalacticaStrategyStarSystems`, `GalacticaStrategyStoryMissions`, `MissionIndexTabWidget` |
| 2029 | ShipListOpened |  | `ShipListIndexWidget` | `TutorialManager` |
| 2030 | PlanetInfoUIOpened |  | `PlanetInfoPanel` | `TutorialManager` |
| 2031 | PlanetInfoUIClosed |  | `PlanetInfoPanel` | `TutorialManager` |
| 2032 | BuildQueueSelectionChanged |  | `BuildShipsPanel` | `TutorialManager` |
| 2033 | FleetRepaired | `FleetGroup` | `ShipListIndexWidget`, `UnitArmorWidget`, `UnitInfoWidget` | `ColonialFleetIndexWidget`, `ShipListIndexWidget` |
| 2034 | AboutToExitBattle |  | `BattleManager` |  |
| 2035 | AreaOfEffectsAdded | `DestructableAssetInfo` | `DestructableAreaOfEffectDetector` | `ShipInfoPanel` |
| 2036 | AreaOfEffectsRemoved | `DestructableAssetInfo` | `DestructableAreaOfEffectDetector` | `ShipInfoPanel` |
| 2037 | ChangeActiveCamera | `BDOIHHIKLFF` | `CameraManager` | `SurvivalEnding` |
| 2038 | NewCutsceneCamera | `BOHPIFOANAG` | `CinemachineSequenceCamera`, `DocoCamera` | `CutscenePanel` |
| 2039 | NewDialogueLine | `KADBHLADDJH` | `Dialogue` | `RadioPlayWidget` |
| 2040 | NewAudioLogMarker |  | `AudioLogMarkerManager` | `MissionIndexTabWidget` |
| 2041 | RemovingAudioLogMarker |  | `AudioLogMarkerManager` | `MissionIndexTabWidget` |
| 2042 | FleetSetInactive |  | `WarRoomActiveFleetsManager` | `ColonialFleetIndexWidget` |
| 2043 | ShipDetachedWarRoom | `OBBDLKCFMKG` | `LIGEOBJBCGI` | `StrategyIndexPanel`, `TacticalMapWidget` |
| 2044 | CylonThreatChanged | `FOJLNPPPKLK` | `SendTabChangedGameEvent`, `WarRoomCylonThreatManager` | `MissionMarker` |
| 2045 | NewRoundStarted |  | `WarRoomManager` | `WarRoomCylonThreatManager` |
| 2046 | StrategyIndexTabChanged | `FOJLNPPPKLK` | `SendTabChangedGameEvent` | `TutorialManager` |
| 2047 | FleetActiveToggled |  | `ColonialFleetIndexWidget` | `TutorialManager` |
| 2048 | FleetHoveredUI | `FleetSelectWidget` | `FleetSelectWidget` | `FleetSelectWidget` |
| 3000 | DestructableSelected | `HKBPFFJDONA` | `BattleInputContextChooseAction`, `BattleInputContextChooseTarget`, `BattleInputContextChooseTargetSubsystem`, `BattleInputContextOverheadMap`, `BattleInputContextTargetBase`, `BattleManager` +6 | `BattleCommandVisualiserEventProxy`, `BattleInputContextChooseAction`, `BattleManager`, `BoardAction`, `CommandIconWidgetEventProxy`, `DestructableSelectedEventProxy`, `RaptorControlModuleBase`, `RetreatIconWidget`, `ShipInfoPanel`, `ShipMovementGamepadPrompts` +5 |
| 3001 | UnitMovementCommandComplete |  | `BattleInputContextShipDestination` | `TutorialManager` |
| 3002 | UnitYawPitchControlComplete |  | `BattleInputContextShipDestination` | `TutorialManager` |
| 3003 | ActionMenuItemSelected |  | `ActionBase` | `TutorialManager` |
| 3004 | DirectCommandSubsystemSelected | `BBKODONCCID` |  | `TutorialManager` |
| 3005 | FTLInjectionStarted |  | `BattlePhasePositioning` | `BattleBarkAgent`, `ShipProjection`, `SpawnBuildBayShip`, `TutorialManager`, `TutorialSequenceSceneLoader` |
| 3006 | CommandCreated | `BattleCommandInfo` | `BattleManager`, `BombTargetModule`, `DeployPlatingModule`, `HackModule`, `JuryRigBoosterModule`, `MachineLearningMatrixModule` +3 | `BattleBarkAgent`, `BeamModuleBase`, `CommandIconWidgetEventProxy`, `DebugSessionRecorder`, `FireMissileAction`, `LaunchAllFightersAction`, `LaunchFightersAction`, `RepairHullDronesSlotButton`, `ShipInfoPanel`, `ShipInfoSlotWidget` +5 |
| 3007 | CommandRemoved | `BattleCommandInfo` | `BattleManager` | `BattleCommandVisualiserEventProxy`, `BeamModuleBase`, `CommandIconWidgetEventProxy`, `FireMissileAction`, `LaunchAllFightersAction`, `LaunchFightersAction`, `RepairHullDronesSlotButton`, `ShipInfoPanel`, `ShipInfoSlotWidget`, `ShipPCMCommandVisualiser` +5 |
| 3008 | NetworkMatchListUpdated |  | `NetworkedGameManager` | `MPSetupInputContextPublicLobby` |
| 3009 | NetworkGameCanBegin |  |  | `MPSetupInputContextCreateMatch`, `MPSetupInputContextJoinMatch` |
| 3010 | CreatedJumpCommand |  | `WarRoomManager` | `StrategyBarkAgent`, `TutorialManager` |
| 3011 | CancelledJumpCommand |  | `WarRoomInputContextSelectDestination` | `TutorialManager` |
| 3012 | TyliumChanged | `int` | `CampaignState` | `TyliumCounter` |
| 3013 | ReqPointsChanged | `int` | `CampaignState` | `RPCounter` |
| 3014 | MultiplayerReady |  | `MatchMakingManager` | `FleetSelectListWidget` |
| 3015 | ActionMenuOpened | `KPFDOJKDIHL` | `ActionMenu` | `GamepadActionMenuPrompts` |
| 3016 | ShipRetreatStateChange | `LAEGJNFLCLF` | `RetreatAgent` | `RetreatIconWidget`, `ShipStalk` |
| 3017 | OfficerRemoved |  | `BattleManager` | `ShipInfoEventProxy` |
| 3018 | JoinRoomFailed |  | `NetworkedGameManager` | `MPSetupInputContextJoinMatch`, `PublicLobbyPanel` |
| 3019 | FleetShipChanged | `FleetShip` | `FleetShipNameWidget`, `ShipNameToggleWidget` | `FleetShipNameWidget`, `ShipListIndexWidget`, `ShipNameToggleWidget` |
| 3020 | NewTutorialEvent |  | `TutorialManager` | `TutorialManager` |
| 3021 | GraphicsOptionsChanged |  | `OptionsPanel` | `MidgroundGeometryConfigurer` |
| 3022 | ShipToggleMultiSelect | `ShipInfo` | `BattleInputContextChooseAction`, `BattleManager`, `BattleShipSelectorAgent`, `PLEDLAKMFLP`, `ShipSelectorPanel` | `BattleManager`, `ShipInfoPanel`, `ShipSelectorPanel` |
| 3023 | MainOptionsChanged |  | `OptionsPanel` | `BattleManager`, `MultiSelectionFilterWidget` |
| 3024 | MultiFocusFireUsed |  | `PLEDLAKMFLP` | `TutorialManager` |
| 3025 | MultiFireMunitionsUsed |  | `FireMultiMunitionsButtonWidget` | `TutorialManager` |
| 3026 | MultiLaunchSquadronsUsed |  | `LaunchMultiSquadronsButtonWidget` | `TutorialManager` |
| 3027 | SkirmishPreviewMapChanged | `SkirmishMissionInfo` | `SkirmishScenePreview` | `FleetSelectAndEditWidget` |
| 3028 | RelayOrdersSent |  | `RelayOrderModule` | `RelayOrdersObjectiveNode` |
| 3029 | StealthChanged |  | `StealthModule` | `ShipInfoEventProxy` |
| 3030 | MultiFloorGridHeightUpdated | `GridMultiFloors` | `BattleManager` | `HeightStalk`, `ShipStalk` |
| 3031 | CameraTargetChanged | `Transform` | `CameraManager` | `PhotoMode` |
| 3032 | StartPhotoMode |  | `PhotoMode` | `Engines` |
| 3033 | EndPhotoMode |  | `PhotoMode` | `Engines` |
| 3034 | IrradiatedStatusAdded | `ShipInfo` | `RepairCrew` | `IrradiatedStatusWidget`, `NetworkedMissileSyncManager` |
| 3035 | SubsystemJuryRigBoostUpdated | `ShipInfo` | `JuryRigBoosterModule` | `TechnicalSupportWidget` |
