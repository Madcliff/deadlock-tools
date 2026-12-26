# Command-line reference

Run commands from the project directory with `python -m deadlock_tools`, or use `deadlock` after an editable installation. Run any tool with `-h` for its flags and defaults.

## Settings and output

```bash
python -m deadlock_tools config --levels "/path/to/BSG_Data" --dll "/path/to/BSG_Data/Managed/Assembly-CSharp.dll" --bundles "/path/to/ship-bundles"
python -m deadlock_tools config
python -m deadlock_tools gui --no-browser
```

- `deadlock.json` shares paths between the GUI and CLI. `--levels`, `--dll`, and `--bundles` override the relevant paths for tools that accept those options.
- The configured work folder is the continuing edit location. It mirrors `BSG_Data/`, with level files at the root, the DLL in `Managed/`, and ship bundles in `StreamingAssets/`. The editor has no separate output folder.
- Table and DLL edits build on a staged file of the same name where available. `--fresh` uses the configured source for the operation. A fresh write can replace the staged copy it targets.
- Bundle edits read the selected path or bundle name. Keep related prefab edits in a single invocation when rebuilding from the same source.
- Relative paths supplied on the command line are resolved from your working directory. Relative settings-file paths resolve from the project directory or the directory containing the single-file build.

### Install to game

| Command | Effect |
|---|---|
| `install --check [--json]` | List the work folder's files that are new or different in the game. |
| `install` | Copy them into the game and keep what they replace. All or nothing. |
| `install --undo` | Put back what the last install replaced. Repeat for the one before. |

