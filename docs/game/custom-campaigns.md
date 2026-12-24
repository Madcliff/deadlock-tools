# Adding a campaign

How campaigns are stored, and what a test campaign showed. Checked on GOG 1.5.113, 32-bit, in a separate copy of the game (`campaign-test/`). Missions can be copied and edited with the **Missions** tab or `deadlock missions`; the campaign entry and story script have no tool yet. Part of the [engine map](engine-map.md); see [engine-campaign.md](engine-campaign.md) for how a turn works.

**A new campaign needs data edits only. No DLL change was needed.**

## Where the data is

| Data | Files | Notes |
|---|---|---|
| Campaign list and story scripts | level3, level97, level5, level85, level9 | Five identical copies |
| Story missions, blueprints | `WarRoomDataTables` in level5 and level85 | Edit both |
| Title, description, briefing text | the `default*` text tables in `resources.assets` | One per language |

`CampaignSelectionManager` survives scene changes. The main menu's copy stays and later scenes destroy theirs. The test edited the campaign list only in the two menu levels (level3 and level97), and it worked in the war room and in battle.

## The campaign list

`CampaignSelectionManager.campaignList` has six entries, `CampaignType` 0 to 5. The New Campaign menu loops over the list, so an extra entry appears by itself. `CampaignType` 6 displays, starts, saves and loads.

An entry sets the title and description text IDs, the DLC required (-1 for none), the war room, the rule switches, and the starting fleets, Tylium, RP and blueprints for each difficulty.

- **Own starting fleets** need `OverrideInitialFleets` = 1.
- **Starting resources** are applied by the `PlayCinematicSequence` action that has `isIntro` set. A script without one starts without them.
- **`BlueprintInfo`** in `WarRoomDataTables` needs a row for the new campaign type. An empty row is enough: it inherits every row above it.

## The story script

Each list entry points to a `CampaignManager` object. Each child object is one action set: a `CampaignActionSet` with an ID, then the actions as components, run in component order. The stock campaigns have 82 sets in total.

The usual shape:

| Set | Actions |
|---|---|
| Intro | `PlayCinematicSequence` (intro), `LoadWarroom`, `ChangeCampaignFlags`, `NextActionSet` |
| Each mission | `AddStoryMission`, `WaitForEvent` 0 (battle result closed), `LoadWarroom`, `WaitForEvent` 1 (mission complete), `NextActionSet` |
| End | `PlayCinematicSequence` (outro), `FinishCampaign`, `LoadMainMenu` |

- `AddStoryMission` can wait a number of rounds (`MinDelayRounds`).
- `FinishCampaign` deletes the autosave. Its `CampaignId` drives the campaign achievement, so use an ID the stock campaigns don't (they use 0 to 4; the test used 99).
- Don't let `LoadMainMenu` run while a war room is still loading. The two scene changes collide and the player is left in the war room. An outro before it avoids that.
- Resuming a save enables the current action but does not run it. The game expects saves to sit on a waiting action.

## Story missions

`WarRoomDataTables.StoryMissionInfo` has 61 entries: scene name, map location (`AnchorPointId`), briefing, rewards, prerequisites and threat. An added entry 62 was accepted and offered on the map.

- Entries are looked up by scene name and the first match wins. **One scene can't have two entries, so changing a mission's entry changes it in every campaign that uses it.**
- **A mission's number is its position in this list.** Ship and blueprint unlocks ask whether the last completed story mission is at least N, and the strength of generated enemy fleets uses the same number. A mission 62 completed inside a stock campaign therefore unlocks everything and strengthens the enemy. Use copies in a campaign of your own; edit the original for a stock campaign.
- The scene needs a `Scenario` component. It holds the mission's ships (`Enemies`, `NPCs`, `NeutralShips`) as data. Objectives are a list or a FlowCanvas graph.
- Skirmish maps have no enemies or objectives for a story mission. The developer scene `auto_win` has no `Scenario` and hangs on the loading screen.

### Map locations

`AnchorPointId` is the `AnchorId` of an `AnchorPoint` object in the war room scene; the object's name is the place (Scorpia is 15, Picon 3, Caprica 1). Points with `StartVisible` 0 stay hidden until a `ChangeAnchorPoint` action shows them: the starlane stations 20 to 25, Marathon 31, Avalon 55 and a few more. 999 means the campaign script picks the place (Ghost Fleet Offensive and Armistice).

