# Unreleased changes

## Nothing else to install

- **Custom ship modules now build with only the download.** The Linux and Windows downloads and `deadlock.pyz` include the
  C# compiler and everything else the build needs. You no longer need bash, Mono or Mono.Cecil.
- **Windows can now build custom ship modules, commander abilities and copied ships, squadrons and munitions.** Before,
  these saves failed there.
- The Linux download is about 8 MB larger. It needs glibc 2.29 or newer; the 2.28 stated before was too low for some
  UI edits.

## Install to game

- New **Install to game** button on the Missions, Campaigns and Mods tabs, and a matching `install` command. It copies everything you saved into the game, so you no longer copy files by hand.
- **Undo last install** puts the replaced files back and removes the new ones.
- It won't install while the game is running, and puts the game back if a copy fails.
- New **Game folder** setting, for when the editor reads its originals from somewhere else.

## Backups

- New **Backups** tab, and a matching `backups` command, to undo saves. **Undo this save** puts the files of one save back as they were before it. **Undo this and newer** takes the whole work folder back to before that save. The editor shows what will change and asks first, and a restore can be undone the same way.
- Backups made by earlier versions can be restored too, if they keep the `BSG_Data/` folder layout.
- Copying a ship and saving a ship's own jamming penalties now keep the same kind of backup as every other save. The jamming file had none.

## Missions

- The Missions tab and the `missions` command can now edit the **dialogue**: the briefing, what each conversation says, who says it and when it plays. You can add conversations too. New lines have no voice recording and need subtitles. Not yet tried in the running game.
- They can also edit the **objectives** of missions 1 to 26 and 28, and of copies of them: texts, what winning or losing each one leads to, time limits and targets. You can add objectives of four kinds. The other missions run scripts. Not yet tried in the running game.
- The other 34 missions, and copies of them, now show their **script** as a map of steps. You can change steps, add 41 kinds of trigger, wait and action, link them differently and remove them. Enemy ships can wait until the script brings them in. Saves that could freeze the game or make the mission impossible to win are refused. Command line: `missions script`, `steps` and `step`. Not yet tried in the running game.
- The enemy fleet pages show DLC names as the game's menu does, such as Ghost Fleet.

## Enemy fleets

- **New enemy fleets.** Game balance → Enemy fleets can now create fleets: name one and choose **Copy chosen fleet** or
  **New fleet**, pick its ships, then add it to a campaign fleet set or tick survival or skirmish. Fleets you created can be
  removed again. Command line: `shipdb newenemyfleet` and `removeenemyfleet`. Not yet tried in the running game.
- Every fleet's skirmish name ending and its type (used by second-campaign resource missions) can be changed.
