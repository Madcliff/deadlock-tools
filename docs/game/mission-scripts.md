# Mission scripts

34 of the 61 story missions (27 and 29 to 61) run their objectives with a script instead of a list. What the scripts look like in the game's data, and what the editor does with them. The code is `deadlock_tools/mission_script.py`. **Edited scripts have not been played in the game yet.**

How this was checked without starting the game: all 34 scripts are read and written back byte for byte, and the game's own loading code (`JSONSerializer` in `Assembly-CSharp.dll`, run on its own) loaded a script with every kind of step the editor can add. The values, the defaults and the names of inputs and outputs matched. That says nothing yet about how an edited mission plays.

## Where a script is

A script is a FlowCanvas 2.9 graph, stored as JSON in the mission's scene. It is there **twice**:

| Component | Field | Used |
|---|---|---|
| `FlowScript` (`MissionFlow`) | `_serializedGraph`, `_objectReferences` | The asset the controller points at |
| `FlowScriptController`, next to `Scenario` | `boundGraphSerialization`, `boundGraphObjectReferences` | A copy bound to the scene |

Both are the same in all 34 missions. The editor always writes both.

- `nodes` are the steps. Actions sit in a wrapper (`SimplexNodeWrapper<...>`) and keep their fields in `_simplexNode`; the others keep them directly. A field that has its default is left out.
- `connections` are the links, from a named output to a named input. A step has a `$id` only when something refers to it.
- An output leads to **one** input. A second link would replace the first, so doing several things needs a `Split`.
- Ships and other scene objects are stored as positions in the object list. Position 0 means nothing.
- A list that is left out is null, not empty. `GiveTeamFTLCommandNode` can't take that, so new steps always store their lists.
- `Scenario.useLegacyObjectiveSystem` is off.

## How it runs

`ScenarioStartingEventNode` starts the script with the battle. A link is a direct call: actions run at once, one after the other. Waiting steps listen for events of the game and go on when theirs has come.

- **A circle without a wait never ends** and would freeze the game. The editor refuses one. `WaitForBattlePhaseNode` and `MonitorHPNode` don't count as waits there, because they can go on in the same moment.
- 120 ticks are one round. The first round is 0.
- `DisplayObjectiveNode` only shows a text, in a numbered slot that `RemoveObjectiveNode` clears. What has to happen comes from other steps.
- `SucceedMissionNode` and `FailMissionNode` end the battle. The game's scripts always follow them with `Finish`, which stops the script.
- `SpawnShipNextRoundNode` sets the arrival of a ship to the next round. The ship is in the enemy list all along, with `WaitForObjectiveEvent` on, or with a late round such as 999 (mission 56).
- `EliminateAllObjectiveNode` counts only the ships that are there, like the objective of the same name in [mission-story.md](mission-story.md).
- Jump orders only work in the planning phase, so they come after `WaitForBattlePhaseNode`.
- `StartConversationNode` names a conversation by its position in the list.
- `FailMissionNode` takes its own text from the table `default`, not from `mission`.
- A saved battle contains the whole script, so it keeps the one it was started with.

## Kinds of step

The game's missions use 53 kinds. The editor can add 41 of them; `missions steps` lists those with their fields. The other 12 are shown, and can be linked, moved and removed, but not added:

| Kind | Why |
|---|---|
| Start, repair for old saved games | One of a kind |
| Show or hide a scene object, engine glow, ship colour, battle damage, ship labels | They need parts of the scene that only their own ships have |
| Launch a squadron, find the frequency, relay orders, intercept munitions, evacuate the Daidalos | Built for one mission |

`UpdateUIOverrideSettingsNode` (ship labels) is one of those 12, but its fields can be changed.

## What the editor refuses

- A script without a reachable `SucceedMissionNode`, or with a circle that never waits.
- A changed or new step without its ship, target, place or text, because the game stops with an error there.
- A text with `{0}` or `{1}` without a value for it.
- Removing the start, or a conversation that a step still plays.

It only warns about a step that nothing leads to, about a win or loss that isn't followed by a stop, and about a ship that waits for the script but is never brought in.

## Not covered

- New waypoints and places: steps that need one can use those the scene already has.
- Ships added in the same save: save the mission first, then the script can use them.
- Turning a mission with an objective list into one with a script. Start from a copy of a mission that has one.