## Copying a mission

`deadlock missions copy MISSION SCENE` or **Missions → Copy this mission** does steps 1 to 3 below.

A story mission can be copied into its own scene and changed without touching the original. The test copied `story_mission_2` (level21) as `mod_mission_1` (level123), changed its enemies, and won it.

1. **Copy the level file** to the next free number, `level123`, and `sharedassets21.assets` to `sharedassets123.assets`. The `.resS` files are referenced by name, so the copy keeps using the originals.
2. **Add the scene to the build list**: `BuildSettings.scenes` in `globalgamemanagers`. The position in the list is the level number.
3. **Add a `StoryMissionInfo` entry** with the new scene name, in level5 and level85. It has its own map location, rewards and prerequisites.
4. **Name the scene in the campaign script** with `AddStoryMission`.

### Changing the enemies

`Scenario.Enemies` lists the ships. Each entry points to a complete ship object in the scene, with its spawn round, munitions, squadrons, veterancy and minimum difficulty.

- **Remove:** take the entry out of the list. The ship object is inactive and never appears.
- **Move:** change the position on the ship's root `Transform`.
- **Add:** clone the ship object with everything under it (288 objects for a Nemesis), point its internal references at the clones, and add a list entry.

`Object` may come from another mission's scene. Every reference that leaves the ship goes to a shared asset file, never to something else in the donor scene. The copy needs:

- the donor's external files added to the target's external list, and references renumbered to match;
- a type entry, and for scripts a `script_types` entry, for each component type the target lacks.

All 19 ship types found in stock `Enemies` lists were added to one mission this way. They all spawned and took five turns without an exception: arachne, Argos, basestar, cerastes, cerberus, compromised Janus, Cratus, gorgon, hydra, Medusa, nemesis, phobos, revenant, talon, and the Sagittaron adamant, amazon, freighter, manticore and ranger.

Ship fields:

| Field | Meaning |
|---|---|
| `RoundToSpawn` | -1: there from the start; otherwise the round it arrives in |
| `WaitForObjectiveEvent` | The mission script spawns it |
| `CylonVeterancyRank` | 0 Standard, 1 Elite, 2 Command |
| `MinDifficultyLevel` | 0 Easy to 3 ExtraHard: lower difficulties leave the ship out |

Objectives and scripts often point at a certain enemy ship. The editor searches the scene for references to each ship and refuses to remove one that is in use.

### Scripts that depend on the rest of the mission

Some missions carry extra scripts next to `Scenario`. `story_mission_2` has `SpawnBuildBayShip`, which launches the battlestar Athena from the Daidalos. Removing the mission's Daidalos prerequisite left it without a launch ship: the log said "Could not find Build Bay Ship", then every simulation tick threw a `NullReferenceException` and the battle hung. Removing that component from the copy fixed it. **Check a mission's extra components before changing its prerequisites or ships.**

## Tutorial popups

The stock "build ships" tutorial appeared with `story_mission_3` and blocked End Turn. `HasTutorial` = 0 only hides the checkbox, so the player can't turn the tutorial off. The test disabled it in the save.

## What was tested

| Check | Result |
|---|---|
| Shows in the menu with its own title and description | Works |
| Intro, war room, own fleet, officer, Tylium, RP, blueprints | Works |
| Existing mission moved to another planet, loaded, opening dialogue plays | Works |
| Save, quit, resume | Works |
| Second mission added, turn ended, outro, back to the menu | Works, started from an edited save and a shortened script |
| Mission copied to a new scene file, enemies removed, moved and added | Works |
| Copied mission won, own RP reward paid, script adds the next mission | Works |
| Several turns against the Cylon AI | Works, five turns with 22 enemy ships; AI planning is slow with that many |
| Galactica war room, 64-bit copy | **Not tested** |
| Ship types the scene doesn't already have | Works, all 19 enemy types |
| Mission 4 copied and edited with `deadlock missions` (title, location, enemies removed, moved, delayed and added) | Works, fought to round 9: both late ships arrived in their set round, no exceptions. Not played to the end |
| Changed objectives, dialogue or map in a copy | **Not tested** |
| Missions with a FlowCanvas graph instead of an objective list | **Not tested** |
| A mission built from nothing | **Not tested** |
