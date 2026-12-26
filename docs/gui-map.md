# GUI functionality map

Where every feature of the browser editor (`python -m deadlock_tools gui`) lives, which server endpoint it calls, and
which command-line tool does the work. Each tab owns one subject, and each tab has **one** button that writes its
subject. Read-only actions (inspect, compare, check) never write.

The header holds the tab bar and **Start from the originals**. That checkbox makes reads and writes start from the
configured source files instead of the work-tree copies, on every tab that edits level data. A save made with it ticked
leaves out earlier work-tree edits in the files it writes, so the box is unticked after every successful save. **Save ship** and
**Discard changes** appear in the header only on the Ships tab.

## Ships

One page per ship that combines the level ship record and the ship bundle (prefab). **Save ship** writes everything
that changed in one go:

| Change | Written by | Endpoint → tool |
|---|---|---|
| Level record fields, research entries, veterancy | level files in `work/BSG_Data/` | `/api/apply` (in-process `shipdb` writer) |
| Bundle prefab fields (hull, armour, subsystems, ability settings) | `work/BSG_Data/StreamingAssets/<bundle>` | `/api/bundle/run` → `weapons --prefab-fields` |
| Bundle options (slots, systems, custom modules, abilities, output) | same bundle | `/api/bundle/run` → `weapons --<option>` |
| Weapon layout (Weapon layout view) | same bundle | `/api/bundle/run` → `weapons --mount-layout` |
| Launch bays, munition launchers, slot removals (Weapon layout view) | same bundle; level slot counts as level edits | `/api/bundle/run` → `weapons --bay-layout` |
| Custom-module DLL, repair-shortcut assets | `work/BSG_Data/Managed/`, `level3`, `resources.assets` | `/api/editor/update` → `dll patch` + `dllbuild modules` / `levels` / `enum` |
| Campaign fleet icon card: icon table, *Use the icon of*, *Create missing entries*, battle bundle name | `level5`, `level85` (FleetModelFactory); ProjectionFactory scenes with that table | read: `/api/fleeticons?factory=` (same data as `shipdb fleeticons --factory F --json`); save: `/api/tools/run fleeticon` → `shipdb fleeticon SHIP SOURCE --factory F [--add-missing] [--bundle-name B]` |

The bundle is written once per save. Prerequisites such as turnaround-repair shortcuts are checked first. Under
**Saving the bundle**, *Save over the opened bundle file* writes over the source file after copying it to the backups folder.
Without it, the save goes into the work tree. **Save ship** writes the bundle, the level data and the fleet icon
first and builds the DLL last, so a failed DLL/UI update does not hold back the other changes. The next **Save ship** retries
it against the saved bundle. Level edits are staged and verified across every affected file before they are
promoted to the work tree. If level validation fails, the editor keeps those edits pending with the error visible.
**Discard changes** throws away pending level, bundle and layout edits.

The **Campaign fleet icon** card shows, per level file, which prefab this ship's entry points at (its model name when
the shared asset file is in the levels folder, else file/path ids) and which ships share it. Each control maps to
one `shipdb fleeticon` flag: *Icon table* → `--factory` (FleetModelFactory, ProjectionFactory or all), *Use the icon of*
→ `SOURCE`, *Create missing entries* → `--add-missing` (ticked by default when the ship has no entry), *Battle bundle
name* → `--bundle-name`. The pick is a pending change; **Save ship** runs it after any level edits, from the work-tree
copies. See [game/fleet-icons.md](game/fleet-icons.md).
To add turnaround repair bays, set **Total turnaround repair bays** under **Installed Abilities → Turnaround Repair Bay**.
The editor creates the paired modules and actions for **Fighters → Repair Bay**.
Use **Group existing bays under Fighters → Repair Bay** and save to move the existing bays with their current total.

