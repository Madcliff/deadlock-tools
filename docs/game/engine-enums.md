# Engine enums

<!-- Generated from the vanilla GOG 1.5.113 Assembly-CSharp.dll. See engine-map.md for the method. -->

Every enum in the game code with its values, for reading level data, bundles, saves and the DLL. Serialized data stores these as integers. Libraries are left out.

The name is often obfuscated, so search by a value or by the field in **Used by**.


## AI

- `AIBrainCylonFighter/IIPPOPIHGGC`: None=0; Docking=1; Unloading=2; Recalled=3
- `APBIDGHLHFL` (used by `FleetGroupAIData.Movement`): None=-1; Dispersion=0; Suppression=1; Hostility=2; Blockade=3; Confusion=4
- `BlackLab.AI.IOFHFAJABNH`: Inactive=0; Active=1; Completed=2; Failed=3
- `HOBKJKCJPBM` (used by `AIBrainShip.hammerAndAnvilMovement`): Rise=0; Dive=1
- `OEHOOHDBMHH` (used by `AIOverlordTacticInfo.Style`): Normal=0; HammerAndAnvil=1; Pincer=2

## Achievements

- `BlackLab.Achievements.JBNLMBICBDJ`: Trigger=0; Progress=1

## Audio

- `AIGNGOJICHG` (used by `FleetChatterReactionVoiceLine.ReactionTrigger`): None=0; NavigationOffline=1; FireControlOffline=2; EngineeringOffline=3; TechBayOffline=4; HangarOffline=5; ArmouryOffline=6; BeingShot=1000; ArmourDown=1001; HullDamage=1002; Boarded=1003; Hacked=1004; FlakUp=1005; FocusFireTarget=1006; FiringTurrets=1007; FTLFleeing=1008; Dogfighting=10000; ActiveDefending=10001; PassiveDefending=10002
- `AudioRenderer/EPIICMDMJCJ`: UNKNOWN=0; SUCCESS=1; FAIL=2; ASYNC=3
- `CEFBALDBING` (used by `UIAudioEffect.effectType`, `MenuButtonSoundFX.hoverSound`): BattleMenuNavigation=0; ConfirmMoveShipLocation=1; ConfirmMoveShipYawPitch=2; ShipCommandDial=3; FirewallDown=4; FirewallRestored=5; SubsystemDestroyed=6; SubsystemRepaired=7; CommanderXPGain=8; MissionObjective=9; MissileDetected=10; IFF_ID=11; WarroomMenuNavigation=12; DRADIS_Contact=13; StrategyMenuNavigation1=14; StrategyMenuNavigation2=15
- `CGCDJPJODBM` (used by `MusicTrackInfo.Location`): MainMenu=0; WarRoom=1; Battle=2
- `LEGHBAGHBBC`: Setup=0; Engagement=1; Cleanup=2
- `LKCLPHGHMOM` (used by `GameConfig.SkirmishBarkSet`, `FleetShip.AttachedCharacters`, `BarkDescription.Characters` +8): HelanaAgathon=0; Clothos=1; Cain=2; SinonQuade=3; ShermanCottle=4; MarcusThoon=5; SamantaAgathon=6; ClothosUnidentified=7; Wenutu=8; PrinceStefan=9; TheHerald=10; JubasSarkis=11; Crew=12; SilasNash=13; AlexSingh=14; EleanorLarsen=15; Lachesis=16; Atropos=17; HelenaDigital=18; CainInjured=19
- `MenuButtonSoundFX/NJFGOMGIHBA` (used by `MenuButtonSoundFX.clickSound`): StrategyMenu=0; Confirm=1; BattleMenu=2
- `NBKPAJKDJKM` (used by `FleetChatterUnit.UnitType`, `FleetChatterUnitReaction.UnitType`): None=0; Squadrons=1; Capitals=2; Battlestars=3; Carriers=4; Cruisers=5
- `OGAGCNLPPAO`: MainMenu=0; WarRoom=1; Battle=2; StoryBattle=3
- `WEGOAudioSource/KIEFIBIOGAK` (used by `WEGOAudioSource.playMode`): Planning=0; Simulation=1; Always=2

## Battle: core

- `ActionBase/MAMGNJJOILE` (used by `ActionBase.radialMenuPosition`, `FireMultiMunitionsButtonWidget.radialMenuPosition`, `FocusFireButtonWidget.radialMenuPosition`): Left=0; Right=1; Top=2; Bottom=3; TopLeft=4; TopRight=5; BottomLeft=6; BottomRight=7
- `BattleCommandVisualiser/OEOKCDFMEKA`: Sphere=0; Capsule=1; Target=2; Ring=3
- `BattleManager/FKOGCBONIAG`: None=0; Initialising=1; Initialised=2; Abort=3
- `CHALPDPHDMK` (used by `TutorialTrigger.triggerType`): OpenInputContext=0; ExitInputContext=1; RoundXStartedInCommandPhase=2; AnyRoundStartedInCommandPhase=3; EndTurn=4; ShipWidgetSelected=5; HasControlScheme=6; StoryMissionCompletedWarRoom=7; ProceedPressed=8; PersistentDamageEnabled=9; WarRoomStartedFirstTime=1000; SelectedShipInManageFleet=1001; AccessedTheRecruitTabInAcademy=1002; AccessedTheActiveTabInAcademy=1003; RecruitedACommander=1004; AssignedACommander=1005; AccessedPromotionUIInAcademy=1006; PromotedACommander=1007; NewStoryMissionWarRoom=1008; ShipXBuilt=1009; ShipTransferred=1010; ShipXRushed=1011; BlueprintUnlock=1012; JumpedFleet=1013; CancelledJump=1014; ArticlesOfColonizationDisabled=1015; ShipListOpened=1016; PlanetInfoUIOpened=1017; PlanetInfoUIClosed=1018; BuildQueueSelectionChanged=1019; StrategyIndexPanelTabChanged=1020; FleetActiveToggled=1021; StartOfMapBattle=2000; UnitMovementComplete=2001; UnitYawPitchComplete=2002; ShipIdentifiedStateChange=2003; ShipSelectedBattle=2004; ShipActionMenuItemSelected=2005; DirectCommandSubsystemConfirmed=2006; FTLInjectionStartedBattle=2007; BattleComplete=2008; MultiFocusFireUsed=2009; MultiFireMunitionsUsed=2010; MultiLaunchSquadronsUsed=2011
- `ChangeShipFaction/ChangeShipFactionData/CHALPDPHDMK` (used by `ChangeShipFactionData.trigger`): RoundNo=0; ObjectiveComplete=1
- `ChangeShipFaction/ChangeShipFactionData/CMMDLMLEONK` (used by `ChangeShipFactionData.navigationChange`): Unchanged=0; Disabled=1; Enabled=2
- `ControllableSatellite/EPIICMDMJCJ`: Destroyed=0; UnSecured=1; OverRun=2; Controlled=3
- `DJKHHACPGBM` (used by `SubMenuAction.Icon`, `ActionMenuButton.overrideIcon`, `ActionIconData.ActionType`): None=0; Defend=1; DirectCommand=2; DirectTurret=3; Move=4; Repairs=5; Return=6; Special=7; Squadrons=8; Target=9; Munitions=10; Hack=11; Board=12; CoordinatedReload=13; JuryRigBooster=14; PaintTarget=15; Resupply=16; MachineLearningMatrix=17; PowerTransmission=18; BombTarget=19; StealthActive=20; StealthInActive=21; Reinforcements=22; TechnicalSupport=23; PredictiveAugury=24
- `EICDBAGPPMB` (used by `ShipVeterancyRankInfo.Rank`, `CrewVeterancyRankInfo.Rank`): None=0; Rookie=1; Experienced=2; Veteran=3; Elite=4
- `FCDINLOFEAC` (used by `SetWeaponFireModeNode.newMode`): AutoFire=0; TargetedFire=1; HoldFire=2
- `FDOCIGJBFCE` (used by `WaitForBattlePhaseNode.phase`): None=0; Initialising=1; Positioning=2; Spawning=3; FTLIn=4; PrePlanning=5; Planning=6; Syncing=7; CommandExecution=8; EndOfRound=9; GameOver=10; PostWave=11
- `FleetGroup/EDEMMMAGNEM`: None=-1; Escort=0; Strike=1; Basestar=2
- `GNCBIKCCEII`: Unknown=-1; LocalHuman=0; CPU=1; Remote=2
- `HNJPANPFAEO` (used by `ResourceMissionObjectiveData.EnemyFleetFaction`, `ResourceSetupData.EnemyFleetFaction`, `ShipStockData.shipFaction` +22): None=-2; Neutral=-1; Colonial=0; Cylon=1; SagittaronSeparatist=2
- `HOEKCCMCILH` (used by `PulseWaveEffectEvent.ID`): None=0; RedPulseWave=1; BluePulseWave=2
- `IJPBBCDDKHK` (used by `ResourceMissionObjectiveData.AITargetBias`, `BattleSetupData.AITargetBias`, `Scenario.AITargetBias`): None=0; Weakest=1; Strongest=2; Civilian=3
- `JABKBFLINIH` (used by `ResourceMissionObjectiveData.CylonVeterancyRank`, `FleetShip.CylonVeterancyRank`, `ResourceMissionData.CylonVeterancyRank` +2): Standard=0; Elite=1; Command=2
- `LEGGJFCDANN` (used by `ResourceSetupData.MultiplayerPropPlacement`, `MultiplayerObjectiveTypeInfo.PropPlacement`): Random=0; CloseToPlayerOne=1; CloseToBothPlayers=2
- `NBBGAHALFMI`: None=0; Spawned=1; FTLIn=2; Normal=3; Dead=4; FTLOut=5; JumpedOut=6

## Battle: hazards and environment

