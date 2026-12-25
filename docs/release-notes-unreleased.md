# Unreleased changes

## Install to game

- New **Install to game** button on the Missions, Campaigns and Mods tabs, and a matching `install` command. It copies everything you saved into the game, so you no longer copy files by hand.
- **Undo last install** puts the replaced files back and removes the new ones.
- It won't install while the game is running, and puts the game back if a copy fails.
- New **Game folder** setting, for when the editor reads its originals from somewhere else.

## Backups

- New **Backups** tab, and a matching `backups` command, to undo saves. **Undo this save** puts the files of one save back as they were before it. **Undo this and newer** takes the whole work folder back to before that save. The editor shows what will change and asks first, and a restore can be undone the same way.
- Backups made by earlier versions can be restored too, if they keep the `BSG_Data/` folder layout.
- Copying a ship and saving a ship's own jamming penalties now keep the same kind of backup as every other save. The jamming file had none.

## Enemy fleets

- **New enemy fleets.** Game balance → Enemy fleets can now create fleets: name one and choose **Copy chosen fleet** or
  **New fleet**, pick its ships, then add it to a campaign fleet set or tick survival or skirmish. Fleets you created can be
  removed again. Command line: `shipdb newenemyfleet` and `removeenemyfleet`. Not yet tried in the running game.
- Every fleet's skirmish name ending and its type (used by second-campaign resource missions) can be changed.
