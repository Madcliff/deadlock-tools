# Mission dialogue and objectives

What a story mission's dialogue and objectives look like in the game's data, and what the editor does with them. The code is `deadlock_tools/mission_story.py`. Read from the game's code and from all 61 missions. **Edited dialogue and objectives have not been played in the game yet.**

Both are in the `Scenario` component of the mission's scene, after the ships ([custom-campaigns.md](custom-campaigns.md)). The field `useLegacyObjectiveSystem` decides who runs the objectives:

| Missions | Objectives | Can be edited |
|---|---|---|
| 1 to 26, and 28 | `MissionObjectives`, a list | Yes |
| The other 34 | A script: a FlowCanvas graph, JSON in the scene | Yes, as steps: [mission-scripts.md](mission-scripts.md) |

Dialogue is the same list in all 61.

## Conversations

A `Conversation` has a name, a trigger, a list of lines, and optionally a camera sequence and a cutscene. A line has a character, a text ID, the name of a voice recording, and a side of the screen.

| Trigger | Plays |
|---|---|
| 0 Opening | At the start of the battle |
| 1 NewObjective | When the objective with that ID starts. Unless `AlwayPlayImmediately` is on, it waits for the next planning phase, and of several waiting ones only the last plays |
| 2 RoundNo | In that round. The first round is 0 |
| 3 EnemyAppears | No mission uses it |
| 4 Closing | After a victory, never after a defeat |
| 5 Script | When the mission's script says so |

- The game plays only the first conversation it finds for the opening, the closing, or a round.
- Graphs start conversations by their **position** in the list, and scripts by name. So the editor never reorders them, adds new ones at the end, and refuses to remove one that a graph counts past.
- 103 of the 334 conversations have a cutscene, with a length of its own.

### Lines without a recording

A line with a recording stays for the length of the clip plus 0.3 seconds. A line without one stays for **2 seconds, whatever its length** (`DialogueWidget`). No line of the game is without a recording. The editor therefore writes a longer silent line several times in a row, one copy for every 30 characters, and shows it as one line. The briefing is shown elsewhere and gets one copy.

A line without a recording can't be seen at all when the player has subtitles off.

A recording belongs to the mission's voice bundle, so a line can only use recordings of its own mission.

### Briefing

The briefing before the battle is `StoryMissionInfo.MissionBriefingDialogue` in the campaign tables (`level5`, `level85`), not in the scene. Mission 1 has none.

### Texts

Lines are rows of the text table `dialogue`, objectives rows of `mission`, both in `resources.assets`. The longest line of the game has 352 characters. The game shows objectives in capitals.

Missions and copies of missions share these rows. The editor never changes a row of the game: a new text gets a new row whose note is `mission editor: SCENE`, and only that scene changes it again. A new text is the same in every language; the Localisation tab can translate it.

## Objectives

Objective 0 starts with the battle. Each objective then leads on:

| Field | Meaning |
|---|---|
| `OnSuccess`, `OnFailure` | ID of the next objective. -1 wins or loses the mission. Its own ID ends the objective and starts nothing |
| `ConcurrentObjective` | Starts together with this one, when above 0 |
| `TriggerRound` | Also starts this objective in that round, when above 0 |
| `ExpireRounds` | Time limit, after which it fails: destroy, waypoints, evacuate. Time to hold, after which it succeeds: defend, zone, boarding |
| `FailRounds` | Deadline for waypoints and zones. Other kinds ignore it |
| `DisplayObjective`, `ShowExpireCountdown` | Show it; show the rounds left (only waypoints, escort and defend do) |
| `FailOnFirstDestroyed` | Defend and escort: fail at the first loss instead of the last |

- `Scenario.MinimumRounds` is the earliest round in which the mission can be won.
- **Ships that have not arrived yet don't count.** "Destroy all enemies" succeeds as soon as the ships that are there are gone. The game sets `MinimumRounds` to the round of its last arrivals (missions 1 and 17). The editor warns when it is lower.
- Defend also succeeds when all enemies are destroyed.
- Scripts next to `Scenario` name objective IDs in missions 8, 10, 11, 12, 14, 19, 20 and 22. The editor keeps those objectives. `SCRIPT_LINKS` lists the scripts, and a test checks that none is missing.

The editor changes every objective's text, links, rounds and options, but not its kind. It adds four kinds, for which it knows every field: destroy all enemies, hold out for a number of rounds (defend the Daidalos), reach waypoints, and destroy certain ships. Those targets are `ShipInfo` components, so they have to be there from the start of the battle.

## Not covered

- Turning a list into a script, or the other way round. Start from a copy of a mission that has what you want.
- New recordings, cutscenes and camera moves.