- `AsteroidFactory/JGNNPLIFBMO`: Small=0; Medium=1; Large=2
- `CHDHPHFEMEP` (used by `DestructableAreaOfEffect.shipTargetTypeValue`): Capital=0; Squadron=1
- `CLENGECEANO` (used by `DustCloud.cloudType`, `DustCloudSet.dustCloudType`, `AsteroidCloudHazard.cloudType` +2): None=-1; Blue=0; Blue2=1; Green=2; Green2=3; Amber=4; BlueFeather=5; AmberFeather=6; GreenFeather=7; RagnarHaze=8; Ambrosia=9; Ambrosia2=10; AmbrosiaMultiply=11; DarkYellow=12; DarkYellow2=13; DarkRed=14; DarkPurple=15; DarkBlue=16; DarkBlue2=17; MidgroundYellow=18; DarkGreen1=19; DarkGreen2=20; MidgroundRed=21; MidgroundPurple=22; MidBrownAdditive=23; MidBrownDark=24; MidBlueAdditive=25; MidBlueDark=26; AsteroidCloud=1000; DustNebula=1001; IonizedNebula=1002; DustNebulaFeather=1003; IonizedNebulaAqua=1004
- `COOBLIEKLAO` (used by `DestructableAreaOfEffectDetector.detectorType`): AsteroidCloud=0; DustNebula=1; IonisedNebula=2; Debris=3; ECMField=4; JammingField=5
- `EKIMDONFFEH` (used by `DestructableAreaOfEffectDetector.targetTypes`): None=0; Capital=1; Squadron=2; Munition=3
- `EnvironmentGenerator/BNOAGLOGCNG` (used by `EnvironmentParameters.asteroidDensity`, `DensityMap.Density`, `DensityCluster.Density`): None=0; Low=1; Medium=2; High=3
- `HIBGEGMFCOC` (used by `SpawnableHazards.Hazard`, `EnvironmentHazardParameters.Hazard`, `HazardSaveData.HazardType` +1): None=-1; DustNebula=0; IonisedNebula=1; AsteroidCloud=2; Minefield=3; SatelliteNetwork=4
- `JCEJLPEKMNN` (used by `MissionObjectiveTargetData.propType`, `PropInfo.PropType`, `ResourceSetupData.Prop` +9): None=0; RefuellingStation=1; TyliumRefinery=2; ResearchStation=3; SatelliteRelay=4; DataStorageFacility=5; DiplomaticStation=6; ScorpiaShipyards=7; ControllableSatellite=8; ShippingHub=9; CanceranDiplomaticStation=10; NeutralProximityMine=11; DestroyedRefinery=12; GalleonArcShip=13; MediaStation=14; CylonTyliumRefinery=15; CylonCommunicationHub=16; CylonResearchStation=17; DaidalosStation=18; Avalon=19; PrisonStation=20; DestructableFreighter=21; AgricultureResearchStation=22; ControllableSatelliteSecureNetwork=23; SetPieceAsteroid001=1000; SetPieceAsteroid002=1001; SetPieceAsteroid003=1002; SetPieceAsteroid004=1003; SetPieceAsteroid005=1004; SetPieceAsteroid006=1005; SetPieceAsteroid007=1006; SetPieceAsteroid008=1007; SetPieceAsteroid009=1008; SetPieceAsteroid010=1009; SetPieceAsteroid011=1010; SetPieceAsteroid012=1011; SetPieceAsteroid013=1012; SetPieceAsteroid014=1013; SetPieceAsteroid015=1014; SetPieceIonNebula001=2000; SetPieceIonNebula002=2001; SetPieceIonNebula003=2002; SetPieceIonNebula004=2003; SetPieceIonNebula005=2004; SetPieceIonNebula006=2005; SetPieceIonNebula007=2006; SetPieceIonNebula008=2007; SetPieceIonNebula009=2008; SetPieceIonNebula010=2009; SetPieceIonNebula011=2010; SetPieceIonNebula012=2011; SetPieceDustNebula001=3000; SetPieceDustNebula002=3001; SetPieceDustNebula003=3002; SetPieceDustNebula004=3003; SetPieceDustNebula005=3004; SetPieceDustNebula006=3005; SetPieceAsteroidCloud001=4000; SetPieceAsteroidCloud002=4001; SetPieceAsteroidCloud003=4002; SetPieceAsteroidCloud004=4003; SetPieceStation001=5000; SetPieceStation002=5001; SetPieceStation003=5002; SetPieceStation004=5003; SetPieceStation005=5004; SetPieceStation006=5005; SetPieceStation007=5006; SetPieceStation008=5007; SetPieceStation009=5008; SetPieceStation010=5009; SetPieceStation011=5010; SetPieceStation012=5011; SetPieceNebula001=6000; SetPieceNebula002=6001; SetPieceNebula003=6002; SetPieceNebula004=6003; SetPieceNebula005=6004; SetPieceNebula006=6005; SetPieceNebula007=6006; SetPieceNebula008=6007; SetPieceNebula009=6008; SetPieceMine001=7000; SetPieceMine002=7001
- `KEKIDKDCFGP` (used by `DestructableAreaOfEffect.effectType`, `FormatArgumentInfo.EffectType`): Accuracy=0; MaxSpeed=1; SquadronEvade=2; DestroyMunition=3; EnemyCapitalsCannotFocusFire=4; EnemiesCannotTargetMunitions=5; CannotUseTargetMunitions=6; SquadronHullDamage=7; RandomSubsystemDamage=8; Damage=9; ReduceSubsystemMaxHealth=10; AutomaticallyIdentified=11; DisableHacking=12
- `LHJJNOOLOIH` (used by `EnvironmentParameters.skybox`, `ScenarioLightingSetup.skybox`): None=-1; BlueGreen=0; Caprica=1; Colorful=2; DarkNebula=3; Purple=4; Ragnar=5; RedOrange=6; SafeSpace=7; YellowBlue=8
- `MJDBMOAEPIK` (used by `DestructableAreaOfEffect.appliedTo`): AllTeams=0; Allies=1; Enemies=2

## Battle: missiles and mines

- `IDKLPMIDIJK` (used by `AreaOfEffectMine.effectDeployableType`, `DebrisSpawner.debrisHazardType`, `RadiusEffectMineDetonator.effectDeployableType` +2): None=-1; ChaffCloud=0; DebrisHazard=1; ECMFieldHazard=2; JammingFieldHazard=3
- `NAFCBLGOGBH` (used by `Missile.minimapIcon`, `ShipInfo.MinimapIcon`): Unknown=0; Battlestar=1; ColonialCapital=2; ViperSquadron=3; Basestar=4; CylonCapital=5; RaiderSquadron=6; ColonialMissile=7; CyclonMissile=8; ColonialPCM=9

## Battle: ship systems

- `ALIHNIHODGD` (used by `StrengthEffect.EffectType`): CommanderBonus=0; SatelliteLink=1
- `BlackLab.BSG.ShipPath/MPHGCJEHDON`: None=0; TooManySteps=1; DistanceTooSmall=2
- `DFIPECIGNPJ` (used by `TemporaryMaxHealthEffect.EffectType`): EMP=0; AreaOfEffect=1
- `DeployPlatingDrone/EPIICMDMJCJ`: Enroute=0; Restocking=1; Repairing=2; Returning=3; Returned=4
- `DeployPlatingModule/EPIICMDMJCJ`: None=0; DroneEnroute=1; DroneReturning=2
- `FlakField/ABNBMEFLDKM`: None=0; Pending=1; Active=2
- `NCICOBNCMNO` (used by `CommanderData.FleetSpecialisation`, `AIBrainCylon.specialistSubsystems`, `AIBrainCylon.highPrioritySubsystems` +9): None=-1; CIC=0; Navigation=1; FireControl=2; Engineering=3; TechBay=4; Hangar=5; Armoury=6
- `PCGNDNONNGL` (used by `TargetAnimationInfo.Type`): Missile=0; Turret=1; Hacking=2; Boarding=3; Defend=4
- `POBBGLKJHHE`: None=0; Infiltrate=1; Damage=2
- `PPMHACCLPHE` (used by `BoardingAttack.Systems`, `FlameInfo.Quadrant`, `AttachmentPoint.Quadrant` +7): None=-1; Port=0; Starboard=1; Fore=2; Aft=3; Top=4; Bottom=5; Centre=6; Broadsides=7; CIC=8
- `RepairCrew/HLMEFDJACOI`: None=0; PendingGeneral=1; PendingFocussed=2; Active=3
- `RepairCrew/MBMKMBLKOHP`: None=0; General=1; Focussed=2
- `SentryAgent/MFMGCKIEHBI`: Auto=0; Target=1
- `SentryAgent/PCGNDNONNGL` (used by `SentryAgent.availableTargets`, `SentryAgent.defaultPriorities`): Munition=0; Capital=1; Squadron=2
- `TurnaroundRepairBayModule/EPIICMDMJCJ`: Empty=0; SquadronHeadingToSlot=1; SquadronBeingRepaired=2; SquadronLaunching=3

## Battle: simulation

- `BlackLab.WEGO.BattleSimulation/EPIICMDMJCJ`: None=0; StartWaitDelay=1; StartSimulation=2; DoTick=3; WaitForNextTick=4; EndSimulation=5
- `BlackLab.WEGO.IIBHFHBJGFE` (used by `CommandIconRemoveRequirements.TargetCommand`, `CommandIconFactoryTypeData.Id`, `CommandCreatedAchievement.battleCommand`): MoveToLocation=0; TargetEnemy=1; AutoFire=2; HoldFire=3; FireMissiles=4; Repairs=5; StopRepairs=6; RamEnemy=7; LaunchFighters=8; RecallFighters=9; FightersAttack=10; FighterDefend=11; FireCountermeasures=12; FireWeapon=13; Flak=14; FlakCancel=15; Chaff=16; ChangePosture=17; Hack=18; HackCancel=19; Board=20; FTL=21; ChangeSubsystemPower=22; ChaffCancel=23; Disarm=24; DeployPlating=25; DeployPlatingCancel=26; RepairHullDrone=27; ResupplyMunition=28; CoordinatedReload=29; ChangeSentryTargetPriority=30; PaintTarget=31; PaintTargetCancel=32; Jam=33; JamCancel=34; AutofirePreferenceChange=35; JuryRigBoost=36; JuryRigBoostCancel=37; JumpOut=38; MachineLearningMatrix=39; MachineLearningMatrixCancel=40; PowerTransmission=41; PowerTransmissionCancel=42; TurnaroundRepair=43; Bomb=44; BombCancel=45; FightersDefendAtLocation=46; RelayOrders=47; Stealth=48; StealthCancel=49; RSpam=50; Reinforcements=51; TechnicalSupport=52; TechnicalSupportCancel=53
- `BlackLab.WEGO.LPGJPOOFIHC`: AssignCommander=0; MoveFleet=1; SplitFleet=2; StartFleetBuild=3