| Area | Controls | Endpoint → tool |
|---|---|---|
| Sidebar | Search, **Load bundle…**, **Copy and add a ship…**, **Ship database tools** (opens Database → Ships) | `/api/ships`, `/api/bundle/import`, `/api/ships/clone` |
| Bundle file | path, **Load bundle…**, configured-bundle list, **Compare with bundle…**, **Choose ship folder…**, **Browse folders…**, **Inspect current bundle** | `/api/bundle/import`, `/api/bundle/stats`, `/api/bundle/run` (inspect only) → `weapons --inspect` |
| Decrypt / encrypt | Decrypt, Encrypt, Check, key override | `/api/xor` → `xor` |
| **Level data ↔ bundle** | every value both files hold, side by side, with ✓/✗, per-row **Use level** / **Use bundle**, and *make all match* buttons; *Keep hull & armour linked while editing* | none (stages edits for Save ship); see [game/bundle-level-agreement.md](game/bundle-level-agreement.md) |
| Field groups | level fields; bundle hull & armour and subsystems inside *Hull & armour*; bundle slot controls inside *Carrier & munition slots* | staged for Save ship |
| Bundle option cards | Ship systems, Custom ship modules (including Armour Repair Drones), and Abilities (including Jamming battery settings, Hull Repair Drones, and RSpam AI ship priorities), Weapons, Output | staged for Save ship |
| Custom module status | **Installed** modules have settings under **Abilities → Installed abilities**. Select **Available to add** modules in **Custom ship modules** to queue them for the next save. | staged for Save ship |
| Directional Missile Screen | Add under **Custom ship modules**. Set width, height, offset, capacity, duration, and munition ID under **Abilities → Installed abilities**. | Save ship → `weapons --custom-missile-screen` / `--prefab-fields` |
| Vortex Crush | Add under **Custom ship modules → Custom vortex crush**. Under **Abilities → Installed abilities → Vortex Crush**, edit targeting, pull, collapse damage, **Hull damage from armour overflow (%)**, cooldown and **Friendly fire**. | staged for Save ship |
| Drone Resupply | Under **Installed Abilities → Custom drone resupply**, set the Deploy Plating, Hull Repair Drone, and Armour Repair Drone rates together. Use the two repair-drone switches to enable each bank. | staged for Save ship |
| Trench layout and mount reset | **Trench layout** (selector), gap, upper rows, floor rows; **Reset mounts** (donor bundle), selector, parts, keep extra. Both run at Save ship after the Weapons card and the Weapon layout view edits: reset first, then the trench layout | staged for Save ship → `weapons --reset-mounts … --trench-layout …` (`trench.reset_mounts`, `trench.trench_layout`) |
| Flak field | top and side diagram of the zone(s) against the hull (largest hull mesh's bounds, ship scale applied) with drag handles for distance, length and radius; one input per FlakField field with help text; per-turn damage readout at full and 0 Armory health; zone size; Armory FlakDamageRange; stock ships table | `/api/bundle/stats` (read, `flak`); staged for Save ship → `weapons --flak FIELD=VALUE …` |
| Module subsystems | one row per link: ability stat, driving subsystem, % at 0 and at full health; per-stat total and stock behavior; **Add subsystem**, **Remove** | `/api/bundle/stats` (read); staged for Save ship → `weapons --module-subsystem … / --clear-module-subsystems` |
| Crew bonuses from subsystem health | one row per modifier: crew stat, source subsystem, bonus at 0 and at full health, effect note; **Add modifier**, **Remove** | `/api/bundle/stats` (read, with the stat catalog); staged for Save ship → `weapons --subsystem-modifier … / --clear-subsystem-modifiers` |
| Research, veterancy, advantages | per-ship research rows and veterancy ranks | staged for Save ship |
| Ship localisation | opens the Localisation tab filtered to the ship | |
| Weapon layout view | **Edit** layer (Turrets / Launch bays / Munition launchers), projection, drag the selected layer's objects, **Reload** | `/api/bundle/layout` (read, includes `bays.read_layout`); staged for Save ship |
| — Turrets | add/clone/reset turrets, weapon, quadrant, angles, mesh scale | `weapons --mount-layout` |
| — Change all … to … in … | swap every turret of one weapon type (with counts) to another, in all quadrants or one | staged as layout edits → `weapons --mount-layout`; CLI equivalent `weapons --swap-weapon` |
| — Launch bays | name, slot, can launch / can dock, dock range, local position and quaternion rotation, squadron types, and editable launch path points with add/remove controls | `weapons --bay-layout` (`bays`) |
| — Munition launchers | position, launch points (add/remove), **Remove launcher** (the last one stays while the ship has munition slots) | `weapons --bay-layout` (`launchers`, `removeLaunchers`) |
| — Realign launch bays | lays the cloned bays out as mirrored pairs in slot order and renames them (staged; review, then Save ship) | `/api/bays/realign` → `bays.realign_spec`; saved as `weapons --bay-layout` |
| — Squadron slots / Munition slots tables | **Remove slot** / **Remove** per row (toggle back with **Keep**); lowers FighterSlots / UtilityFighterSlots / MunitionSlots as level edits | `weapons --bay-layout` (`removeSlots`, `removeMunitions`) |

## DLL

Patches that are not tied to one ship or to the commander tree.

| Control | Endpoint → tool |
|---|---|
| Current DLL (built-in patch inventory and configurable patch status) | `/api/dll/check` → `dll check` |
| Repair action shortcuts, Munition load fix, Start from the original DLL → **Patch DLL** | `/api/dll/patch` → `dll patch --repair-bay-actions/--munition-load [--fresh]`; the repair shortcuts also write `level3` and `resources.assets` (key assignments) to the work tree, starting from its copies |
| Fleet limits: ships per skirmish fleet, extra fleet caps, capital ships per campaign fleet → **Save fleet limits** / **Reset to defaults** | `/api/dll/skirmish`, `/api/dll/skirmish/save` → `deadlock-fleet.txt` (same as `dll patch/revert --skirmish-ships --fleet-caps --campaign-ships`) |
| **Revert ticked patches** (munition load, repair shortcuts) | `/api/dll/revert` → `dll revert --munition-load/--repair-bay-shortcuts`; reverting the shortcuts also updates `level3` and `resources.assets` |

Commander rank and node patches are on the Commanders tab. The custom-module and commander DLL code is rebuilt
automatically by Save ship and by Save commander tree.

## Commanders

Everything about commanders: level tables and the DLL limits that must match them.

| Card | Controls | Endpoint → tool |
|---|---|---|
| Ranks & command tree | level rank count vs DLL cap and node status (warns on mismatch); ranks to add, XP growth, fleet-size trait every rank; max rank (follows the rank count), command nodes, step, first rank → **Save ranks & command tree**; **Restore DLL defaults** | `/api/tools/run setcommanders` → `shipdb setcommanders`, then `/api/dll/patch` → `dll patch --max-rank --command-nodes …`; `/api/dll/revert` → `dll revert --max-rank --command-nodes` |
| Rank, XP and leadership table | expands to the read-only listing | `/api/tools/run commanders` → `shipdb commanders` |
| Skill tree rules | **Captain choice** (in list order = game default, or free choice); **Checks** list (live, via `/api/commanders/check`); **Export tree JSON** / **Import tree JSON** (same format as `commanders export/import`) | staged for Save commander tree; `commanders choice`, `commanders tree`, `commanders export/import` |
| Create a commander ability | ship stat, **Tylium per turn**, **Jump range (campaign map)**, **Cross-Training** for any subsystem, or **Posture Discipline**, bonus, branch, text | staged for Save commander tree; `commanders add` |
| Tree preview + subsystem choices | add/remove/reorder choices; **Reset lists: each subsystem’s own three skills**; **Restore the game’s original lists**; **Restore loaded tree mapping** | the two reset buttons write immediately: `/api/tools/run fixspecs` → `shipdb fixspecs [--revert-specs]` |
| Ability effect values | bonus, unlock rank, Captain tree row, display style, flagship, localisation IDs | staged for Save commander tree; `commanders set --rank --row` |
| Ability → **Tree rules** | Requires (multi-select), Requires mode (all / any one), Excludes (multi-select), After this many Captain picks | staged for Save commander tree; `commanders set --requires --mode --excludes --min-picks` |
| Ability → **Stackable tiers** (custom abilities) | total tiers, bonus of each new tier, ranks between tiers → **Add tiers** | `/api/commanders/tiers` (plan only, staged); `commanders tiers` |
| Tree preview | rank, row and rules on each node; arrows to prerequisites, dashed lines between exclusive abilities | `commanders tree` |
| Subsystem choices | the branch lists | staged for Save commander tree; `commanders branch` |
| **Save commander tree** | writes tables, new abilities, localisation, and the unlock-rank, tree-row and tree-rule DLL code | `/api/commanders/save`; every `commanders` edit saves the same way |

The Command column accepts up to 100 nodes. The editor checks that the first rank plus the spacing across all nodes stays within rank 100 before extending any level tables.

Commander rank extension reports the first rank that exceeds the XP limit. A growth factor of 1 keeps the promotion cost approximately constant, with the normal rounding to the nearest 50 XP.

## Squadrons

| View | Save button | Endpoint |
|---|---|---|
| Squadron prefabs (fighter count, hull pool, loss thresholds, …) | Save squadron changes | `/api/squadrons`, `/api/squadrons/save` |
| — Abilities card: one collapsible box per ability (Remove / Keep in its header) with its settings (chaff supply, ranges, chances …), **Remove** / **Keep** per ability, **Add ability** (ability + donor squadron; Stealth: battery, cooldown, active at battle start) | Save squadron changes | `/api/squadrons/save` (`abilities`) → `shipdb setsquadronability` |
| — Munitions (in the Abilities card): add (own faction only), move up, remove | Save squadron changes | `/api/squadrons/save` (`munitions`) → `shipdb setsquadronmunitions` |
| — Research card: per campaign researchable, cost, mission, label, unlocked at start | Save squadron changes | `/api/squadrons/save` (`research`) → `shipdb setsquadronresearch` |
| — Launch bays card: launch from the same bays as (squadron), **Add to launch bays** (immediate) | writes carrier bundles | `/api/squadrons/bays` → `shipdb setsquadronbays` |
| **Copy and add a squadron type…** (donor prefab, prefab name, table name, info-panel name, blueprint heading/description, copy the donor's research) | Create squadron type (immediate) | `/api/squadrons/create` → `shipdb addsquadron` |
| Carrier allocations (which squadrons each carrier may field) | Save allocations | `/api/allocations`, `/api/allocations/save` |
| Jamming effects (global speed / evasion / accuracy penalty; per squadron type or ship overrides) | Save jamming effects | `/api/jamming`, `/api/jamming/save` → `shipdb setjamming` |

## Game balance

| View | Controls | Endpoint → tool |
|---|---|---|
| Enemy fleets | campaign, use and text filters; per fleet: ships (add, copy, remove), squadrons and munitions per slot, survival wave and flags, skirmish and skirmish name, fleet type, DLC, **Add to campaign fleet set…** | `/api/fleets`, `/api/fleets/save` → `shipdb enemyfleets`, `setenemyfleet` |
| — Name of a new fleet, **Copy chosen fleet**, **New fleet** | staged | `/api/fleets/save` (`new`) → `shipdb newenemyfleet` |
| — **Remove fleet** (only on fleets you created) | staged | `/api/fleets/save` (`remove`) → `shipdb removeenemyfleet` |
| — Replace … with …, one in every N | staged for the listed fleets | `/api/fleets/save` → `shipdb swapenemyship` |
| — Campaign fleet sets | name, story mission, fleet points, fleets; **Add fleet set** | `/api/fleets/save` → `shipdb setenemyset` |
| — Fleets by difficulty | point multiplier, additional fleets, cap, no cap | `/api/fleets/save` → `shipdb setenemydifficulty` |
| Campaign balance | colony tylium, starting alliance, alliance changes, repair costs, automatic repairs, officers, emergency jump, trade-ins → **Save campaign balance** | `/api/balance`, `/api/balance/save` (`page: campaign`) → `shipdb setcampaignbalance` |
| Battle rules | FTL cooldown, boarding penalties, missile order delay, survival repair costs, tactical jump distance → **Save battle rules** | the same with `page: battle` → `shipdb setbattlerules` |

**Save enemy fleets** writes all staged fleet, set and difficulty changes. `--json` on the CLI lists what the pages show.

## Missions

| Control | Button | Endpoint → tool |
|---|---|---|
| Mission list with campaign and text filters | – | `/api/missions` → `missions list` |
| Map location, Tylium reward, RP reward | Save mission | `/api/missions/save` → `missions set` |
| Enemy ships: arrival round, veterancy, lowest difficulty, position (fields, or drag on the map) | Save mission | `/api/missions/save` → `missions enemy` |
| **Add enemy ship** (19 ship types), **Remove** | Save mission | `/api/missions/save` → `missions add`, `missions remove` |
| Objectives card: earliest round to win | Save mission | `/api/missions/save` → `missions set --min-rounds` |
| — text, on success, on failure, starts together, rounds, deadline, start round, zone, waypoints, targets, shown, rounds left, first loss; **Add objective** (4 kinds), **Remove** | Save mission | `/api/missions/save` → `missions objective` |
| Enemy ship **by script** (missions with a script) | Save mission | `/api/missions/save` → `missions enemy --round script` |
| Script card (missions with a script): map of the steps; a step's fields, note, place and what it leads to; **Add new step here**, **Do new step as well**, **Add on its own**, **Remove step** | Save mission | `/api/missions/save` → `missions step` |
| Dialogue card: briefing and conversation lines: character, recording, text, order (↑ ↓), **Add line**, **Remove** | Save mission | `/api/missions/save` → `missions line` |
| — when a conversation plays, play at once; **Add conversation**, **Remove conversation** | Save mission | `/api/missions/save` → `missions conversation` |
| Copy this mission (scene name, title) | **Copy mission** (immediate) | `/api/missions/copy` → `missions copy` |

`missions ships` and `missions locations` list what the two selection boxes offer. `missions dialogue`, `missions objectives` and `missions script` show what the cards show, and `missions steps` lists the kinds of step. On the command line, move a line by removing it and adding it with `--before`.

## Campaigns

| Control | Button | Endpoint → tool |
|---|---|---|
| Your campaigns, one opened in the form | **New campaign** | `/api/campaigns` → `campaigns list`, `campaigns show` |
| Title, description, starting Tylium and RP | Create campaign / Save campaign | `/api/campaigns/save` → `campaigns create`, `campaigns set` |
| Missions: add, order (↑ ↓), wait in rounds, remove | the same | `/api/campaigns/save` → `--missions` |
| Starting fleets: name, place, ships and ship names, officer (name, fleet skill, XP); **Add fleet**, **Remove fleet** | the same | `/api/campaigns/save` → `campaigns fleet`, `campaigns removefleet` |
| Rules (five checkboxes) | the same | `/api/campaigns/save` → `--on`, `--off` |
| – | **Delete campaign** (asks first) | `/api/campaigns/delete` → `campaigns delete` |

The selection boxes offer what `campaigns missions` and `campaigns ships` list.

## Database

The remaining `shipdb` table commands, grouped by subject: Ships (list, inspect, veterancy, XP per rank, copy
veterancy), Munitions, Research (list, bulk add), Fleet limits (campaign fleet limits; skirmish fleet size: Show / Change skirmish fleet size → `shipdb skirmishinfo` / `setskirmishinfo`), Fleet map icons, and Squadrons (bulk hull factor). Write
forms show current values first and have one **Run and save** button. A save backs up the work files it replaces. Endpoint: `/api/tools`, `/api/tools/run` →
`shipdb <command>`. The commander commands (`commanders`, `setcommanders`, `fixspecs`) are on the Commanders tab.

## Localisation

Search, edit and add strings in `resources.assets`: **Load file**, **Add string**, **Save string**. Endpoint:
`/api/localisation`.

## Armaments

Weapon and munition definitions in the level data: edit, clone, **Save weapon** / **Save munition** / **Save clone**. Munitions: **Combat** section (damage, blast, irradiation, speed, range, accuracy, turn rate; **Save combat stats** → `/api/munitions/combat/save` → `shipdb setmunitionstats`), **Copy as a new munition…** (name, displayed name, blueprint heading/description, researchable like the donor) → `/api/munitions/create` → `shipdb addmunition`.
Endpoint: `/api/armaments`.

## Backups

The saves that can be undone, newest first. Endpoint: `/api/backups` → `backups list`.

- **Undo this save**: `/api/backups/preview`, then `/api/backups/restore` → `backups show`, `backups restore`.
- **Undo this and newer**: the same with `later` → `backups restore --later`.

A question lists the files put back and removed, and the newer saves undone with it, before anything changes.

## Settings

Level-data folder, ship-bundle folder, DLL file, work folder, backups folder and game folder: **Save and load**. Endpoint: `/api/config`. Saved in
`deadlock.json`.

**Application** card:

- **Add to application menu** (Linux only): `/api/launcher/install` → `gui --install-launcher` (`launcher.install`).
- **Quit editor**: `/api/quit`; the same as Ctrl+C in the terminal.

`gui --reuse` is what the menu entry runs. It opens the editor already running from the same build, found through
`/api/instance`, and otherwise starts one.

## CLI features with no GUI control

None. When you add a CLI option, add its control to the tab that owns its subject (table above) and update this map.

## Automatic, no control needed

- **ShipType enum members** (`ship_types.py`): every DLL rebuild (Save ship's custom-module update, DLL tab patches started
  from the original) puts back the enum members that copied ships need. Without them, adding such a ship to a fleet throws
  `KeyNotFoundException`.

## Library code not yet reachable from the CLI or the GUI

None. `trench.check` and `trench.draw_comparison` are helpers: `--trench-layout` runs the check on every layout, and the
comparison picture needs Pillow, which is not a dependency.


### DLL mechanics

| Control | Endpoint | CLI |
|---|---|---|
| DLL → Mechanics | `POST /api/dll/mechanics` and `POST /api/dll/mechanics/save` | `dll mechanics --campaign-refit on --campaign-refit-turns 2 --refit-pair FROM TO --remove-refit-pair FROM --drone-self-targeting on --magazine-loadout-display on --performance-log on --replay-preloaded-rounds 2` |
| Installed Abilities → Custom magazine capacity | Save ship stages the loadout preview alongside the DLL | `dll mechanics --magazine-bundle SHIP_BUNDLE` |

Enable **Campaign ship refit** on the DLL page and set the **Refit pairs** (**Add refit pair**, **Remove**, and a ship list on each side; the lists are `--list-refit-ships`, and Save mechanics stores the whole list). Then right-click the **ship name** of a ship with a pair in the campaign fleet panel. Set **Refit downtime in campaign turns** from 0 to 99. Timed refits appear in the construction queue and return through the shipyard. Save the campaign as usual.

**Ship prefab stats** exposes base Marine strength, Allow boarding, Can repair, DRADIS range,
maximum turn rate and munition cooldown when those fields are present on the selected ship.
Advanced prefab fields and subsystem panels expose the other supported serialized settings.

## Install to game

A card on the Missions, Campaigns and Mods tabs.

| Control | Endpoint and CLI |
|---|---|
| Game folder, files to install, last install | `/api/install` → `install --check` |
| **Install to game** (asks first) | `/api/install/run` → `install` |
| **Undo last install** (asks first) | `/api/install/undo` → `install --undo` |

## Mods

| Control | Endpoint and CLI |
|---|---|
| Export package | `/api/mods/export` → `mod export` |
| Preview changes | `/api/mods/preview` → `mod preview`. Stage requires a fresh preview if the archive or any affected source or work file changes. |
| Stage package | `/api/mods/import` → `mod import` |

Use a clean **Baseline BSG_Data** folder when exporting from an already-modified
installation for recipients starting from a clean game. The preview merges compatible scalar ship stats from a shared baseline in either import order and names conflicting fields. Import backs up replaced staged files and leaves the installed game alone.
