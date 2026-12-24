# 0.8.0

## Downloads

- **Windows**: `DeadlockTools-Windows-x64.zip`. Extract it and double-click `DeadlockTools.exe`.
- **Linux**: `DeadlockTools-Linux-x64.tar.gz`, new in this release. Extract it and run `DeadlockTools/DeadlockTools`. It has its own Python, so nothing needs installing to start the editor.
- `deadlock.pyz` is the combined editor for systems with Python. It is now built on Linux. Its bundled UI libraries used to be the Windows ones, so UI layout edits failed on Linux; they now need Python 3.12 on 64-bit Linux.
- Rebuilding the custom-module DLL still needs bash and Mono, which neither download includes.

## Game balance

- New **Game balance** tab with three pages, each with matching `shipdb` commands:
  - **Enemy fleets**: change the ships, squadrons and munitions computer fleets bring in campaign battles, skirmish and survival. Ships you added can now appear on the enemy side, one fleet at a time or by replacing a ship type across many fleets. Campaign fleet sets and the fleet counts per difficulty are editable too.
  - **Campaign balance**: colony tylium income, alliance gains and losses, repair costs, chance of a new officer, emergency jump cost and ship trade-ins.
  - **Battle rules**: FTL cooldown by difficulty, boarding penalties, delay between a ship's two missile orders, survival repair costs and the tactical jump distance.

## Commanders

- Commander skill tree:
  - Captain abilities can have prerequisites (all of them, or any one), either/or exclusions and a branch-depth rule (it needs this many Captain abilities first).
  - **Free choice** lets officers pick any ability whose rank and rules are met. The game normally offers only the first open ability in list order.
  - Custom abilities can get stackable tiers (II, III …), each requiring the one before.
  - The Commanders tab draws prerequisite arrows, lists problems as you edit, and exports and imports the whole tree as JSON.
  - The new `commanders` command does the same from the command line.
  - The rules apply to promotions, Academy respecs and AI promotions. Officers keep abilities they already own.
- New commander effect, **Jump range**: on campaign maps that limit FTL range, the officer's fleet can jump up to 1 + N sectors instead of only to a neighbouring one. Create it on the Commanders tab or with `commanders add NAME --effect jump --bonus N --branch BRANCH`. The new `commanders add` command creates any custom ability type from the command line.

## Custom modules

- Added a Directional Missile Screen ship ability with selectable facing, finite interception capacity, and configurable dimensions, duration, and munition filter.
- New **Log battle timings** option (DLL → Mechanics, or `dll mechanics --performance-log on`). The game writes a CSV per battle with frame times, peak missiles and the time spent on missiles, point defence, flak, turrets and ships, one row per phase and round. It also splits the battle tick into its parts (orders, running executors, late executors, tick event, end of tick) and records process memory, the engine and Mono heap reserves, and the number of loaded GameObjects and ships. Off by default; needs the rebuilt custom-module DLL.
- New **Replay rounds kept in memory** option (DLL → Mechanics, or `dll mechanics --replay-preloaded-rounds N`, 1–10, default 2; the game alone keeps 4). Fewer rounds lower memory use in long battles with many fighters. Rewatching an older round loads it from disk. Needs the rebuilt custom-module DLL.
- Custom abilities now keep their state in mid-battle saves: cooldowns, queued orders, active missile screens and remaining armour repair drones. Fighters hit by an EMP before a save no longer stay stunned or jammed after loading it. Needs the rebuilt custom-module DLL; not yet tested in the game.

## Editor and command line

- Ships tab: new **Campaign fleet icon** card. It shows which campaign-map fleet model the ship uses and which ships share it, and lets you give it another ship's model (for example the Jupiter Mk II's model for a Mercury MK II copy, which inherits the Mercury's generic Cylon Fleet model). Save ship writes it, like `shipdb fleeticon`.
- `shipdb fleeticons` now names each model when the shared asset file is beside the level files, and `--json` prints the tables as JSON. The Database tab's fleet icon forms gained JSON output, *create missing entries* (`--add-missing`) and the battle bundle name (`--bundle-name`).
- Linux: start the editor with a click. **Settings → Add to application menu** (or `gui --install-launcher`) adds Deadlock Tools to the application menu; it opens in your browser, and clicking again reopens the running editor.
- Settings tab: new **Quit editor** button.

## Fixes

- `shipdb fleeticon --add-missing` without `--bundle-name` no longer fails on ships that already have a `ShipFactory` row whose bundle name differs from the default.
- **Save ship** no longer leaves ship stats unsaved when the custom-module DLL build fails. The bundle, stats and fleet icon are saved first, and pressing Save ship again retries only the DLL. A missing Mono or bash is now named in the message.
- **start from the originals** is unticked after each successful save. It used to stay ticked, so the next save dropped the edits saved before it.
- A DLL/UI update that fails partway now restores the previous work files. It used to delete the work-tree DLL.
- The DLL tab's repair action shortcuts, and reverting them, now write the matching key assignments (`level3`, `resources.assets`) to the work folder. These saves also make a backup.
- Saving a ship with fewer repair bays no longer removes repair shortcut keys that another ship needs. Use **Revert ticked patches** on the DLL tab to remove them.
- `shipdb setsquadron` and **Change squadron hull** on the Database tab now also update the fighter count and hull in the level files' `SquadronDataTable`, as the Squadrons tab does.
- Database tab edits now back up the work files they replace, and restore them if the save fails partway.
- A damaged `commander_ability_levels.json` is now reported. It used to be read as empty, which could lose the saved unlock ranks and tree rules.
- Emptying a number field and pressing **Save ship** now names the field, and nothing is saved. Tool messages now show where files really are.