## Battle: squadrons and fighters

- `CopySquadronWeaponRotation/MFMGCKIEHBI`: CopyTurret=0; CopyFighter=1
- `DFEOHENNJCL` (used by `FighterSquadron.uiDisplayMode`): NextToMothership=0; AtBottom=1; DontShow=2
- `FighterMovementAgent/MHNJGNNIBAP`: Launch=0; Freeform=1; Formation=2
- `FighterSquadron/KDLNAOHHENN`: None=0; Attack=1; Defend=2; Board=3; Hack=4; GotoLocation=5; DeployObject=6; PaintTarget=7; DefendAtLocation=8
- `FighterSquadron/LODMNCICIEP`: Unknown=0; Unlaunched=1; Launching=2; Launched=3; Recalled=4; Destroyed=5; Boarded=6; BoardingRetreat=7
- `RaptorControlModuleBase/EPIICMDMJCJ`: RaptorUnlaunched=0; RaptorLaunching=1; RaptorHeadingToTarget=2; RaptorDocked=3; RaptorRecalling=4; RaptorDestroyed=5
- `SquadronMovementAgent/CAGOAPAKGAJ`: MoveIn=0; MoveOut=1

## Battle: weapons

- `ADFAPMFMCDL` (used by `WeaponInfo.DefaultAutofirePreference`): Closest=0; Capital=1; Squadron=2
- `BIDHIFBDHAA/LCPAGBKGPDN`: Side=0; Top=1; Bottom=2
- `EGMNIMDCPGL` (used by `WeaponMountPoint.WeaponType`, `ArmamentInfo.Weapon`, `SquadronDataTableObject.WeaponType`): ColonialLightTurret=0; ColonialFixedCannon=1; ColonialMediumTurret=2; ColonialHeavyTurret=3; ColonialRailgun=4; CylonLightTurret=100; CylonFixedCannon=101; CylonMediumTurret=102; CylonHeavyTurret=103; CylonRailgun=104; RevenantBroadside=105; BattlestarBroadside=106; ColonialRailgunDorsal=107; ColonialMediumDorsal=108; ColonialHeavyDorsal=109; CylonMediumDorsal=110; CylonHeavyDorsal=111; ManticoreCannon=112; ColonialFixedCannonMkII=113; CylonPointDefence=114; CylonLightDorsal=115; CylonFixedScorpionCannon=116; ColonialFixedTaipanCannon=117; ColonialLightDorsal=118; ColonialFixedCannonMkVII=119; CylonFixedModernRaider=120
- `HMKCMFKHBGE` (used by `Projectile.ProjectileType`, `ProjectileSpawnInfo.ProjectileType`): None=0; ColonialTracerTiny=1; ColonialTracerSmall=2; ColonialTracerMedium=3; ColonialTracerLarge=4; ColonialRailgunBullet=5; CylonTracerSmall=10000; CylonTracerMedium=10001; CylonTracerLarge=10002; CylonTracerScorpion=10003
- `TurretTargetTracker/PGDLEELCCNN` (used by `TrackAxis.axis`): YawRange=0; PitchRange=1

## Camera and cinematics

- `BDOIHHIKLFF` (used by `CameraModeInfo.Mode`, `CameraManager.defaultMode`, `CameraConfig.mode`): None=-1; Orbit=0; ShipFocus=1; Positioning=2; FTL=3; Map=4; DocoCamera=5; CinemachineCutsceneCamera=6; Flythrough=7
- `CameraBase/JCIKJPDJIAA`: Curved=0; Linear=1
- `CameraCollisionAgent/PFEFCJEPJNP`: None=-1; FreeMovement=0; Focus=1
- `CameraMovement/JDELCFANFMG` (used by `CameraMovement.StartPositionMode`): None=0; Snap=1; Animate=2
- `FaceCamera/ADMFNGNDBHI` (used by `FaceCamera.facingMode`): None=-1; DirectlyFaceCamera=0; OnlyRotateYAxis=1

## Campaign

