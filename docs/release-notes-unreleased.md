# Unreleased changes

## Backups

- New **Backups** tab, and a matching `backups` command, to undo saves. **Undo this save** puts the files of one save back as they were before it. **Undo this and newer** takes the whole work folder back to before that save. The editor shows what will change and asks first, and a restore can be undone the same way.
- Backups made by earlier versions can be restored too, if they keep the `BSG_Data/` folder layout.
- Copying a ship and saving a ship's own jamming penalties now keep the same kind of backup as every other save. The jamming file had none.

## Missions

- The Missions tab and the `missions` command can now edit the **dialogue**: the briefing, what each conversation says, who says it and when it plays. You can add conversations too. New lines have no voice recording and need subtitles. Not yet tried in the running game.
- They can also edit the **objectives** of missions 1 to 26 and 28, and of copies of them: texts, what winning or losing each one leads to, time limits and targets. You can add objectives of four kinds. The other missions run scripts. Not yet tried in the running game.
- The enemy fleet pages show DLC names as the game's menu does, such as Ghost Fleet.
