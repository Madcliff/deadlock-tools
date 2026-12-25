# Unreleased changes

## Missions

- New **Missions** tab, and a matching `missions` command, for the story missions of every campaign:
  - Add, remove and move enemy ships, and set their arrival round, veterancy and lowest difficulty. All 19 enemy ship types can be used in any mission.
  - Change the mission's place on the campaign map and its Tylium and RP rewards.
  - Change the dialogue: the briefing, what each conversation says, who says it and when it plays, and add conversations. New lines have no voice recording and need subtitles. Not played in the game yet.
  - Change the objectives of missions 1 to 26 and 28: texts, what winning or losing each one leads to, time limits and targets. Add objectives of four kinds. The other missions run scripts. Not played in the game yet.
  - Copy a mission as a new one with its own scene, to change it without touching the original. Use the copy in a campaign of your own (below).

## Campaigns

- New **Campaigns** tab, and a matching `campaigns` command, to make campaigns of your own. They appear in the New Campaign menu next to the originals.
  - Choose the missions and their order, and how many rounds to wait before each.
  - Set the starting fleets, their ships and officers, the starting Tylium and RP, and five campaign rules.

## Campaign refit

- **Campaign refit** now works with your own ship pairs. Under DLL → Mechanics, **Refit pairs** sets which ship each ship can be refitted to; `dll mechanics --refit-pair FROM TO` does the same. The Jupiter and Mercury Mk II upgrades remain the default. The option is now called **Campaign ship refit**. Needs the rebuilt custom-module DLL; not yet tested in the game.
- Refitting a damaged ship to one with less hull or armour scales its damage down, so the refit cannot destroy it. Damage marks are removed by a refit.

## Weapons

- **Trench layout for bow guns.** Ships tab → **Trench layout and mount reset** (`weapons --trench-layout fore`, with
  `--trench-gap`, `--trench-upper-rows`, `--trench-floor-rows`): lays the bow guns out in mirrored rows along the mouth
  trench of a Mercury-type bow, 4 game units apart at full size, and removes clones that do not fit. See
  [game/ship-scale.md](game/ship-scale.md#bow-guns-in-the-mouth-trench-mercury-mk2).
- **Reset weapon mounts to a donor bundle.** Same card (`weapons --reset-mounts DONOR`, with
  `--reset-mounts-selector`, `--reset-mounts-parts`, `--reset-mounts-keep-extra`): puts turrets back to how the donor,
  for example the vanilla ship, has them and removes the clones it lacks. Limit it to positions to keep weapon types.
- **Fixed:** saving a ship with changes to both module subsystems and crew bonuses from subsystem health in one go
  dropped the crew bonus changes. Both are now written.