- `ACNFPAIJCOL` (used by `UnlockBlueprintAchievement.blueprintType`): Capital=0; Munition=1; Squadron=2; Battlestar=3
- `ALKKEAENNKB`: Tylium=0; RequisitionPoints=1; CylonThreat=2
- `AllianceStatus/INFLEBOHLOK` (used by `ColonyStatus.AllianceStatus`, `AllianceStatus.Status`, `AllianceStatusDescription.Status`): Unknown=-1; Steadfast=0; Concerned=1; Unstable=2; Faltering=3; Defected=4
- `BAGKNLCJHDA` (used by `ResourceMissionData.FleetTag`, `FleetBuildData.FleetTag`): None=0; Hacking=1; Gunship=2; Carrier=3; Cruiser=4; Basestar=5
- `BJNEBLFPIBA/FEENBBKGEFF`: Locked=0; Unlocked=1; Purchased=2
- `BattleQueueItem/KDNEFAHNMCH`: NotAvailable=0; Available=1; Required=2
- `BlueprintAnnouncementAction/HKOAHJDDKEC`: InActive=0; Waiting=1; Announcing=2; Complete=3
- `CampaignSelectionManager/DCMCNBNNJNN` (used by `CampaignInfo.BuildLocation`): ShipID=0; AnchorID=1
- `CaptainSkill/LLKPFEAJICJ` (used by `CaptainSkill.valueDisplayType`): Regular=0; Percentage=1; PerTick=2
- `CommanderSpawnInfo/GHDHJLOBNIE` (used by `CommanderSpawnInfo.spawnType`): CreateCommanderWithOtherCommanders=0; CreateCommanderAndRemoveOtherCommanders=1; RemoveAllCommanders=2
- `DDODCGAHHJG` (used by `DifficultyInfo.Difficulty`, `CampaignDifficultyStartingSaveInfo.Difficulty`, `CampaignStartingResourcesInfo.DifficultyLevels` +10): Easy=0; Normal=1; Hard=2; ExtraHard=3
- `DPOJFMJDBOE` (used by `CampaignActionBase.music`, `WarRoomMusicManager.defaultTrack`, `WarRoomMusicTrack.TrackType`): None=0; Deadlock1=1; Deadlock2=2; Deadlock3=3; Deadlock4=4; BrokenAlliance1=5; Rebirth1=6
- `DaidalosBonus/OMIDMEOCGEP` (used by `DaidalosBonusCategory.Category`, `ColonyCatgeory.Category`): None=-1; Economic=0; Military=1; Scientific=2; Political=3
- `EAMANNMIMLO` (used by `CommanderData.Specialisations`, `CaptainSkill.Skill`, `CommanderSpecialisationBySubSystem.Specialisations` +1): TyliumFromFortified=0; Leadership=1; XPGain=2; PitchControl=3; YawControl=4; MaxSpeed=5; TurretRange=6; TurretAccuracy=7; TurretRangeAndAccuracy=8; SubsystemRepairRate=9; DamageReductionFlagship=10; Armour=11; DRADISRange=12; FirewallRegen=13; HullPoints=14; SquadronRepairRate=15; SquadronAccuracy=16; SquadronMaxSpeed=17; MarineStrength=18; MarineArmour=19; MunitionSalvoSize=20
- `EKFPDOHIFMG` (used by `ResourceMissionObjectiveData.ResourceMissionCategory`, `ResourceSetupData.ResourceMissionCategory`): Type1=0; Type2=1; Type3=2
- `ELDMEJCGPEH` (used by `AnchorPoint.Star`, `AnchorPoint.StarlaneEndpoints`, `StarSystemObjectInfo.StarSystem` +2): None=-1; Alpha=0; Beta=1; Gamma=2; Delta=3
- `EODMJJEPBNL` (used by `CommanderData.Gender`, `CommanderFaceData.Gender`): Male=0; Female=1; Robot=2
- `FCCDKBHGPFO` (used by `CampaignInfo.WarRoomType`): Daidalos=0; Galactica=1
- `FDINMFBDPPG` (used by `CommanderData.HomeColony`, `StoryMissionRewardsExtra.ColonyValue`, `ResourceMissionData.SecondaryColony` +12): None=0; Caprica=1; Gemenon=2; Tauron=3; Picon=4; Virgon=5; Leonis=6; Scorpia=7; Sagittaron=8; Libran=9; Aerilon=10; Canceron=11; Aquaria=12
- `GODMLLCBJAN`: None=-1; CommandPoint=0; FleetGroup=1; Captain=2
- `HoloInfo/EGDDODGPDPB` (used by `HoloInfo.screenType`): Transparent=0; Opaque=1
- `HoloInfo/MOEKFIEFHEJ` (used by `HoloInfo.objectType`): Planet=0; Fleet=1; Mission=2
- `HoloInfoSelector/GAOMIFHLHMM` (used by `TutorialEvent.holoInfoSelectMode`): AllEnabled=0; AllDisabled=1; FleetsOnly=2; PlanetsOnly=3; MissionsOnly=4
- `HolographCamera/FKCEBIKKFHM`: None=0; OverridenFixed=1
- `IELLCACJPOC` (used by `BattleSetupData.BattleType`, `CampaignState.BattleType`, `DummyData.battleType` +1): StoryMission=0; ResourceMission=1; CampaignRandomEncounter=2; MultiplayerSkirmish_PvP=3; MultiplayerSkirmish_CoOp=4; SingleplayerSkirmish=5; Survival=6; Tutorial=7
- `JDNNDNGDGDM` (used by `ResupplyTimeForSupplyType.SupplyType`, `MissileDataTableObject.SupplyType`): Short=0; Medium=1; Long=2
- `JHMGJIFJOJB`: Locked=0; Available=1; Purchased=2; Unavailable=3
- `LGDOIPCNEJI` (used by `StatModifier.BonusType`): None=-1; SupplyCosts=0; TyliumFromFortified=1; CommanderPromotionCosts=2; ShipBuildCosts=3; BlueprintCosts=4; AllyFTLCooldown=5; EnemyFTLCooldown=6; TyliumFromUnfortified=7; Repairs=8; CrewVeterancy=9; ReinforcementEscalationCap=10
- `LJPOLGLDKBA` (used by `EscortMissionData.ActiveMunitions`, `MunitionStockData.MissileType`, `ShipStockData.munitionTable` +17): None=-1; ColonialGuidedBallistic=0; CylonGuidedBallistic=1; ColonialTorpedo=2; CylonTorpedo=3; ColonialArmourPiecer=4; CylonArmourPiecer=5; CyclonIrriatedClusterbomb=6; ColonialNuke=7; CylonNuke=8; ColonialPCM=9; SagittaronGuided=10; SagittaronTorpedo=11; ColonialRaptorTorpedo=12; ColonialProximityMine=13; CylonProximityMine=14; SagittaronProximityMine=15; ColonialEmpMine=16; CylonHomingClusterMine=17; CylonPCM=18; CylonScorpionRocket=19; ColonialAssaultRaptorGuided=20; ColonialDebrisMine=21; ColonialEMPGenerator=22; CylonCometPCM=23; CylonScrambler=24; CylonOrbitalStrike=25; CylonBomberMissile=26; CylonClusterNuke=27; CylonMiniNuke=28; CylonVirusMine=29
- `LMBMMJKKJCF` (used by `MissionObjective.ObjectiveType`): Undefined=-1; EliminateAllTargets=0; Patrol=1; Escort=2; AttackSingleTarget=3; Defend=4; DestroyAssets=5; Command=6; Evacuate=7; BoardTarget=8; CustomScripted=9; DestroyAllPropTypes=10; BoardEnemyFlagship=11; SecureSatellites=12; SurvivalJumpOut=13; AvoidDetection=14; InterceptMunitions=15; DestroyShipIDs=16; SecureNetwork=17
- `MEAAHENKKPG` (used by `EscortMissionData.ActiveSquadrons`, `SquadronStockData.SquadronType`, `ShipStockData.squadronTable` +18): None=-1; ColonialViperMk1Squadron=0; ColonialViperMk2Squadron=1; ColonialRaptorSquadron=2; ColonialSweeperSquadron=3; ColonialAssaultRaptorSquadron=4; ColonialTaipanSquadron=5; CylonRaiderPrototypeSquadron=100; CylonRaiderMk1Squadron=101; CylonHeavyRaiderSquadron=102; CylonWardriverSquadron=103; ColonialSingleRaptorSquadron=104; SagittaronViperMk1Squadron=105; ColonialDeliveryRaptorSquadron=106; CylonScorpionSentry=107; ColonialEngineerRaptorSquadron=108; ColonialSignalsRaptorSquadron=109; CylonBomberSquadron=110; ColonialMessengerRaptorSquadron=111; ColonialReinforcementRaptorSquadron=112; ColonialViperMkVIISquadron=113; CylonModernRaiderSquadron=114
- `MissionObjective/MissionObjectiveTargetData/IFEOGLCIDMD` (used by `MissionObjectiveTargetData.targetType`, `MissionObjectiveSaveData.targetType`): SceneDestructableAsset=0; Prop=1; ShipType=2; ShipId=3
- `MissionRewardsExtra/MDFJOFDEIKM` (used by `StoryMissionRewardsExtra.Reward`, `MissionRewardsExtra.Reward`): None=0; IncreaseCylonFTLCooldown=1; IncreaseCylonManufacturingCooldown=2; PermanentIncomeIncrease=3; IncreaseColonyAlliance=4; AdditionalOfficerXP=5; BlueprintDiscount=6; DestroyRoamingFleet=7; GetCapitalShip=8
- `NDBFKAOICBG` (used by `ShipFactoryMemTest.shipOrder`, `MissionObjectiveTargetData.shipType`, `EscortMissionData.NPCShipType` +41): None=-1; ColonialBattlestarJupiter=0; ColonialBattlestarArtemis=1; ColonialCarrierAtlas=2; ColonialCruiserRanger=3; ColonialAssualtAmazon=4; ColonialFrigateAdamant=5; ColonialCorvetteManticore=6; ColonialFighterViperMk1=7; ColonialFighterViperMk2=8; ColonialUtilityRaptor=9; ColonialUtilitySweeper=10; ColonialDiadalosShipyards=11; ColonialAssaultBerserk=12; ColonialCruiserJanus=13; ColonialSupportCelestra=14; ColonialBattlestarMinerva=15; ColonialUtilityDeliveryRaptor=16; ColonialUtilityAssaultRaptor=17; ColonialUtilityEngineerRaptor=18; ColonialGunshipHeracles=19; ConvertedRevenant=20; ConvertedCerastes=21; ColonialFighterTaipan=22; ColonialUtilitySignalsRaptor=23; ColonialBattlestarJupiterMk2=24; ColonialUtilityMessengerRaptor=25; ColonialOrion=26; ColonialDefender=27; ColonialUtilityReinforcementRaptor=28; ColonialBattlestarMercury=29; ColonialBattlestarValkyrie=30; ColonialViperMkVII=31; ColonialFreighter=50; ColonialTransport=51; ColonialSurvivalFreighter=52; ColonialShuttle=53; CylonBasestar=100; CylonCarrierCerberus=101; CylonArtilleryArachne=102; CylonAssaultRevenant=103; CylonSupportTalon=104; CylonSupportNemesis=105; CylonRaiderPrototype=106; CylonRaiderMk1=107; CylonUtilityWardriver=108; CylonHeavyRaider=109; CylonAvalon=110; NeutralBasestar=111; CylonCruiserPhobos=112; CylonGunshipCerastes=113; CylonSupportHydra=114; CompromisedJanus=115; CylonBasestarArgos=116; CylonSentryScorpion=117; CylonSupportGorgon=118; CylonBomber=119; CylonCratus=120; CylonMedusa=121; CylonModernBasestar=122; CylonGuardianBasestar=123; CylonModernRaider=124; SagittaronManticore=200; SagittaronAdamant=201; SagittaronAmazon=202; SagittaronRanger=203; SagittaronFighterViperMk1=204; SagittaranFreighter=205
- `NLACPOELCPH` (used by `CodexDataBlock.DataBlockList`): FleetPoints=0; ModelViewer=1; SizeClass=2; Speed=3; TurnRate=4; MunitionReloadRate=5; DRADISRange=6; FTLCooldown=7; Advantages=8; Penalties=9
- `NNKFACMLCMM` (used by `MusicTrackUnlockLevelInfo.Campaign`, `CampaignManager.campaignType`, `CampaignSelectionManager.defaultCampaign` +4): Deadlock=0; Quorum=1; SinAndSacrifice=2; GalacticaRebirth=3; GhostFleet=4; Armistice=5
- `OEIEMJHJKGM`: Initialising=0; Planning=1; CommandExecution=2; GeneratingBattles=3; ResolveBattles=4
- `PGPDKABPPIM` (used by `ResourceMissionObjectiveData.Seasons`, `CampaignInfo.ResourceMissionSeasons`, `StoryMissionInfo.Season`): None=-1; Season1=0; Season2=1
- `PLHBAHKLIML`: Ship=0; Munition=1; Squadron=2
- `SkillSelectWidget/CIDNBNBMMLG`: Blank=0; Top=1; Middle=2; Bottom=3
- `StoryMissionInfo/JEBGOLBPHHB` (used by `StoryMissionPrereq.PreReqType`): SquadronType=0; Ship=1
- `StrategyIndexPanel/MKAHKODCKKC`: Fleets=0; Missions=1; Cylons=2; Map=3

## Campaign: script actions

- `ChangeCampaignFlagsCampaignAction/FGFMPHICNDL` (used by `ChangeCampaignFlagsCampaignAction.Flag`): ResourceMissionsAllowed=0; FTLLimitRange=1; AICanBuildFleets=2; AIFleetsCanMove=3; CreateCommanders=4; AllowColonyIncomes=5; AllowFTLCooldowns=6; AIFleetsIgnoreJumpRestrictions=7; AIFleetsIgnoreJumpCooldowns=8; PreventArticlesFromDisabling=9; RemoveAllAlliance=10; GhostFleetActive=11; DisableCylonThreat=12; DisableTrade=13
- `WaitForEventCampaignAction/IDGALNLOIBB` (used by `WaitForEventCampaignAction.campaignEvent`): PostBattleProceed=0; StoryMissionComplete=1

## Data tables and factories

- `CommandNotificationInfo/MGIFIKGNFFJ` (used by `CommandNotificationInfo.ExtraInformaion`): None=0; MissileType=1; SquadronType=2; Target=3
- `GraphicsOptionData/EALKKANOEPO` (used by `GraphicsOptionData.inputType`): Dropdown=0; Toggle=1
- `IGLJHFOJJPA` (used by `LoadingScreenHintInfo.Usage`): Generic=0; SeasonOne=1; SeasonTwo=2
- `KHDCJEMLPLM` (used by `CollidableInfo.CollidableType`): Static=0; Dynamic=1
- `PHAMMDHEOPJ` (used by `GraphicsOptionData.Type`): GraphicsPreset=0; ScreenResolution=1; AntiAliasing=2; TextureQuality=3; ModelQuality=4; VSync=5; Fullscreen=6

## Debug and test

