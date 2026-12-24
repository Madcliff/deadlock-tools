# Unreleased changes

## Missions

- New **Missions** tab, and a matching `missions` command, for the story missions of every campaign:
  - Add, remove and move enemy ships, and set their arrival round, veterancy and lowest difficulty. All 19 enemy ship types can be used in any mission.
  - Change the mission's place on the campaign map and its Tylium and RP rewards.
  - Copy a mission as a new one with its own scene, to change it without touching the original. Use the copy in a campaign of your own (below).

## Campaigns

- New **Campaigns** tab, and a matching `campaigns` command, to make campaigns of your own. They appear in the New Campaign menu next to the originals.
  - Choose the missions and their order, and how many rounds to wait before each.
  - Set the starting fleets, their ships and officers, the starting Tylium and RP, and five campaign rules.

## Campaign refit

- **Campaign refit** now works with your own ship pairs. Under DLL → Mechanics, **Refit pairs** sets which ship each ship can be refitted to; `dll mechanics --refit-pair FROM TO` does the same. The Jupiter and Mercury Mk II upgrades remain the default. The option is now called **Campaign ship refit**. Needs the rebuilt custom-module DLL; not yet tested in the game.
- Refitting a damaged ship to one with less hull or armour scales its damage down, so the refit cannot destroy it. Damage marks are removed by a refit.