The game folder is `--game PATH`, else `game` in `deadlock.json` (`config --game PATH`), else the game that holds `levels`. It must contain `BSG.exe` and `BSG_Data`. See [Install, verify, and roll back](workflows.md#install-verify-and-roll-back).

On Linux, `gui --install-launcher` adds Deadlock Tools to the application menu and writes a clickable
`Deadlock Tools.desktop` beside the `.pyz`. `gui --reuse` opens the editor that is already running from the same build,
or starts one. Running `deadlock.pyz` without arguments and without a terminal does the same as `gui --reuse`.

## Ship database

Run `python -m deadlock_tools shipdb COMMAND [ARGS]`. Provide `--levels` with the complete level folder for normal play so the write reaches each applicable copy of the table. Use `--levels path/to/level0` to inspect one scene. Squadron data is read from an assets file such as `sharedassets9.assets` and can also be located by scanning the level folder.

| Command | Effect |
|---|---|
| `list` | List ships and key stats. |
| `show SHIP` | Show a ship's fields, advantages, penalties, and veterancy. Use the exact field names when editing. |
| `set SHIP FIELD VALUE` | Change a scalar field such as `ArmorFront` or `BuildCost`. |
| `vet [SHIP]` | Show XP requirements and rank bonuses. |
| `setvet SHIP RANK EFFECT VALUE` | Update an existing effect. |
| `addvet SHIP RANK EFFECT VALUE` | Add or replace an effect. |
| `removevet SHIP RANK EFFECT` | Remove an effect. Use `all` in place of the effect to clear the rank. |
| `copyvet TARGET SOURCE` | Replace the target ship's rank bonuses with the source ship's. |
| `setxp RANK XP` | Change the shared fleet crew XP requirement for a rank. |
| `munitions [NAME]` | List munition types or show one exact name. |
| `setmunition NAME FIELD VALUE [FIELD VALUE ...]` | Update values such as `MaxMissiles` and `StandardSalvoSize`. |
| `blueprints` | List campaign research unlocks. |
| `addblueprint SHIP [OPTIONS]` | Add a research unlock and make the ship buildable. Use `--like`, `--cost`, `--campaigns`, `--mission`, `--label`, `--list`, `--unlocked`, or `--keep-build-stats` to control the result. |
| `fleetinfo` | Read campaign fleet limits. |
| `setfleetinfo FIELD VALUE [FIELD VALUE ...]` | Set limits such as `MaxShips` and `StartingFleetPointCap`. |
| `skirmishinfo` | Show the ships allowed per skirmish / multiplayer fleet (`SkirmishDataTables.maxShips` in level6/7/8/9; stock 10, consoles 8). |
| `setskirmishinfo maxShips N` | Set it (1-99; also `maxShipsConsole`). See [game/skirmish.md](game/skirmish.md). |
| `fleeticons [--factory FACTORY] [--json]` | List the fleet icon table (`FleetModelFactory`, default; `ProjectionFactory`; or `all`): each entry's ship, prefab pointer and, when the shared asset file is beside the level files, the model name (`JupiterMk2Fleet`). `--json` prints `{"factories", "tables": [{"file", "source", "factory", "entries": [{"id", "name", "ship", "prefab", "model"}]}]}`. See [game/fleet-icons.md](game/fleet-icons.md). |
| `fleeticon TARGETS SOURCE [--factory FACTORY] [--add-missing] [--bundle-name NAME]` | Copy a prefab reference to one or more targets. `--add-missing` creates absent factory entries for cloned ships, plus missing `ShipImageDataTable` and `ShipFactory` rows; `--bundle-name` names the battle bundle for a new `ShipFactory` row (default: the ship name in lower case without spaces). Without `--bundle-name` an existing `ShipFactory` row is kept as it is. |
| `commanders` | Show ranks, XP, leadership intervals, traits, and specialisations. |
| `setcommanders [--add N] [--xp-growth F] [--every-level]` | Extend the commander rank tables. XP growth compounds on the previous promotion cost. The tool checks every table against the signed 32-bit XP limit (2,147,483,647) before writing. Pair this with a DLL rank-cap patch. |
| `fixspecs [--revert-specs]` | Repair the commander specialisation lists or restore the shipped Tactician list. |
| `squadrons [NAME]` | List every squadron (fighters, hull pool, per-fighter hull, max speed, loss thresholds), or show every editable field of one. |
| `setsquadron NAME FIELD VALUE ...` | Set `MaxShipCount` (1–16; resizes thresholds and formation), `ShipLoss 2,4,8,...`, `HullFactor`, `FighterHull`, or any squadron field (`MaxVelocity`, `MaxHullPoints`, `RetreatDistance`, `launchVelocity` ...). Match part of a name or use `all`. The fighter count and hull are also written to the `SquadronDataTable` of the level files beside the assets file. See [docs/game/squadrons.md](game/squadrons.md). |
| `squadronabilities [SQUADRON]` | Abilities on each squadron prefab (menu and slot), and which squadrons each ability can be copied from. Needs the optional UnityPy support and the game's `globalgamemanagers.assets` (`--game-data`) and `Managed` folder (`--managed`); both default to the levels folder. |
| `setsquadronability SQUADRON add\|remove ABILITY [--donor SQUADRON]` | Add an ability (`board`, `disarm`, `boost_firewalls`, `hack`, `jamming`, `chaff`, `paint_target`, `bomb`, `fire_missile`) by copying it and its helper component from a donor prefab into the squadron's Abilities submenu, or remove one. `setsquadronability SQUADRON set ABILITY field=value ...` changes an ability's settings (e.g. `set chaff maxStock=20`; `squadronabilities` lists them). `stealth` is built in instead of copied: `--battery N` (default 100), `--cooldown TURNS` (default 1), `--stealth-active`; it needs a custom-module DLL with `CustomStealthFallback` (any build from now on), and the command says when the target DLL lacks it. Keeps the table's info-panel `AbilityIDs` in step; Fire munitions also gives a squadron without munitions the donor's. Writes `sharedassets9.assets` and the level files. |
| `addsquadron DONOR NewPrefabNameSquadron [--table-name N] [--display-name T] [--heading T] [--description T] [--type-id N]` | New squadron type: copies the donor prefab in `sharedassets9.assets`, its `SquadronDataTable` entry (all six copies), registers the prefab in level9's `SquadronFactory`, adds optional localisation strings, and adds a squadron enum member to the DLL (written to the output's `dll`/`Managed` folder). |
| `setsquadronbays PREFAB [--launch-like PREFAB]` | Add a squadron type to the launch bays of every carrier that may carry it, on each bay that takes the `--launch-like` squadron (default: the stock squadron its name contains). Writes the carrier bundles to the output's `bundles` folder. `addsquadron` does this for the donor automatically. |
| `addmunition DONOR "New name" [--display-name T] [--heading T] [--description T] [--munition-id N] [--no-research]` | New munition type: copies the donor's missile prefab (new `missileType`), its munition and icon table rows (six levels), its `MissileFactory` entry, optionally its research entries and new text, and adds a munition enum member to the DLL (output `dll` folder). Edit its stats with `setmunition`. See [docs/game/munitions.md](game/munitions.md). |
| `jamming` / `setjamming global\|squadron ID\|ship ID speed=.. evade=.. accuracy=..` | Show or set jamming penalties: `global` edits `DataTables.JammingPenalty` in level5/85/9; `squadron` / `ship` writes a per-jammer override to `deadlock-jamming.txt` in the output bundles folder (value `-` = back to global; needs the custom-module DLL's CustomJamming). |
| `enemyfleets [TEXT] [--json]` | List the computer's fleets, fleet sets and difficulty rows whose name contains `TEXT`. See [game/enemy-fleets.md](game/enemy-fleets.md). |
| `setenemyfleet FLEET SETTING VALUE ...` | Change a fleet (name, or `COMPOSER/NAME` when both campaigns have it). Settings: `ships "SHIP:SQUADRONS:MUNITIONS;..."` (replaces the list), `add "SHIP[:SQUADRONS[:MUNITIONS]]"` (empty slots are filled with something that fits), `remove N`, `wave N`, `survival`, `reinforcement`, `disadvantaged`, `skirmish` (`yes`/`no`), `dlc IDS\|none`, `suffix TEXT` (the skirmish menu shows the first ship's name and this text), `tag None\|Hacking\|Gunship\|Carrier\|Cruiser\|Basestar` (fleet type, second campaign), `sets N,N` (also add the fleet to these campaign fleet sets). |
| `newenemyfleet COMPOSER/NAME [like FLEET] SETTING VALUE ...` | Create a fleet, with the settings of `setenemyfleet`. `like` copies a fleet's ships, type, suffix and DLC; without it, give `ships`. The fleet appears nowhere until it is in a set, or used in survival or skirmish. Example: `newenemyfleet "CylonFleetComposer/Medusa Pack" ships "Cylon Medusa;Cylon Medusa" skirmish yes suffix Pack sets 3`. |
| `removeenemyfleet FLEET` | Take a fleet made with `newenemyfleet` out of its sets and remove it. The game's own fleets can't be removed. |
| `swapenemyship OLD NEW [TEXT] [EVERY]` | Replace a ship type in every fleet whose name contains `TEXT` (`""` = all), or only one in every `EVERY`. |
| `setenemyset COMPOSER/NUMBER\|COMPOSER/new [name ..] [unlock N] [points N] [fleets A,B]` | Change or add a campaign fleet set. |
| `setenemydifficulty Easy\|Normal\|Hard\|ExtraHard [multiplier F] [additional N] [cap N] [unlimited yes\|no]` | Campaign fleet counts per difficulty, in both campaigns. |
| `campaignbalance [TEXT] [--json]` / `setcampaignbalance KEY VALUE ...` | Show or set colony tylium, alliance changes, repair costs, officer chance, emergency jump cost and trade-ins, e.g. `tylium.caprica.steadfast 60`. See [game/campaign-balance.md](game/campaign-balance.md). |
| `battlerules [TEXT] [--json]` / `setbattlerules KEY VALUE ...` | Show or set FTL cooldowns, boarding penalties, the delay between missile orders, survival repair costs and the tactical jump distance, e.g. `ftl.easy.size3 1`. |
| `munitionstats MUNITION` / `setmunitionstats MUNITION STAT=VALUE ...` | Show or set a munition's combat stats on its missile prefab: `hull`, `armour`, `subsystem`, `blast`, `spread_damage`, `spread_count`, `irradiate`, `irradiate_turns`, `irradiate_percent`, `speed`, `range`, `accuracy` (guided only), `turn_rate`. The table's listed values follow. |
| `squadronmunitions [TYPE]` / `setsquadronmunitions TYPE ID[,ID...]\|none` | Show or set the munition types a squadron type carries (slot order). Munitions must match the squadron's faction. The fighter's `MunitionSlots` in the ship database follows. When another squadron type shares the fighter with a different count, the squadron gets its own copy of the fighter (ship row, factory entries, bundle copy to the output's `bundles` folder, ShipType enum member to its `dll` folder). |
| `squadronresearch [TYPE]` / `setsquadronresearch TYPE CAMPAIGNS [cost=RP] [mission=ID] [label=T] [unlocked=yes\|no]` / `setsquadronresearch TYPE CAMPAIGNS remove` | Show or edit which campaigns research a squadron type (`CAMPAIGNS`: `0,2,5` or `all`; 0 Deadlock … 5 Armistice), its RP cost, the story mission required first (-1 = none), its node label and whether it starts unlocked. Edits both research tables (level5, level85). Only the named keys change on an existing entry. |
| `allocations [CARRIER]` | Squadron types each carrier may put in its fighter and utility slots (from `SquadronDataTable`). |
| `setallocation TYPE allow\|deny CARRIER[,CARRIER]` | Allow or deny a squadron type on capital ships (edits its `shipExclusionList` in all six level copies). `setallocation TYPE FIELD VALUE ...` edits `IsUtility`, `Faction`, `DLCRequired`, `PointValue`, costs, `XP`, `DefaultGroup`, `MoveOnLaunch`, list flags. |

## Ship prefab bundles

Run `python -m deadlock_tools weapons BUNDLE [OPTIONS]`. Use a file path or a name from the bundle folder. Plain and encrypted UnityFS inputs are accepted. Saved output is encrypted by default. Use `--no-encrypt` for a plain copy.

| Task | Options |
|---|---|
| Inspect the prefab or list only its mounts | `--inspect`, `--list-mounts` |
| Change every turret of one weapon type to another | `--swap-weapon [WHERE:]OLD=NEW` (repeatable; WHERE = quadrant, mount-name prefix or all; OLD may be `*`), e.g. `--swap-weapon fore:4=121` |
| Duplicate or resize mounts | `--copies`, `--clone SELECTOR=N`, `--scale SELECTOR=S`, `--clone-scale` |
| Respace cloned mounts | `--respace SELECTOR=GAP` (move existing clones so every turret is at least GAP game units apart; originals stay put) |
| Lay bow guns out in the mouth trench (Mercury-type bow) | `--trench-layout SELECTOR` (quadrant, `all` or mount-name prefix), `--trench-gap GAP` (game units, default 4), `--trench-upper-rows N` (default 1), `--trench-floor-rows N` (default: as many as needed). Runs after the other weapon options; every turret gets MeshScale 1.0 and clones that do not fit are removed. See [docs/game/ship-scale.md](game/ship-scale.md#bow-guns-in-the-mouth-trench-mercury-mk2) |
| Put mounts back to a donor bundle | `--reset-mounts DONOR_BUNDLE` (path or name), `--reset-mounts-selector SELECTOR` (default `all`), `--reset-mounts-parts position,rotation,angles,scale,weapon,quadrant` (default all), `--reset-mounts-keep-extra` (keep mounts the donor lacks, such as `_x2` clones). Runs before `--trench-layout` |
| Scale the whole ship | `--ship-scale S` (absolute, 1 = stock; turrets keep their size). See [docs/game/ship-scale.md](game/ship-scale.md) |
| Control turret placement | `--layout offset\|mid\|free`, `--offset`, `--gap`, `--min-gap`, `--no-mirror`, `--no-hull-follow` |
| Add carrier and munition controls | `--fighter-slots`, `--utility-slots`, `--munition-slots`, `--bay-offset`, `--icon-offset`, `--slot-parts`, `--split-squadrons`, `--squadron-groups` (submenu sizes in slot order, any number of groups; they must add up to FighterSlots + UtilityFighterSlots and never change those counts) |
| Edit launch bays, munition launchers, remove slots | `--list-bays` (ids), `--bay-layout FILE.json` (including launch bay `rotation` in quaternion coordinates and `launchPath` points), `--realign-bays` (cloned bays as mirrored port/starboard pairs). See [docs/game/launch-bays.md](game/launch-bays.md) |
| Align bay types with database slot order or move a marker | `--align-launch-bays` with both slot totals, `--bay-icon SLOT=X,Y,Z` (repeatable) |
| Passive ship systems | `--hull-regen` (positive, hull only), `--munition-factory` |
| Flak field | `--flak FIELD=VALUE` (repeatable), editing the ship's FlakField: `BaseDamagePerTick.HullDamage` / `ArmourDamage` / `SubSystemDamage` / `SubsystemSpreadCount` / `SubsystemSpreadDamage` / `AppliesIrradiatedStatus` / `IrradiatedTurns` / `IrradiatedPercentage` / `Range`, `FlakRange.Min` / `FlakRange.Max`, `FlakAreaLength`, `FlakAreaRadius`, `FlakExplosionsPerTick`. Unknown fields, negative values and a Max below Min are refused; a Min above Max raises Max to Min + 1. Only ships that already have flak. `--inspect` lists the values. See [game/flak.md](game/flak.md) |
| Jamming (Cylon Wardriver's Jamming mode) | `--jamming`, `--jam-range` (default 500), `--jam-missile-chance` (0-1, default 0.6); run again to change the settings. `--jam-speed`, `--jam-evade`, `--jam-accuracy` (number or `global`): the penalties this ship's jamming gives, written to `deadlock-jamming.txt` next to the output bundle (needs the custom-module DLL's CustomJamming) |
| Custom ship modules | `--custom-armour-repair`, `--custom-squadron-replacement`, `--custom-drone-resupply`, `--custom-magazine-capacity`, `--custom-emp-pulse`, `--custom-targeted-emp` |
| Module subsystems (link a specific ability stat to subsystem health) | `--module-subsystem MODULE:SOURCE:MIN:MAX` (repeatable; replaces the ship's list), `--clear-module-subsystems`. `--inspect` lists them. See [ability stat codes and examples](game/subsystems.md#module-subsystems) |
| Subsystem crew modifiers | `--subsystem-modifier STAT:SOURCE:MIN:MAX` (repeatable; replaces the ship's list), `--clear-subsystem-modifiers`. `--inspect` lists them. See [docs/game/subsystems.md](game/subsystems.md) |
| Micro-FTL | `--mini-jump`, `--jump-range`, `--jump-delay`, `--jump-duration`, `--jump-cooldown` |
| Predictive Augury | `--augury`, `--augury-uses` |
| Stealth | `--stealth ORION_BUNDLE`, `--stealth-battery`, `--stealth-start`, `--stealth-mesh` |
| Defender and Celestra support abilities | `--turnaround-repair-bay`, `--targeted-resupply`, `--deploy-plating`, `--technical-support`, `--marine-reinforcement` |
| Override support donor bundles | `--defender-donor PATH`, `--celestra-donor PATH` (default: `colonialdefender` / `colonialcelestra` from the configured bundle folder, then the work folder) |
| Tune Deploy Plating | `--plating-supply`, `--plating-drone-load`, `--plating-facing-cap`, `--plating-rate` |
| Hydra Hull Repair Drones | `--hull-repair-drones`, `--hydra-donor`, `--hull-drone-capacity`, `--hull-drone-salvo`, `--hull-drone-repair-rate`, `--hull-drone-lifetime`, `--hull-drone-launch-delay` |
| Armour Repair Drones | `--armour-repair-drones` adds a standalone armour-drone bank and action with independent stock, salvo size, repair rate, lifetime and launch delay. It can be installed alongside Hull Repair Drones. Both can target their own ship with the custom DLL. |
| Hydra Coordinated Reload | `--coordinated-reload`, `--reload-reduction`, `--reload-delay`, `--reload-cooldown` |
| Gorgon Machine Learning Matrix | `--machine-learning-matrix`, `--matrix-range`, `--matrix-evade-per-hit`, `--matrix-maximum-evade`. Requires a Tech Bay. |
| Medusa RSpam | `--rspam`, `--rspam-power`, `--rspam-overclocking`, `--rspam-range`, `--rspam-beams`, `--rspam-ai-targets`, `--rspam-ai-priorities 116,120,20` (ship IDs in order, or `none`). Requires a Tech Bay and allied Cylon processor targets. |
| Capital jamming battery | `--jam-battery-drain`, `--jam-battery-reserve`, `--jam-battery-recharge`. Drain and recharge are charge per 120 battle ticks. Use `default` to clear an override. |
| Group abilities in the battle menu | `--ability-submenu` |

```bash
python -m deadlock_tools weapons colonialmercury --inspect
python -m deadlock_tools weapons colonialmercury --clone fore=1 --clone-scale 0.7 --mini-jump
python -m deadlock_tools weapons colonialmercury --hull-regen 0.2 --custom-armour-repair
python -m deadlock_tools weapons colonialmercury --custom-targeted-emp --ability-submenu
python -m deadlock_tools weapons colonialmercury --clone fore=2 --layout free --trench-layout fore
python -m deadlock_tools weapons colonialmercurymk2 --reset-mounts colonialmercury --reset-mounts-parts position --reset-mounts-keep-extra
python -m deadlock_tools weapons colonialmercurymk2 --subsystem-modifier squadron_repair:hangar:0:0.5 --subsystem-modifier 201::1:2
```

In `--subsystem-modifier`, STAT is a crew-stat number or name (`102`, `squadron_repair`) and SOURCE is `0`–`6` or a
subsystem name (`hangar`, `Tech Bay`). An empty SOURCE means the stat's own subsystem (201 → Armoury). MIN is the bonus
at 0 source health and MAX the bonus at full health, in veterancy `BonusAmount` units (0.5 = +50% for percentage stats).

The last two commands are a separate recipe. Combine the desired prefab options in one `weapons` call to keep both sets of edits when using the same input. Micro-FTL needs a compatible prefab, including an FTL effect and Tech Lab. Stealth needs the Orion bundle as a donor. The tool reports missing components and radial-menu capacity errors.

### Support settings

| Ability | Options |
|---|---|
| Turnaround repair | `--repair-bay-fraction` (0–1), `--repair-bay-relaunch-offset X,Y,Z` |
| Targeted resupply | `--resupply-range`, `--resupply-swap-time`, `--resupply-cooldown` |
| Deploy Plating | `--plating-range`, `--plating-supply`, `--plating-drone-load`, `--plating-facing-cap`, `--plating-rate` |
| Technical support | `--technical-support-range`, `--technical-support-spare-parts`, `--technical-support-parts-rate`, `--technical-support-boost`, `--technical-support-resupply-seconds`, `--technical-support-minimum-repair`, `--technical-support-unlimited-parts on/off` |
| Marine reinforcement | `--marines-per-raptor` |

Supply only the options you want to change. When adding an ability to a new bundle, include its ability flag. Use `--inspect` to read the settings back.

Custom module flags append the matching MonoScript and MonoBehaviour records to the ship bundle. Armour repair clears Hull Resin's negative-rate armour flag and preserves positive hull repair. Squadron replacement clears the `ShipInfo` flag used by the legacy Munition Factory revive patch while keeping the Munition Factory itself for ordinary resupply. The matching custom-module DLL must be installed before launching the game. Drone resupply defaults to 1 plating per battle tick (120 per 120-tick turn at the base rate); ships can configure their own rate in the editor. The same module handles all three reserves. Set the plating rate to 0 to pause Deploy Plating resupply. Hull and armour drone banks are opt-in. Armour drones default to 0.05 per battle tick before crew and subsystem bonuses, while hull drones have their own rate. The default of -1 follows the plating rate for existing configurations. Fractional units accumulate until a whole drone can be returned. For CLI edits on ships with Drone Resupply installed, use `--prefab-fields '{"CustomDroneResupplyModule.resupplyHullRepairDrones":true,"CustomDroneResupplyModule.resupplyArmourRepairDrones":true}'` and set each flag independently.

Experimental EMP adds a battle action and configurable ship module. Activating it queues the pulse for the start of the next turn; `detonationDelayTicks` adds a configurable delay after that event (default 0). The default range is 1,000 units and cooldown is one turn. It reduces enemy subsystem maximum health by 8 for 240 ticks, stuns enemy squadrons for 360 ticks (`disableSquadronTicks`), applies the game's native jamming evade penalty for 360 ticks (`fighterEvadeDebuffTicks`), and immediately destroys hostile missiles in range. Its target scan includes child fighter ships, which the game's regular radius query omits. The detonation notification reports fighter squadrons stunned, fighters jammed, and missiles destroyed. The 360-tick duration matches the vanilla Cylon Virus Mine's default jamming field; durations remain independently configurable. Team and faction checks exclude friendly ships and missiles. It does not alter munition capacity or stockpiles.

Instant Plating also queues its effect: activation applies the configured extra armour at the start of the next turn, with `activationDelayTicks` as an optional additional delay (default 0). Both abilities can be cancelled by activating the queued action again before the turn starts; once the start event occurs, the delay/effect cannot be cancelled. Both delay settings are simulation ticks: 10 ticks per second and 120 ticks per 12-second turn. The EMP fighter-stun duration remains independently configurable.

Use `--turnaround-repair-actions N` to add or reconcile 1–8 independent turnaround repair bays. The tool writes one
repair module and one action per bay under **Fighters → Repair Bay**. At eight bays, open **Other** for bays 7–8.
The matching DLL also creates a launch-slot button per module and assigns indexed shortcuts. To install the ability on a new bundle, also pass `--turnaround-repair-bay` (the Defender donor is picked automatically).

**Directional Missile Screen** is added with `--custom-missile-screen`. After adding it, use
`--prefab-fields '{"CustomMissileScreenModule.capacity":12,"CustomMissileScreenModule.durationTurns":2}'`
to edit the prefab. Other fields are `width`, `height`, `offset` from ship centre, and `munitionType`
under the same `CustomMissileScreenModule.` prefix. Use `-1` for all eligible munitions or a numeric munition ID.

**Vortex Crush** is added with `--custom-vortex-crush`. Set the module’s radius, target range, pull per movement tick, squadron multiplier, collapse armour damage, cooldown and friendly fire in the editor or through `--prefab-fields`. Set `CustomVortexCrushModule.friendlyFire` to `false` for an enemy-only vortex. Set `CustomVortexCrushModule.hullOverflowPercent` between 0 and 100 to choose how much unabsorbed collapse damage reaches the hull. The default is 25.

## UI layout

Run `python -m deadlock_tools ui fix-overflows` to stage Unity UI layout fixes in the configured work tree. For the commander detail panel, it adds a vertical `ScrollRect` to `SkillsWidgetList`, links the existing list component, and clips overflow at the content panel. This allows the skill entries to scroll while the commander profile fields remain fixed. The command
sets ship slot lists to resize vertically as their contents gain rows, wraps ship-card icons into two rows, and makes
the battle ship squadron panel tall enough for two rows. It edits `level5`, `level85`, `level9`, and
`sharedassets5.assets` under `work/BSG_Data/`.
Python users need the optional UnityPy support: `python -m pip install '.[ui-assets]'`. The Windows standalone archive
includes this support.

## DLL patches

Run `python -m deadlock_tools dll check` to inspect the staged DLL or configured source. An explicit DLL path inspects that file directly. The report includes the detected built-in patches, commander limits, munition load, repair shortcuts, and fleet limits. Built-in patch presence and runtime settings are reported independently.

| Patch option | Purpose | Revert option |
|---|---|---|
| `--max-rank N` | Set the commander cap. | `--max-rank` |
| `--command-nodes N` | Set 1–100 Command nodes. Optionally set `--command-step` (1–20) and `--command-first-rank` (1–100). The final node must fall at rank 100 or earlier. | `--command-nodes` |
| `--munition-load` | Rebuild an existing save's munition list when it is shorter than the ship's new slot count. | `--munition-load` |
| `--skirmish-ships N` | Ships per skirmish / multiplayer fleet (1–99), overriding the level data's `maxShips` (stock 10). Written to `StreamingAssets/deadlock-fleet.txt`, read by the custom-module DLL. | `--skirmish-ships` alone |
| `--fleet-caps A,B` | Extra skirmish PvP / co-op fleet-point cap choices (default `32000,64000`; `none` for none). The largest is also the fleet save limit. Same file. | `--fleet-caps` alone |
| `--campaign-ships N` | Capital ships a campaign fleet takes into battle (1–99), overriding `FleetInfo.MaxShips` (stock 7). The single support slot is fixed by the game. Same file. | `--campaign-ships` alone |
| `--repair-bay-actions N` | Assign indexed shortcuts and stage matching keyboard/localization rows in `level3` and `resources.assets` (1–16). The custom-module DLL adds the matching launch-slot widgets. | `--repair-bay-shortcuts` |

```bash
python -m deadlock_tools dll patch --max-rank 20 --command-nodes 10
python -m deadlock_tools dll patch --repair-bay-actions 2 --levels /path/to/BSG_Data
python -m deadlock_tools dll check
python -m deadlock_tools dll revert --munition-load
python -m deadlock_tools dll revert --repair-bay-shortcuts --levels /path/to/BSG_Data
```

The legacy armour-regeneration (`--armour-factor`) and squadron-revive (`--revive-turns`) patches were removed
completely, including their check and revert. Use the custom armour repair and squadron replacement modules. To get rid
of the old patches, rebuild from an unpatched DLL. The editor's custom-module build always starts from
`work/.deadlock-tools/base/Assembly-CSharp.dll`, so that file must be a clean copy.

`dll revert` with no patch flags reverts all supported patches. The `dll armour`, `dll revive`, and `dll munition` subcommands also provide single-patch operations with `--check` and `--revert`. Repair shortcut changes also stage the relevant key mappings and descriptions. The tool checks for expected code patterns before patching.

### Building the DLL

`dllbuild` runs the build steps behind **Save ship**, **Save commander tree** and the copy commands. The editor and the
other tools call it for you; use it directly to try changed C# code. It writes only `OUTPUT` and never installs.

| Command | Effect |
|---|---|
| `dllbuild modules MANAGED INPUT OUTPUT` | Compile `dll_modules/` and merge every module into a copy of `INPUT`. `MANAGED` is the game's `Managed` folder. |
| `dllbuild stats MANAGED INPUT OUTPUT` | Merge the commander stat effects only. |
| `dllbuild levels MANAGED INPUT OUTPUT SOURCE_CS` | Merge the generated commander unlock-level code. |
| `dllbuild enum MANAGED INPUT OUTPUT [--squadron\|--munition] ID=NAME ...` | Add ship, squadron or munition types. |
| `dllbuild check` | Test the build tools. Needs no game files. |

## Bundle conversion

```bash
python -m deadlock_tools xor check colonialmercury
python -m deadlock_tools xor decrypt colonialmercury
python -m deadlock_tools xor encrypt work/.deadlock-tools/decrypted/colonialmercury.dec
```

`xor` also accepts a folder for recursive conversion. Conversion uses the configured work tree: decrypted scratch files go under `work/.deadlock-tools/decrypted/`, while encrypted bundles are written into `work/BSG_Data/StreamingAssets/`. Use `--key HEX` when you have a specific key to use. Decryption creates `.dec` files. Encryption drops the `.dec` suffix from the output name.


### DLL mechanics

Use `dll mechanics` to show the current mechanics settings. These options are read by the custom-module DLL at game startup.

| Option | Default | Effect |
|---|---|---|
| `--campaign-refit on\|off` | Off | Enables right-click refit on the ship names in the campaign fleet panel, for ships that have a refit pair. |
| `--refit-pair FROM TO` | Jupiter and Mercury to their Mk II | Lets ship FROM be refitted to ship TO. Ships are level-table names or type IDs. Replaces FROM's earlier target. Repeatable. |
| `--remove-refit-pair FROM` | | Removes ship FROM's refit. Repeatable. |
| `--clear-refit-pairs` / `--reset-refit-pairs` | | Starts from no pairs, or from the two Mk II pairs, before the options above apply. |
| `--list-refit-ships` | | Lists the ships that can be used in a pair. |
| `--campaign-refit-turns 0–99` | 2 | Campaign turns the refitting ship spends at the shipyard. Zero upgrades in place immediately. |
| `--drone-self-targeting on\|off` | On | Allows eligible Deploy Plating, Hull Repair Drone, and Armour Repair Drone users to target their own ship. |
| `--magazine-loadout-display on\|off` | On | Shows the selected ship's base Magazine Capacity multiplier in the munition picker. |
| `--performance-log on\|off` | Off | Writes battle timings to `deadlock-performance-<time>.csv` beside the game's `output_log.txt`. See [Battle performance map](game/performance.md#timing-harness). |
| `--replay-preloaded-rounds 1–10` | 2 (the game alone keeps 4) | Battle replay rounds kept in memory. Fewer use less memory in long, crowded battles; an unloaded round reloads from disk when rewatched. See [Battle performance map](game/performance.md#findings-from-a-20-ship-skirmish-2026-12-20). |
| `--magazine-bundle PATH` | | Reads an edited ship bundle and writes its munition picker preview. Save ship writes this file automatically. |

Example: `dll mechanics --campaign-refit on --refit-pair artemis minerva --refit-pair ranger janus`. The refit pair
options read the ship names from the level data (`--levels`, `--dll`). See [Campaign refit](game/campaign-refit.md).

Install the rebuilt custom-module DLL and its corresponding work-tree StreamingAssets changes together.

Edit these ship prefab fields with `weapons BUNDLE --prefab-fields`, for example
`--prefab-fields '{"ShipInfo.MaxCombatantStrength":200,"ShipInfo.AllowBoarding":true}'`.
`ShipInfo.MaxCombatantStrength` is a boarding defence strength pool before crew and flagship bonuses.


### Commander ability positions

`python -m deadlock_tools gui --commander-tree-rows rows.json` saves the Captain column's
visual row overrides using the configured game inputs and work folder. The JSON maps ability IDs
to 1-based rows. For example, `{"9": 4, "10": 8}` sets those two rows. The file replaces the
override mapping. Omit an ability or use `null` to keep automatic positioning. Unlock ranks and
branch assignments are read from the current work data. This is also available under
**Commanders → Ability effect values → Tree row**.


### Commander Cross-Training

`python -m deadlock_tools gui --commander-cross-training spec.json` adds one Captain ability and
assigns it to the specified branch. Example JSON:

```json
{"name":"Engineering Cross-Training","subsystem":3,"branch":0,"share":0.5,"unlockRank":5}
```

`subsystem` is the recipient and `branch` is where the ability is offered. Both use game subsystem IDs
0 CIC, 1 Navigation, 2 Fire Control, 3 Engineering, 4 Tech Bay, 5 Hangar, 6 Armoury.
`share` defaults to 0.5 and accepts 0–1. `unlockRank` defaults to 1. The editor offers the same
effects under **Commanders → Create a commander ability → Effect**.

### Commander Posture Discipline

Run `python -m deadlock_tools gui --commander-posture-discipline spec.json` to add a fleet-wide Captain ability. Example:

```json
{"name":"Posture Discipline","branch":0,"reduction":0.25,"unlockRank":1}
```

`branch` uses the subsystem IDs above. `reduction` accepts 0–1 and defaults to 0.25.
`unlockRank` defaults to 1. Repeat with different names to add stackable variants. The same
effect is available under **Commanders → Create a commander ability → Effect**.

### Commander skill tree

`python -m deadlock_tools commanders` views and edits the commander skill tree. It covers the branches, unlock ranks,
tree rows, prerequisites, exclusions, branch depth, the Captain choice mode and stackable tiers. It does the same as
the editor's **Commanders** tab. Each change is saved at once, as **Save commander tree** saves it: the level tables
and the commander DLL code go to the work folder, and the replaced files are backed up. See
[game/commanders.md](game/commanders.md) for how the game promotes officers.

| Command | Effect |
|---|---|
| `tree [BRANCH] [--json]` | List each branch's Captain abilities (or one branch: `0`–`6` or a name such as `FireControl`) with unlock rank, row and rules, then any check warnings. `--json` prints the state in the export format. |
| `set ABILITY [--rank N\|default] [--row N\|auto] [--requires IDS\|none] [--mode all\|any] [--excludes IDS\|none] [--min-picks N]` | Edit one ability, given by ID or a unique part of its name. `--requires`: abilities the officer must own first, all of them or (`--mode any`) any one. `--excludes`: abilities that block this one once owned. Exclusion works both ways. `--min-picks`: how many Captain abilities the officer must already own (branch depth). `0` or `none` clears a rule. |
| `add NAME --effect E --bonus B --branch BRANCH [--mode flat\|percentage] [--flagship] [--rank N] [--description T]` | Create a custom ability in a branch. Effects: `stat:ID` (a built-in ship-stat ability 3–20, flat or percentage, optionally flagship only), `tylium` (Tylium per turn), `jump` (extra campaign-map jumps, a whole number 1–10, see below), `cross:BRANCH` (Cross-Training share 0–1 for that subsystem) or `posture` (Posture Discipline 0–1). New text is written to `resources.assets`. |
| `choice ordered\|free` | `ordered` (game default): the promotion screen offers only the first open Captain ability in list order. `free`: it offers every ability whose rank and rules are met. Either/or picks need `free`. |
| `branch BRANCH ID[,ID...]` | Replace the Captain abilities a branch offers, in order. |
| `tiers ABILITY --count N [--bonus B,...] [--rank-step N] [--name STEM]` | Add tiers II…N of a custom-effect ability (stat modifier, Tylium per turn, Cross-Training, Posture Discipline). Each tier is a new ability with the same effect and requires the tier before it. Each goes right after the previous tier in every branch that offers the base ability. Their bonuses add up. `--bonus` gives one value per new tier (default: the base bonus). `--rank-step` sets the ranks between tiers. Built-in abilities cannot have tiers. Each effect, modifier and flagship setting has 10 custom slots. |
| `export FILE` / `import FILE` | Write or load the whole tree: `branches`, `unlockRanks`, `treeRows`, `rules`, `captainChoice`. |

**Jump range.** Some campaigns limit FTL range: the War Room only accepts a neighbouring sector as a jump
destination. A jump-range ability lets the officer's fleet reach sectors up to 1 + bonus jumps away. Several owned
jump-range abilities add up, to at most 10 extra. Campaigns without the limit are unaffected, and so is the
Tylium cost of a jump. The ability needs the commander DLL code, which Save commander tree builds.

Paths come from the configuration; `--levels`, `--dll`, `--bundles` and `--work` (before the subcommand) override them.

```bash
python -m deadlock_tools commanders tree FireControl
python -m deadlock_tools commanders choice free
python -m deadlock_tools commanders set 8 --requires 6,7 --mode any --min-picks 2
python -m deadlock_tools commanders set 7 --excludes 6
python -m deadlock_tools commanders add "Long Jump" --effect jump --bonus 1 --branch Navigation --rank 4
python -m deadlock_tools commanders tiers "Posture Discipline" --count 3 --bonus 0.1,0.05 --rank-step 2
```

Saving refuses unknown IDs, a rule on the ability itself, an ability that both requires and excludes another, and
prerequisite loops. The checks warn about things that save but may not play as intended:
- an ability unlocking after the last rank;
- a prerequisite the branch does not offer, or that unlocks later than the ability;
- branch depth beyond the branch size;
- an exclusion between two abilities in ordered mode, where the player never gets to choose.

Officers keep abilities they already own when the rules change. The rules apply to later promotions, Academy
respecs and AI promotions.

### Story missions

`python -m deadlock_tools missions` views and edits the story missions, like the editor's **Missions** tab. Changes go to the work folder with a backup of what they replace. It needs the game's complete `BSG_Data` as `levels`. See [game/custom-campaigns.md](game/custom-campaigns.md) for how missions are stored.

| Command | Effect |
|---|---|
| `list [TEXT] [--json]` | Every mission: number, title, scene, map location, rewards, campaigns. |
| `show MISSION [--json]` | One mission and its numbered enemy ships. `MISSION` is a number or a scene name. |
| `ships`, `locations` | Ship types that can be added, and places on the campaign map. |
| `set MISSION [--location PLACE] [--tylium N] [--rp N] [--min-rounds N]` | Location, rewards, and the earliest round in which the mission can be won. Ghost Fleet Offensive and Armistice pick locations in their scripts, so those can't be set. |
| `enemy MISSION ENEMY [--round N\|start\|script] [--veterancy V] [--difficulty D] [--position X,Y,Z]` | Change one enemy ship. `--difficulty` is the lowest difficulty that has the ship. Write `--position=X,Y,Z` when X is negative. `--round script` makes the ship wait for a script step that brings it in. |
| `add MISSION SHIP [--from SCENE:N]` | Add an enemy ship, with the options of `enemy`. It is a copy of a ship in some mission and brings that ship's loadout. Needs the `ui-assets` support, which the downloads include. |
| `remove MISSION ENEMY` | Remove an enemy ship. Refused for ships the mission's objectives or script use. |
| `copy MISSION SCENE [--title T]` | Add a copy as a new mission with its own scene file. The game offers it only once a campaign script uses it. |
| `dialogue MISSION [--json]` | The briefing and the conversations, with numbered lines, characters and recordings. |
| `line MISSION TALK LINE [--text T] [--character C] [--voice NAME\|keep\|none] [--before N] [--remove]` | Change a line. `TALK` is `briefing` or a conversation number; `LINE` is a number or `new`. A changed text loses its recording unless you add `--voice keep`. |
| `conversation MISSION TALK [--when opening\|round\|objective\|victory] [--value N] [--now yes\|no] [--remove]` | Change when a conversation plays. `TALK` `new` adds one, with `--name`, `--text` and `--character` for its first line. |
| `objectives MISSION [--json]` | The objectives and what each leads to. |
| `objective MISSION ID [options] [--remove]` | Change an objective. `ID` `new` adds one, with `--kind eliminate\|waypoints\|survive\|destroy`. |
| `script MISSION [--json]` | The numbered steps of the mission's script and what each leads to. |
| `steps [KIND]` | The kinds of step, or one kind's fields and outputs. |
| `step MISSION STEP [options] [--remove]` | Change a step. `STEP` `new` adds one, with `--kind`. |

Options of `objective`: `--text`, `--success ID|win|nothing`, `--failure ID|lose|nothing`, `--with ID|none`, `--round N`, `--rounds N`, `--deadline N`, `--zone RADIUS`, `--points "X,Z X,Z"`, `--target ENEMY...`, and `--shown`, `--countdown`, `--first-loss` with `yes` or `no`. Objectives can be changed in missions 1 to 26 and 28 and in copies of them; the others run a script. See [mission dialogue and objectives](game/mission-story.md).

Options of `step`: `--kind KIND` and `--after STEP[:OUTPUT]` for a new step, `--set FIELD=VALUE` (repeat for more), `--lead [OUTPUT=]STEP[:INPUT]|none`, `--note TEXT`, `--at X,Y`. Removing a step links what led to it to what came next. Numbers can shift after a removal, so run `script` again. See [mission scripts](game/mission-scripts.md).

A mission shared by two campaigns changes in both. A battle saved before the change keeps its ships. Don't use a copied mission in one of the game's own campaigns: its number is above 61, which would unlock every ship.

```bash
python -m deadlock_tools missions show 4
python -m deadlock_tools missions add 4 phobos --round 3 --position=1000,0,-1500
python -m deadlock_tools missions set 4 --location Scorpia --rp 600
python -m deadlock_tools missions copy 4 my_mission_1 --title "Ambush at Scorpia"
python -m deadlock_tools missions line my_mission_1 1 1 --text "They were waiting for us." --character Clothos
python -m deadlock_tools missions objective my_mission_1 new --kind survive --rounds 6 --text "Hold out for 6 rounds"
python -m deadlock_tools missions objective my_mission_1 0 --success 1
python -m deadlock_tools missions script 45
python -m deadlock_tools missions step 45 new --kind WaitForTicks --after 1 --set TicksToWait=240
```

### Campaigns of your own

`python -m deadlock_tools campaigns` makes campaigns from story missions, like the editor's **Campaigns** tab. They appear in the game's New Campaign menu below the originals, which can't be changed here. It needs the game's complete `BSG_Data` as `levels`.

| Command | Effect |
|---|---|
| `list`, `show CAMPAIGN [--json]` | Your campaigns; one campaign's missions, fleets, resources and rules. `CAMPAIGN` is a number or a title. |
| `missions`, `ships` | Missions a campaign can use, and ships a starting fleet can have. |
| `create TITLE --missions LIST [options]` | Make a campaign. `LIST` is numbers or scene names in playing order; `4:2` makes the game wait two rounds before it offers mission 4. |
| `set CAMPAIGN [options]` | Change it. Options you leave out keep their value. |
| `fleet CAMPAIGN NAME [--location PLACE] [--ships LIST] [--officer NAME[:SPECIALISATION[:XP]]]` | Add or change a starting fleet. The fleet `Daidalos` always exists and holds the Daidalos plus the ships you give it. |
| `removefleet CAMPAIGN NAME`, `delete CAMPAIGN` | Remove a fleet or the campaign. |

Options of `create` and `set`: `--description`, `--tylium`, `--rp`, and `--on RULE` / `--off RULE`. Rules: `cylonFleets`, `resourceMissions`, `jumpLimits`, `colonyIncome`, `recruitOfficers`; all start on. With `cylonFleets` off the Cylons have no fleets on the map, only the ones in missions.

To change who the player fights or where, copy a mission with `missions copy` and use the copy. After moving a mission to Marathon or Avalon, save the campaign again: those places are hidden until its script shows them. The intro and ending videos are those of the base campaign. Saves of a deleted campaign don't work with a later campaign that gets the same number.

```bash
python -m deadlock_tools campaigns create "Shadow of Scorpia" --missions 1,4:1,quorum_mission_1 --tylium 5000 --rp 900
python -m deadlock_tools campaigns fleet "Shadow of Scorpia" "Second Fleet" --location Picon --ships jupiter-battlestar,adamant --officer "Ada Vance:Fire:3000"
```

## Backups

`python -m deadlock_tools backups` undoes saves, like the editor's **Backups** tab. See [Backups](workflows.md#backups).

| Command | Effect |
|---|---|
| `list [--all] [--json]` | The saves that can be undone, newest first (the newest 20 without `--all`). |
| `show BACKUP [--later]` | What a restore would do. Changes nothing. |
| `restore BACKUP [--later]` | Put the files back as they were before that save. `--later` undoes every newer save too. |

`BACKUP` is a name from `list`, or a part of one that fits only one backup.

## Mod packages

```sh
python -m deadlock_tools mod export MyMod.deadlockmod --name "My Mod" --version 1.0
python -m deadlock_tools mod preview MyMod.deadlockmod
python -m deadlock_tools mod import MyMod.deadlockmod
```

Export packages the work tree's `BSG_Data` overlay with a versioned manifest and
SHA-256 checksums. Use `--baseline /path/to/clean/BSG_Data` when sharing from an
installation that already includes the mod. Otherwise, the configured source paths
provide the baseline. Export requires a new archive filename.

Preview marks each file for staging, merging, already present, or in conflict.
If either level version differs from the exact configured baseline only in editable
scalar ship stats, import can carry those edits into the other version in either order.
Distinct fields merge, identical values are accepted, and conflicts identify the
ship and field. Two unrelated structural changes, incompatible baselines, and
overlapping DLL replacements still require a compatible whole file. Import rechecks the preview
conditions and stages with backups. Pass `--fingerprint` to CLI import with the
value returned by preview to require the same archive and affected files. Packages are limited to 1024 files and 512 MiB
of game data.