- `AutoPlayer/KPLOOGJCHCB`: RepairFleet=0; ResupplyFleet=1; Proceed=2
- `DebugSessionRecorder/IMDPMNGNHDO`: BattleCommand=0; LoadScene=1
- `DevConsolePanel/JECOANFDGFF`: Main=0; AutoplayerOptions=1; BattleSetupOptions=2
- `MGBAAJEPPLC` (used by `test_planets.DontTest`, `ResourceSetupData.Planet`, `CelestialBodyInfo.CelestialBodyType` +1): Sun=0; Caprica=1; Gemenon=2; Tauron=3; Picon=4; Virgon=5; Leonis=6; Scorpia=7; Sagittaron=8; Libran=9; Aerilon=10; Canceron=11; Aquaria=12; Ragnar=13; Marathon=14; Zeus=15; Persphone=16; Icarus=17; Pallas=18; Troy=19; Hera=20; Styx=21; Phoebe=22; Hestia=23; Ophion=24; Thanatos=25; GenericMoon=100

## Foundation

- `BlackLab.Foundation.ACMKEOOAIHD`: Other=-1; Ballistics=0; Munitions=1; Flak=2; Collision=3; ProximityDetonation=4
- `BlackLab.Foundation.BGBMODANNFJ`: Left=0; Right=1
- `BlackLab.Foundation.BMNGGPIGHLI` (used by `TutorialEvent.gamepadButtonsPrevented`, `DetectGamepadButtonPressed.targetButton`, `FadeInMenuOnGamepadButton.openMenuButton` +6): Button0=0; Button1=1; Button2=2; Button3=3; LeftStickClick=4; RightStickClick=5; AuxLeft=6; AuxRight=7; ShoulderLeft=8; ShoulderRight=9
- `BlackLab.Foundation.HMFMLKKCBDN` (used by `SendGameEventOnPress.gameEvent`): ScenarioStarting=0; ChangeActiveShip=1; ShipDamaged=2; AssetDestroyed=3; ShipMissed=4; ShipRepaired=5; ShipSubSystemDamaged=6; ShipPostureChanged=7; ShipPostureConfirmed=8; ShipSubsystemPowerChanged=9; ShipRouted=10; ShipRallied=11; ShipChangedTeams=12; RequestEndTurn=13; MissileLaunched=14; MissileCollision=15; MissileDetonate=16; ShipCreated=17; ShipAppeared=18; ShipRemoved=19; StartSimulation=20; EndSimulation=21; StartTeamUpdates=22; CollisionDetected=23; FightersLaunched=24; FighterLost=25; FightersDocked=26; NewObjectiveV1=27; ObjectiveFailedV1=28; ObjectiveSucceededV1=29; BattleComplete=30; Tick=31; StartReplay=32; EndReplay=33; ChangeWeaponMode=34; IdentificationStatusChanged=35; HackStatusChanged=36; ShipBoarded=37; BoardingPartyEliminated=38; BoardingPartySuccess=39; BoardingPartyRecalled=40; DockingShipRecalled=41; ProximityDeviceDetonated=42; JumpComplete=43; NewBattleQueueItem=44; ObjectiveRestored=45; RepairsCompleted=46; AssetDamaged=47; MissionResuming=48; ReplayTick=49; ReplayPrevious=50; ChangeUILanguage=51; ScenarioClosing=52; PostBattleTick=53; StartPrePlanning=54; PostBattleTickComplete=55; ShipSubSystemDamagedDirectly=56; MultiplayerReconnected=57; ChangeUIScale=58; AboutToLoadSaveGame=59; DisabledGamepadButtonsChanged=60; SquadronGroupChanged=61; ShipHullRepaired=62; ShipExtraPlatingAdding=63; EndTeamUpdates=64; LastShipFtlIn=65; BoardingCombatStarted=66; BoardingCombatEnded=67; MissileRedirected=68; MissileSalvoLaunchComplete=69; MunitionResupplied=70; MunitionFactoryUpdated=71; FTLInjectionMovementModeChanged=72; DetailsChangedPostWave=73; SatelliteLinkBonusAdded=74; SatelliteLinkBonusRemoved=75; BattleInitialised=76; MusicTrackChanged=77; LoadingSaveGame=78; SquadronEvadeBonusChanged=79; TotalSubsystemPowerChanged=80; ObjectiveNodeActivated=81; ObjectiveNodeDeactivated=82; BattlePhaseChanged=83; ShipJumpedOut=84; ObjectiveNodeInitialised=85; BoardingShipRecalled=86; BoardableCharactersChanged=87; MissileDamaged=88; NewBattleRound=89; SubsystemMaxHealthEffectAdded=90; SubsystemMaxHealthEffectRemoved=91; SubsystemMaxHealthEffectExpired=92; SatelliteCaptured=93; EnterInputContext=1000; ExitInputContext=1001; ShipWidgetSelected=1002; ShipTransferred=1003; ChangeControlScheme=1004; SaveProgress=1005; UIChanged=1006; UISelectedObjectChanged=1007; ShowUserEngagement=1008; UserEngagementComplete=1009; ArmourAdded=1010; DroneLaunched=1011; AIOverlordGoalsFinished=1012; SurvivalMapChosen=1013; SurvivalShipAdded=1014; AIOverlordFinished=1015; SelectedShipInManageFleet=2000; AccessedRecruitTab=2001; AccessedActiveTab=2002; RecruitedACommander=2003; AssignedACommander=2004; AccessedPromotionInAcademy=2005; PromotedACommander=2006; NewStoryMission=2007; ShipStartedBuilding=2008; ShipRushed=2009; BlueprintUnlocked=2010; StoryMissionCompleted=2011; HoloInfoHovered=2012; HoloInfoSelected=2013; FleetRemoved=2014; FleetCreated=2015; NewMissionMarker=2016; ArticlesEnabledStateChanged=2017; AllianceChanged=2018; ResourceMissionCompleted=2019; SkirmishCompleted=2020; CommanderDestroyed=2021; CampaignCompleted=2022; ColonyStatusChanged=2023; ShipAdded=2024; FleetChanged=2025; ResetCollisionCheckers=2026; ProceedPressed=2027; RemovingMissionMarker=2028; ShipListOpened=2029; PlanetInfoUIOpened=2030; PlanetInfoUIClosed=2031; BuildQueueSelectionChanged=2032; FleetRepaired=2033; AboutToExitBattle=2034; AreaOfEffectsAdded=2035; AreaOfEffectsRemoved=2036; ChangeActiveCamera=2037; NewCutsceneCamera=2038; NewDialogueLine=2039; NewAudioLogMarker=2040; RemovingAudioLogMarker=2041; FleetSetInactive=2042; ShipDetachedWarRoom=2043; CylonThreatChanged=2044; NewRoundStarted=2045; StrategyIndexTabChanged=2046; FleetActiveToggled=2047; FleetHoveredUI=2048; DestructableSelected=3000; UnitMovementCommandComplete=3001; UnitYawPitchControlComplete=3002; ActionMenuItemSelected=3003; DirectCommandSubsystemSelected=3004; FTLInjectionStarted=3005; CommandCreated=3006; CommandRemoved=3007; NetworkMatchListUpdated=3008; NetworkGameCanBegin=3009; CreatedJumpCommand=3010; CancelledJumpCommand=3011; TyliumChanged=3012; ReqPointsChanged=3013; MultiplayerReady=3014; ActionMenuOpened=3015; ShipRetreatStateChange=3016; OfficerRemoved=3017; JoinRoomFailed=3018; FleetShipChanged=3019; NewTutorialEvent=3020; GraphicsOptionsChanged=3021; ShipToggleMultiSelect=3022; MainOptionsChanged=3023; MultiFocusFireUsed=3024; MultiFireMunitionsUsed=3025; MultiLaunchSquadronsUsed=3026; SkirmishPreviewMapChanged=3027; RelayOrdersSent=3028; StealthChanged=3029; MultiFloorGridHeightUpdated=3030; CameraTargetChanged=3031; StartPhotoMode=3032; EndPhotoMode=3033; IrradiatedStatusAdded=3034; SubsystemJuryRigBoostUpdated=3035
- `BlackLab.Foundation.IPBCADEKGHM` (used by `TutorialEvent.gamepadDpadButtonsPrevented`, `DetectGamepadButtonPressed.dpadButton`): Up=0; Down=1; Left=2; Right=3
- `BlackLab.Foundation.LODGroup/CLGFKEMOEBB`: None=-1; LOD0=0; LOD1=1; LOD2=2; Culled=3
- `BlackLab.Foundation.MPFHDDFPBMN/KLPDLGJIEMA`: Initiated=0; Inflitrating=1; Damaging=2; Ended=3
- `BlackLab.Foundation.PAPBDJEMGDD`: None=-1; Info=0; Warning=1; Error=2

## Input

