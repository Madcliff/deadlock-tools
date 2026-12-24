# Commander promotions and the skill tree

How Battlestar Galactica: Deadlock stores commander ranks and skills, and how officers are promoted. These findings
come from the vanilla 1.5.113 `Assembly-CSharp.dll` (IL read with `monodis`) and the level DataTables. You edit the
tree with `python -m deadlock_tools commanders` and the editor's **Commanders** tab. The code is in
`deadlock_tools/commander_editor.py` and `deadlock_tools/commander_tree.py`, plus the DLL helper
`dll_modules/CustomCommanderAbilityLevels.cs`.

## Officer data (`CommanderData`, saved in the campaign file)

| Field | Meaning |
|---|---|
| `Rank` | Number of promotions taken, 0-based. Most checks compare a gate with `Rank + 1`. |
| `XP` | Experience. A promotion needs `XP >= ` the next rank's cost (`OPHEFGLELFC.EKMDAHNBPGK`). |
| `FleetSpecialisation` | The officer's subsystem (`NCICOBNCMNO`, 0 CIC … 6 Armoury), fixed at creation. This picks the **branch**. |
| `FleetSpecialisationRank` | Levels taken in the Fleet column. |
| `CommandPointSpecialisationRank` | Command points taken. `TotalCommandPoints = 3 + this`. |
| `Specialisations` | List of the Captain ability IDs (`EAMANNMIMLO`) the officer owns. |

The obfuscated static class `OPHEFGLELFC` holds the promotion logic. Its log messages call it `CommanderDataUtils`.

## One pick per promotion

`OPHEFGLELFC.JONJFMAOHJJ(commander, node)` promotes an officer. It needs enough XP, raises `Rank` by one, then
applies the node by its column (`GODMLLCBJAN`):

| Column | Value | Effect | Offered while |
|---|---|---|---|
| CommandPoint | 0 | `CommandPointSpecialisationRank + 1` | fewer points than gates `KDNKKEKBOMG` (vanilla {2,4,6,8}) at or below `Rank + 1`. `dll patch --command-nodes` changes this. |
| FleetGroup | 1 | `FleetSpecialisationRank + 1` | the next level is at most 5. The editor's component-boost patch raises this to 30. |
| Captain | 2 | adds the ability ID to `Specialisations` | see below |

There is no point pool. Each promotion takes exactly one node, so an officer has `max rank − 1` picks. Vanilla max
rank is 10 (`LHPFMHMGBDO`: `Rank >= 10`), and `dll patch --max-rank` changes it.

## The Captain column

The branch list is `DataTables.CommanderSpecialisations[subsystem].Specialisations`, an array of ability IDs of any
length. Each entry has a rank gate taken from its **position**: `DCJDOFBHDJA` = {3, 6, 10}, compared with `Rank + 1`.
A fourth entry would read past that array. The editor's DLL code replaces this lookup with per-ability unlock ranks
(`GetUnlockRank`). The last gate covers extra positions.

The column is built by two methods that differ in one way:

- `DKAFHNBPEMM(commander, tables)` builds the **promotion screen** (`PromotionSelectWidget`). Each node gets a state
  (`BJNEBLFPIBA.FEENBBKGEFF`: 0 Locked, 1 Unlocked, 2 Purchased). For the Captain column, **only the first open node
  in list order is Unlocked**: an owned ability whose gate is reached and which comes before it is Purchased, and
  everything after it is Locked, even abilities the officer already owns. `PromotionSelectWidget.OnPromoteSkill`
  accepts only an Unlocked node. In the stock game, then, a branch is a fixed sequence.
- `JABBOLKFKOL(commander, tables)` lists **every** unowned ability whose gate is reached. `NJDJOFENMNG` wraps it
  as the offer list, used by AI promotions (`NAOGBEIJMDF`) and by the editor's Academy respec.

An officer owns an ability at most once (`List.Contains`), and its effect is tied to its ID. So a "stack" has to be
separate abilities with the same effect. Custom-effect abilities can do that, because the editor gives each copy its
own ID in a free slot, encoded as `1000 + target × 100 + 20·percentage + 10·flagship + slot`, with 10 slots for
each effect, modifier and flagship setting. Built-in abilities cannot.

## Tree rules (custom DLL code)

`InjectCommanderAbilityLevelHooks` in `scripts/merge_custom_modules.cs` passes every return value of both methods
through the helper:

- `JABBOLKFKOL` → `FilterOffers(list, commander)` removes abilities whose rules are not met.
- `DKAFHNBPEMM` → `ApplyTreeStates(list, commander)` recomputes the Captain states:
  - Owned abilities are Purchased.
  - An unowned ability is open when its gate is reached and its rules are met.
  - In **ordered** mode only the first open ability is Unlocked, as in the stock game, but abilities blocked by rules
    are skipped. In **free** mode every open ability is Unlocked.

Both helpers do nothing when there are no rules and the mode is ordered, so the stock behaviour is unchanged.

`MeetsTreeRules(owned, id)` is a generated `switch` with one case per ability, for example
`case 5: return owned.Count >= 2 && (Owns(owned, 3) || Owns(owned, 4)) && !Owns(owned, 8);`:

- prerequisites: all of them, or any one;
- exclusions: written in both directions;
- branch depth: how many Captain abilities the officer owns.

The settings are saved in `<work>/.deadlock-tools/commander_ability_levels.json` (`rules`, `captainChoice`, next to
the unlock ranks and `treeRows`). Every commander save and every Save ship DLL rebuild regenerates the helper from
that file. Rebuilding with `--update` replaces the helper's method bodies and leaves the return wrappers in place,
so they are not added twice. `FixCommanderNodeLoop` therefore finds the loop's back edge as the method's last `blt`,
not by counting from the end.

Saved officers are not re-checked. An officer who owns an ability that the new rules would block keeps it.

Tested offline: the merged helper was run under Mono with real `CommanderData` and `BJNEBLFPIBA` objects (no
Unity). It produced the expected states and offers. Not yet checked in a campaign: the promotion screen with
several Unlocked Captain nodes at once in free mode.

## Campaign jump range

Campaigns have a `CampaignState.LimitFTLRange` flag, set by `ChangeCampaignFlagsCampaignAction`. When it is set,
`WarRoomInputContextSelectDestination.EnterState` copies it to the field `JPHCAMAPLFO`, and the destination check
`AKLGGNPMOHG(fromAnchorId, anchor)` accepts only anchors in the current node's `NavigationNode.To` array (the
neighbouring sectors). Without the flag, any jumpable anchor the faction may enter is accepted. Out-of-range
destinations show text 142 ("out of range"). The Tylium cost of a jump is per fleet
(`KPHLGEPFHGH.JKAPHOPMCNA(fleet)`) and does not depend on distance. The AI moves along the node graph with its own
pathfinder (`BlackLab.AI.FPEIECAOJAL`) and never calls this check.

The jump-range effect (custom ability IDs 4100–4109: target 31, flat, fleet-wide) is custom DLL code in
`CustomCommanderStatModifiers`:
- `InjectCommanderJumpRangeHook` passes the check's final result (the neighbour test) through `ExtendJumpRange`.
- When that test fails, `ExtendJumpRange` sums the `CommanderSpecialisationBonusAmount` of the jump-range abilities
  the fleet's officer (`FleetGroup.Commander`) owns, rounds the sum and clamps it to 0–10.
- It then searches the `NavigationNode.To` graph for the destination within 1 + that many jumps.

Not yet checked in a campaign:
- whether a jump past a neighbour animates and resolves like the unlimited campaigns' long jumps;
- whether a story trigger expects the fleet to pass through a node it now skips.