- `BHNOFHMPBFG` (used by `GameConfig.controlDevice`, `TutorialSequence.controlDeviceNeeded`, `UIShowIfControlScheme.targetControlScheme`): MouseAndKeyboard=0; Gamepad=1
- `BattleInputContextShipDestination/ONEMIPKNHHB`: Location=0; Orientation=1
- `ECPLEPGAKKH`: None=0; Hover=1; LeftClick=2; RightClick=3; LeftStartDrag=4
- `FBJNDNDGFCA` (used by `FireMultiMunitionsButtonWidget.shortcutKey`, `LaunchMultiSquadronsButtonWidget.shortcutKey`, `ShortcutKeyWidget.keyFunction` +4): None=-1; CameraForward=0; CameraBackward=1; CameraLeft=2; CameraRight=3; ZoomIn=4; ZoomOut=5; RotateLeft=6; RotateRight=7; RotateUp=8; RotateDown=9; Pause=10; Go=11; FocusOnActive=12; NextShip=13; PreviousShip=14; ToggleProjections=15; ToggleWeaponArcs=16; LaunchCountermeasures=17; LaunchDrones=18; LaunchRepairbots=19; LaunchSubsystemRepairbots=20; SpecialAttack=21; TargettedFire=22; AutoFire=23; HoldFire=24; Ram=25; RecallFighters=26; SelectTarget=27; Defend=28; MoveToLocation=29; Select=30; ShowOptionsMenu=31; ReplaySpeed=32; ReplayBack=33; Slot1=34; Slot2=35; Slot3=36; Slot4=37; ShowActionMenu=38; ShowTurnMenu=39; CameraSpeedUp=40; Cancel=41; ReplayNext=42; ShowMap=43; SystemProcesses=44; StartShipMoveMode=45; SpecialAttack2=46; SpecialAttack3=47; Slot5=48; Slot6=49; AddToMultiSelection=50; RemoveFromMultiSelection=51; ToggleMultiSelectFilter=52; DefendAtLocation=53; CameraSlowDown=54; CameraRise=55; CameraLower=56; PhotoModeSaveScreenshot=57; ReplayHideUI=58; FlythroughCameraToggle=59
- `FEHMNJFCLOI` (used by `GamepadShipSelectionWidget.allowedContext`, `TargetWidget.allowedInputContexts`, `ActivateOnInputContext.context` +1): None=-1; ChooseAction=0; FunctionMenu=1; Simulation=2; Options=3; SaveGame=4; Sync=5; WarRoom=1000; Blueprints=1001; BuildShips=1002; FleetGroupAcademy=1003; TyliumReport=1004; SelectedFleet=1005; ManageFleet=1006; MissionBriefingWarRoom=1007; ProcessBattleQueue=1008; SelectJumpDestination=1009; HideUI=1010; Choose3DLocation=2000; ChooseFlakLocation=2001; RepairSubsystem=2002; ChooseTarget=2003; DirectCommand=2004; PositionShips=2005; PostBattleBriefing=2006; ShipBattleDestinatation=2007; ShipActionMenu=2008; TurretTargeting=2009; Replay=2010; ChooseTargetSubsystem=2011; CylonSystemProcesses=2012; OverheadMap=2013; PrePlanning=2014; Disconnected=2015; ChooseTargetQuadrant=2016; ChooseTargetMunition=2017; Choose3DMultiLocation=2018; ChooseMultiTarget=2019; MPSetupConnecting=3000; MPSetupLanding=3001; MPPublicLobby=3002; MPCreateMatch=3003; MPJoinMatch=3004; MPFleetBuildsLanding=3005; MPFleetBuildsCreating=3006; MPFleetBuildsLoading=3007; MPFleetEdit=3008; MPFleetBuildsEditingLoading=3009; MPPreGame=3010; MPPlayerProfile=3011; MPWaitRankedMatch=3012; MPWaitCreatedGame=3013; MPPractice=3014; MPPracticeInitial=3015; MPWaitPrivateGame=3016; SkirmishPreGame=4000; SkirmishFleetBuildsCreating=4001; SkirmishFleetBuildsEditing=4002; SkirmishFleetBuildsEditingLoading=4003; SkirmishConnecting=4004; SkirmishInitial=4005; SurvivalConnecting=5000; SurvivalObjective=5001; SurvivalFleetEdit=5002; SurvivalPlayerProfile=5003; SurvivalPreGame=5004; SurvivalLanding=5005
- `PKAOIKKHCCO` (used by `KeyMapping.group`): None=0; WarRoom=1000; BattleCommandAny=2000; BattleCommandCapitalOnly=2001; BattleCommandSquadronOnly=2002; BattleReplayOnly=2003; BattleSimulationOnly=2004; MainMenu=3000
- `SelectPanelOnGamepadButton/CJDHBHNIEPL`: Closed=0; InButtons=1; InList=2
- `ShipMovementGamepadPrompts/JMLMIPOMEBL`: None=-1; NotMoving=0; Moving=1; YawPitch=2

## Multiplayer

- `BPONLDGNAHA/HOAJHEJMFHH`: Casual=0; Ranked=1
- `EGIKGBAJKME` (used by `NetworkPlayerStatusChangeArgs.status`): Undefined=-1; Configuring=0; Syncing=1; Ready=2; Planning=3; Simulating=4; Paused=5
- `HBGBNCKGKIM`: Default=0; SqlLobby=2; AsyncRandomLobby=3
- `HMFOMNGCDLK`: Others=0; All=1; MasterClient=2
- `JKAGJGODPCP`: DoNotCache=0; MergeCache=1; ReplaceCache=2; RemoveCache=3; AddToRoomCache=4; AddToRoomCacheGlobal=5; RemoveFromRoomCache=6; RemoveFromRoomCacheForActorsLeft=7; SliceIncreaseIndex=10; SliceSetIndex=11; SlicePurgeIndex=12; SlicePurgeUpToIndex=13
- `LAENBGOKOHD`: None=0; Connected=1; Matching=2; Configuring=3; Battling=4
- `MultiplayerWinByForfeit/KAPIHPKCNOP`: BothPlayersConnected=0; OtherPlayerDisconnected=1; ThisPlayerDisconnected=2
- `NetworkedGameManager/KMPGGHDMKOM`: ShipSpawned=1; PlayerStatusChange=2
- `PGBJAEMIPLP`: FillRoom=0; SerialMatching=1; RandomMatching=2
- `PPHIADCKEGM` (used by `ServerSettings.PunLogging`): ErrorsOnly=0; Informational=1; Full=2

## Platform, DLC and boot

- `PIIAHPIDPCP`: None=0; NoController=1; NoUser=2

## Replay

- `GAMODNDJLPI` (used by `ShipVisibleStateEvent.State`): None=0; Visible=1; Unidentified=2; Invisible=3; Stealth=4; Phantom=5; Dead=6
- `IHILBAMLPLF` (used by `PreventActionInfo.Action`): None=0; Back=1; Board=2; ChaffCloud=3; Defend=4; DirectCommand=5; BoostFirewalls=6; FireMissile=7; FlakField=8; HackTarget=9; LaunchFighters=10; Move=11; MoveToLocation=12; MunitionSubMenu=13; RecallFighters=14; RepairGeneral=15; RepairSubMenu=16; RepairSubsystem=17; SelectTarget=18; SubMenu=19; TurretTargetting=20; CylonSystemProcesses=21; Disarm=22; MiniJump=23; Retreat=24; AssignSquadronGroup=25; DeployPlating=26; RepairHull=27; ResupplyMunitions=28; CoordinatedReload=29; SentryTargetPriority=30; Jam=31; PaintTarget=32; JuryRigBooster=33; MachineLearningMatrix=34; PowerTransmission=35; Bomb=36; DefendAtLocation=37; RelayOrders=38; Stealth=39; RSpam=40; Reinforcements=41; FightersReinforce=42; TechnicalSupport=43; PredictiveAugury=44
- `KPEMDKEEECO` (used by `WeaponFireEvent.HitEffects`, `MissileDetonateEvent.DamageEffect`): None=0; Armour=1; Hull=2; Destroyed=3
- `NPPJNLLLBOM` (used by `ParticleSystemEvent.ParticleEventType`): Emit=0; Snapshot=1; Disable=2
- `OEFDFMBMMOL` (used by `ReplayEventBase.EventType`): Motion=0; ObjectStatusChange=1; RendererStatusChange=2; ChangeMaterial=3; WeaponFire=4; LaunchMissile=5; DetonateMissile=6; ParticleSystemEvent=7; Trail=8; DetonateShip=9; FlakExplosion=10; PCMDetonation=11; HackBeam=12; ChaffCloud=13; Wreckage=14; LaunchSquadron=15; FtlEffect=16; DetonateMine=17; ShipPhantomState=18; FlightPods=19; MineEject=20; DamageFxUpdate=21; DroneAnimationChange=22; CoordinatedReloadEffect=23; MissileRedirected=24; PulseWaveEffect=25; ECMFieldShrink=26; FleetChatter=27; SplitMissile=28; ShiStealthState=29; ShipVisibleState=30
- `TutorialEvent/CILHAAOFKGM` (used by `TutorialEvent.onlyUseFor`): KeyboardAndGamepad=0; Keyboard=1; Gamepad=2

## Saves and files

- `BlackLab.FileIO.HOLHIIJCOJK`: SUCCESS=0; UNDEFINED_SAVE=65536; UNDEFINED_LOAD=65537; DISK_FULL=65538
- `CILOGMLGGCC` (used by `GameConfig.MultiSelectionFilter`): CapitalsAndSquadrons=0; CapitalsOnly=1; SquadronsOnly=2
- `GCMMMKDBCDH` (used by `GameConfig.LeftClickDrag`): MultiSelect=0; PanCamera=1
- `MGJPBGOEJBO`: Ship=0; Missile=1; Squadron=2; Other=3
- `SaveAgent/JHOEEIMGAHJ`: Pending=0; Cancelled=1; Confirmed=2
- `SaveGamePanel/LMKHBEDMIEF`: Load=0; Save=1; Delete=2; Import=3
- `UniqueId/AAPBDEIMIPE` (used by `UniqueId.Category`): Misc=0; Ship=1; Prop=2; Missile=3; Weapon=4; BoardingPoint=5

## Story missions and objectives

- `ChangeFactionNode/CMMDLMLEONK` (used by `ChangeFactionNode.navigationChange`): Unchanged=0; Disabled=1; Enabled=2
- `GJDJFAHMDDD` (used by `ConversationTrigger.TriggerType`): Opening=0; NewObjective=1; RoundNo=2; EnemyAppears=3; Closing=4; Script=5
- `INIAOINFNKD` (used by `DialogueLine.Alignment`): Left=0; Right=1
- `IPOJGJFGFNO` (used by `FailMissionNode.reason`): ObjectiveFailed=0; AllShipsDestroyed=1; ImportantShipDestroyed=2; CustomReason=3
- `KAIANHEEAOC` (used by `UpdateUIOverrideSettingsNode.battleWidgetSettingMode`, `BattleUIOverrideSettings.BattleWidgetDisplaySettingMode`): Default=0; ShowTitleOnly=1
- `LaunchSquadronNode/KFELDLDCCHN` (used by `LaunchSquadronNode.squadronState`): Unlaunched=0; Launching=1; Launched=2; Succeeded=3
- `MHDNEDEHFHL`: InProgress=0; Succeeded=1; Failed=2
- `MNPIJNLOIEK` (used by `UpdateUIOverrideSettingsNode.shipInfoPanelMode`, `BattleUIOverrideSettings.ShipInfoMode`): Default=0; DestructableOnly=1
- `MonitorHPNode/HGJPKNAPOBB` (used by `MonitorHPNode.succeedWhen`): BelowHullThreshold=0; AboveHullThreshold=1
- `RoundStartingEventNode/NFOFLIPPBJP` (used by `RoundStartingEventNode.Phase`): PrePlanning=0; Planning=1
- `SpawnBuildBayShip/IHHHFKOLAPA` (used by `SpawnBuildBayShip.fleet`, `SpawnBuildBayShip.team`): Player=0; Neutral=1

## Survival

- `BJOIKGGAPLM` (used by `SurvivalWaveEffectForDifficulty.Difficulty`, `SurvivalModeState.Difficulty`, `ScoreMultiplierPerDifficultyInfo.Difficulty` +2): None=0; Easy=1; Normal=2; Hard=3
- `IKJHHIGLHJG` (used by `SurvivalMapEffectElement.Effect`): Salvage=0; FTLCooldown=1; ReinforcementCountdown=2; AdditionalReinforcements=3; InstantSIGINT=4; NoSIGINTInfo=5; CylonProcessingPower=6; EnableRepairResupply=7; RepairResupplyCost=8
- `PJMAFLKCBHL` (used by `SurvivalGlobalEffectBarkInfo.EffectsRequired`, `SurvivalMapEffect.EffectGroupType`, `SurvivalMapEffect.ExcludeEffects`): None=0; Respite=1; KnownCoordinates=2; SecretLocation=3; PreprocessedData=4; NetworkInhibitor=5; RepairAndResupply=6; ResourceScarcity=7; DRADISInterference=8; RelentlessPursuit=9; StagingGround=10; CorruptedData=11; CylonCommandForces=12; LimitedWorkshops=13
- `SurvivalWaveEffects/DLIJCLJGPLC` (used by `SurvivalWaveEffects.GlobalEffects`): Positive=0; Negative=1; Either=2
- `SurvivalWavesPanel/HHEHEPCAOLB`: ShowMapName=0; ShowWaveNumber=1; ShowNothing=2

## Tutorial

- `FHFKJENJBMA` (used by `TutorialEventCue.buttonImage`, `ConsoleButtonImageData.ButtonType`, `ShowGamepadIcon.buttonType`): None=-1; Button0=0; Button1=1; Button2=2; Button3=3; LeftStick=4; RightStick=5; DPad=6; LeftBumper=7; RightBumper=8; LeftTrigger=9; RightTrigger=10; LeftStickClick=11; RightStickClick=12; AuxRight=13; AuxLeft=14; BothTriggers=15; DPadUp=16; DPadRight=17; DPadDown=18; DPadLeft=19; BothBumpers=20
- `ILKMHOGHCFJ` (used by `TutorialEventHighlight.tutorialHighlightItem`, `TutorialHighlightObject.highlightType`): EndTurn=0; Done=1; BuildShipsButton=1000; ManageFleetButton=1001; BlueprintsButton=1002; FleetAcademyButton=1003; FleetAcademyRecruitTab=1004; FleetAcademyActiveTab=1005; FleetAcademyRecruitButton=1006; FleetAcademyAssignButton=1007; FleetAcademyPromoteButton=1008; BuildXShipButton=1009; RushButtonBuildShips=1010; FleetGroup=1011; ShipXInManageFleet=1012; TransferArrowInManageFleet=1013; BlueprintUnlockButton=1014; StoryMission=1015; BuildButtonBuildShips=1016; RushButtonShipWidget=1017; JumpButton=1018; CommanderSelectWidget=1019; ProceedButton=1020; BlueprintPurchaseButton=1021; FlagButton=1022; StrategyIndexButton=1023; StrategyIndexMissionTab=1024; StrategyIndexBriefingButton=1025; StrategyIndexFleetTab=1026; StrategyIndexTransferButton=1027; AvailablePromotionSkillButton=1028; EconomyButton=1029; MissionBriefingDismiss=1030; FleetTransferTargetWidget=1031; UnitRepairButtons=1032; ActiveFleetToggle=1033; StrategyIndexTradeButton=1034; ShipProjection=2000; ShipYawMoveControls=2001; ActionMenuItem=2002; DirectCommandSubsystem=2003; Ship=2004; PostureSlider=2005; BoostToggle=2006; FocusFire=2007; LoadoutSlot=2008; BackNoHighlight=2009; ReplayButton=2010; MapButton=2011; MultiFocusFire=2012; MultiFireMunitions=2013; MultiLaunchSquadrons=2014; MultiselectFilter=2015; OptionsLeftClickMode=2016
- `TutorialEventCue/ECAPLOCFMJI` (used by `TutorialEventCue.cueType`): Regular=0; Hotkey=1; GamepadButton=2
- `TutorialSequence/BLKNLJNAINJ`: Stopped=0; WaitingToStart=1; PlayingEvent=2; WaitingForNextEvent=3

## UI

- `BAPEOPAGDAG`: Unacquired=0; Acquiring=1; Acquired=2
- `BBEODPAENED/AAEHLAKBIAG`: None=-1; StartNewCampaign=0; ResumeCampaign=1; StartSkirmish=2; PostBattle=3; StartSurvival=4
- `BCMONGDJCFB/HAAJEKKMOHP`: System=0; Starlane=1; OuterPlanet=2
- `BDCIFOMGFOM/CMGJCLKMFNH`: Large=0; Medium=1; Small=2
- `BJCPLJNNMJC` (used by `PreGamePanel.OnReady`): PlayerSelection=0; AISelection=1
- `BLAKIBHFMHD` (used by `FilterCheckboxWidget.checkboxType`): Colonial=0; Cylon=1; PlayerMade=2; Fleets4k=3; Fleets8k=4; Fleets12k=5; Fleets16k=6
- `CECHAJEIOMK` (used by `RankIconFactoryTypeData.id`): LtColonel=0; Colonel=1; Commander=2; RearAdmiral=3
- `CEGPCNOMGBD` (used by `FleetGroupPanelConnector.panelMode`): FtlInjection=0; SelectedFleet=1; ManageFleetLeft=2; ManageFleetRight=3; AssignFleet=4; BuildShipsLeft=5; BuildShipsRight=6; MultiplayerEditFleet=7; MultiplayerPreGame=8
- `CommandIconFactoryTypeData/AIJFDENNDDM` (used by `CommandIconFactoryTypeData.IconTypeUsed`): UseDefault=0; Squadron=1; Missile=2
- `CommandIconRemoveRequirements/FEFGGIDOLFD` (used by `CommandIconRemoveRequirements.Type`): SimulationStart=0; CommandCreated=1; TargetDestroyed=2
- `Cursor3D/AODIHALLICF`: None=0; Location=1; Pitch=2
- `DialogPanel/OOKNHPLAOHO`: Confirmation=0; Notification=1; Custom=2; ConfirmationTimed=3
- `ELGKEJLKEMM` (used by `ResourceMissionObjectiveData.DLCRequired`, `CharacterDLC.DLCsRequired`, `MusicTrackInfo.DLCRequired` +11): None=-1; Firepower=0; SGUCampaign=1; Survival=2; SinAndSacrifice=3; Rebirth=4; GhostFleet=5; Armistice=6; ModernShipsPack=7
- `FEDNAJLFKEF` (used by `ShipVeterancyRankEffectInfo.Effect`, `ShipDataTableObject.AdvantageList`, `ShipDataTableObject.PenaltyList`): TurretRange=0; TurretAccuracy=1; MunitionSalvoSize=2; DamageReduction=100; SubsystemRepair=101; SquadronRepair=102; HullRegen=103; MarineArmor=200; MarineStrength=201; FlakDamage=202; FlakRange=203; BoardingStrength=204; PostureEffect=300; ProcessingPower=301; SystemOverclock=302; SquadronLaunch=400; SquadronEvade=401; PitchControl=500; YawControl=501; MaxDistance=502; DRADISRange=600; FireWallRegen=601; HackingStrength=602; MiniJumpRange=603; MunitionResupplyRate=604; FirewallStrength=605; StealthDrainRate=606; StealthRechargeRate=607
- `FleetSelectWidget/CPPMOFIGKIJ`: None=-1; PlayerSelectAllowEditing=0; PlayerSelectPreventEditing=1; Edit=2; AISelect=3
- `GABEGKFIKFI` (used by `MissileDataTableObject.Guidance`): Undefined=0; Unguided=1; Target=2; PCM=3; AreaOfEffect=4; MultiTarget=5
- `HCJINHPGLML/ENJNHJHDJMO`: Squadron=0; Munition=1
- `HJJANNPLHKH`: ActiveCommanders=0; PromotionSelect=1; AssignSelect=2
- `HLKDPMOGPBF/ONEMIPKNHHB`: None=0; Horizontal=1; Vertical=2; SelectingSlots=3; End=4
- `HealthBarWidget/IJJMELPCNOL` (used by `HealthBarWidget.healthTextDisplayMode`): CurrentHealthOnly=0; CurrentAndMaxHealth=1; Percentage=2; None=3
- `IKELJFOLMBF`: Unlaunched=0; Launching=1; Launched=2
- `MainMenuManager/NINBCEFJOOA`: SelectTopFunction=0; Options=1; LoadGame=2; SelectDifficulty=3; ImportSave=4
- `MainMenuPanel/JECOANFDGFF`: TopLevel=0; CampaignSelect=1; DifficultySelect=2
- `MovementReportPanel/LineItem/NLPNBAOHKCH` (used by `LineItem.InfoType`): StatusReport=0; NewsFeed=1
- `MultiCursor3D/AODIHALLICF`: None=0; Location=1; Pitch=2
- `OptionsPanel/FCFBNBONLKD`: Sound=0; Camera=1; Other=2
- `OptionsPanel/JJPOPIPFHJM`: MainOptions=0; GraphicsOptions=1; KeyRemapping=2
- `PGHFLKNAJDF` (used by `ShipInfo.ShipClass`, `ShipDataTableObject.ShipClass`, `ShipClassIconFactoryTypeData.id`): None=-1; Carrier=0; Cruiser=1; Gunship=2; Support=3; Squadron=4; Battlestar=5; Corvette=6; Frigate=7
- `PublicLobbyPanel/EBMKKCBOJOK`: All=0; Verses=1; CoOp=2
- `Ship3DLabel/DEFEGNFPACG`: Hidden=0; IconOnly=1; IconAndText=2
- `Ship3DLabel/PMKNPNMGPLF`: Notification=0; Status=1
- `ShipInfoWidget/EBCIEJLGFGP` (used by `ShipInfoWidget.slotDisplayMode`): TopRight=0; BottomRight=1; FleetPointTally=2
- `ShipSelectorWidget/HGCMLFMFKPK`: FleetShip=0; NPCShipList=1; SquadronShipList=2
- `SystemTabWidget/CNGMNEEJPEP`: Planets=0; Fleets=1
- `TabPanel/CFOMGOJCNJJ`: None=-1; Play=0; Practice=1; Fleet=2; Profile=3; Exit=4; Objective=5
- `UINavigationConnectSelectables/MFMGCKIEHBI` (used by `UINavigationConnectSelectables.mode`): Vertical=0; Horizontal=1; VerticalFlipped=2; HorizontalFlipped=3
- `UIShowIfDLCActive/DBGCLPIDIGB` (used by `UIShowIfDLCActive.ifNotActive`): DisableImage=0; DeactivateGameObject=1; DimImage=2
- `VideoBrowserPanel/JECOANFDGFF`: VideoBrowser=0; CinematicsBrowser=1; ScreenshotGallery=2
- `WaitPrivateGameWidget/HDGDHONFPFJ`: Connecting=0; ReadyToInvite=1; OpeningInviteDialog=2; WaitingForInviteResponse=3; FriendJoiningMatch=4

## UI: battle

- `BattleTooltipWidget/MHPEPKNKFPE`: Ship=0; TitleDescription=1; LeftRightAligned=2
- `LGCHJDPFLNH`: TopRight=0; TopLeft=1; BottomRight=2; BottomLeft=3
- `SlotInfoWidget/IGEIBBFLCOJ` (used by `SlotInfoWidget.slotWidgetMode`): OnShipWidget=0; InSlotSelectionList=1

## UI: framework

- `BlackLab.UI.UIActiveIfOtherActive/JBDEKDFNCAJ` (used by `UIActiveIfOtherActive.ifOtherActive`): SetThisActive=0; SetThisInactive=1
- `BlackLab.UI.UIWidgetList/JKMLMPJKIKF` (used by `UIWidgetList.listScaleMode`): None=0; TopToBottom=1; CentredVertical=2; CentredHorizontal=3; WithinContentScaler=4
- `BlackLab.UI.UIWidgetList/LNFGGBANILN` (used by `ConnectWidgetListToFleetGroupPanel.controlDirection`, `ConnectWidgetListToOtherList.controlDirection`, `ConnectWidgetListToSelectable.controlDirection`): Up=0; Down=1; Left=2; Right=3; LeftBumper=4; RightBumper=5
- `BlackLab.UI.UIWidgetList/NDKKOJGGKNC/IIADNLPJIEM` (used by `ConnectWidgetListToFleetGroupPanel.widgetButtonType`, `ConnectWidgetListToOtherList.widgetButtonType`, `ConnectWidgetListToSelectable.widgetButtonType`): All=0; Top=1; Bottom=2

## Visual effects

- `BAMIJBALLOA`: PayloadEncryption=0; DatagramEncryption=10
- `CBBGDJJLKAB`: Auth=0; AuthOnce=1; AuthOnceWss=2
- `CopyRotationAxis/MEDCMEGCOIN` (used by `CopyRotationAxis.targetAxis`, `CopyRotationAxis.thisAxis`): X=0; Y=1; Z=2
- `Explosions/DCKNCIDFBDN` (used by `DetonationState.stage`): NotStarted=0; InProgress=1; Complete=2
- `IMAOENOGALA`: Custom=0; Steam=1; Facebook=2; Oculus=3; PlayStation=4; Xbox=5; Viveport=10; NintendoSwitch=11; None=255
- `KGCFMDNHBIK/MGIPOMKNBHM`: CheckUserOnJoin=1; DeleteCacheOnLeave=2; SuppressRoomEvents=4; PublishUserId=8; DeleteNullProps=16; BroadcastPropsChangeToAll=32
- `KILKKPHFBMB`: MasterServer=0; GameServer=1; NameServer=2
- `NDMCKEHMJPE`: CreateRoom=0; JoinRoom=1; JoinRandomRoom=2; JoinOrCreateRoom=3
- `OJCCPCHMIEA`: Uninitialized=0; PeerCreated=1; Queued=2; Authenticated=3; JoinedLobby=4; DisconnectingFromMasterserver=5; ConnectingToGameserver=6; ConnectedToGameserver=7; Joining=8; Joined=9; Leaving=10; DisconnectingFromGameserver=11; ConnectingToMasterserver=12; QueuedComingFromGameserver=13; Disconnecting=14; Disconnected=15; ConnectedToMaster=16; ConnectingToNameServer=17; ConnectedToNameServer=18; DisconnectingFromNameServer=19; Authenticating=20
- `OMPCHEEBICC` (used by `ServerSettings.PreferredRegion`): eu=0; us=1; asia=2; jp=3; au=5; usw=6; sa=7; cae=8; kr=9; in=10; ru=11; rue=12; none=4
- `SoftNormalsToVertexColor/PCHEOMHEACM` (used by `SoftNormalsToVertexColor.method`): Simple=0; AngularDeviation=1

## Unplaced obfuscated types

- `AAEHIBKPHJC`: A=1; B=2; C=4; D=8; E=16
- `ANFBAFHBHME`: Null=0; Value1=1; Value2=2; Value3=3
- `APNENDDECOA`: Default=0; CreateIfNotExists=1; JoinOrRejoin=2; RejoinOnly=3
- `BKMDKHFNJDK`: Ok=0; Cancel=1
- `CAFPMEPBAOL`: All=0; Others=1; MasterClient=2; AllBuffered=3; OthersBuffered=4; AllViaServer=5; AllBufferedViaServer=6
- `CFKMMJLIEEH`: InMapShipAndSelectorUI=0; JustSelectorUI=1; JustInMapShip=2
- `CJHELBBBMCH`: DisconnectByServerUserLimit=1042; ExceptionOnConnect=1023; DisconnectByServerTimeout=1041; DisconnectByServerLogic=1043; Exception=1026; InvalidAuthentication=32767; MaxCcuReached=32757; InvalidRegion=32756; SecurityExceptionOnConnect=1022; DisconnectByClientTimeout=1040; InternalReceiveException=1039; AuthenticationTicketExpired=32753
- `EKJNDOPKAPA`: Confirmed=0; Cancelled=1
- `ELPMAKNKFBM`: White=-1; Red=0; Blue=1; Yellow=2
- `FAAAPLBFGLG`: RadialMenu=0; ShipInfoPanel=1; Both=2
- `FBNJJGOHOMI`: A=0; B=1; C=2; D=3; E=4
- `GDMMPIAJMCK`: Disconnected=0; Connecting=1; Connected=2; Disconnecting=3; InitializingApplication=4
- `HBFPBHCADLD`: Apply=1; CalculateButDontApply=2
- `HHKIFLGMKIN/ABLAMABFEHD`: FlagA=1; FlagB=2; FlagC=4; FlagD=8; FlagE=16; FlagF=32
- `HHKIFLGMKIN/GPPOPFIAPPP`: A=0; B=1; C=2; D=3; E=4; F=5
- `HMMEHJDIGLH`: WithinBoundary=0; InSlowDownZone=1; InNoFlyZone=2
- `KGPCCBNMCNB`: DoesntMatter=0; InDaidalosFleet=1; NotInDaidalosFleet=2
- `KMPCHIGDLPP`: Horizontal=0; Vertical=1; Grid=2
- `NNKLILPAGIK`: OnConnectedToPhoton=0; OnLeftRoom=1; OnMasterClientSwitched=2; OnPhotonCreateRoomFailed=3; OnPhotonJoinRoomFailed=4; OnCreatedRoom=5; OnJoinedLobby=6; OnLeftLobby=7; OnDisconnectedFromPhoton=8; OnConnectionFail=9; OnFailedToConnectToPhoton=10; OnReceivedRoomListUpdate=11; OnJoinedRoom=12; OnPhotonPlayerConnected=13; OnPhotonPlayerDisconnected=14; OnPhotonRandomJoinFailed=15; OnConnectedToMaster=16; OnPhotonSerializeView=17; OnPhotonInstantiate=18; OnPhotonMaxCccuReached=19; OnPhotonCustomRoomPropertiesChanged=20; OnPhotonPlayerPropertiesChanged=21; OnUpdatedFriendList=22; OnCustomAuthenticationFailed=23; OnCustomAuthenticationResponse=24; OnWebRpcResponse=25; OnOwnershipRequest=26; OnLobbyStatisticsUpdate=27; OnPhotonPlayerActivityChanged=28; OnOwnershipTransfered=29
- `OAKOPPDFDGD`: None=0; Game=1; Actor=2; GameAndActor=3
- `OFNFEENFOHF`: CannotJump=0; PartialJump=1; FullJump=2; AllDestroyed=3
- `OLPPOABKHKO`: StartCampaign=0; CompleteAnimationSequence=1; CompleteStoryMission=2
- `OMGHPFFDMDG`: AnimationSequence=0; AddStoryMission=1; CustomEvent=2
- `ONCNNELJGDJ`: NotRequired=0; NotStarted=1; InProgress=2; Ready=3; Failed=4
- `PCBAEIKDFOC`: Create=0; Snaphot=1; Disable=2; DisableRenderer=3
- `PEGDFBLNIPA`: Spooling=0; Ready=1; TechBayOffline=2; Repairing=3; Destroyed=4; JumpedOut=5; SquadronActive=6
