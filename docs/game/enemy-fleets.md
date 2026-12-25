# Enemy fleets

Read from the stock `Assembly-CSharp.dll` and level files. Edited with Game balance → Enemy fleets or
`shipdb enemyfleets` / `setenemyfleet` / `newenemyfleet` / `removeenemyfleet` / `swapenemyship` / `setenemyset` / `setenemydifficulty` (`fleets.py`).

## Where they are

A scene with computer fleets has one `FleetCompositionData` component. Its child GameObjects each carry one
`FleetBuildData`: one fleet.

| GameObject | Level files | Fleets | Fleet sets | Used by |
|---|---|---|---|---|
| `CylonFleetComposer` | level5, level6, level7, level8 (identical copies) | 193 | 81 | first campaign, skirmish, survival |
| `CylonFleetComposer-Season2` | level85 | 72 | 29 | second campaign |

Path ids differ per level, but fleet names are unique inside a composer, so the tools identify a fleet by composer and
name and write every copy.

## One fleet (`FleetBuildData`)

- `Ships[]`: `ShipType`, `Squadrons[]`, `Munitions[]`. In all 1,548 stock entries the two lists have exactly one entry per
  slot of that ship (fighter plus utility slots; munition slots), so the tools require the same. Fighter slots come first.
- `AllowInSingeplayerSkirmish`: offered as a skirmish opponent. Its menu name is the first ship's name plus `FleetNameSuffix`.
- `SurvivalInfo`: used in survival, its wave, whether it arrives as reinforcements, and whether it is also in the pool for
  a disadvantaged spawn. The game logs an error and has no fleet when a wave has no usable main fleet, so the tools
  refuse to empty one.
- `FleetTag`: None, Hacking, Gunship, Carrier, Cruiser or Basestar. A second-campaign resource mission rolls a tag and drops
  the fleets of the chosen set with another one; if none matches, it uses the last fleet left. First campaign: unused.
- `ChallengeUnlockLevel`, `SkirmishFleetID`: left over from a skirmish challenge mode; new fleets have 0.
- `DLCsRequired`: the fleet is skipped unless the player owns all of them.

Stock fleets have at most 16 ships. More are allowed up to 30, with a note; whether every map deploys that many cleanly
has not been checked.

## New fleets

The composer finds its fleets with `GetComponentsInChildren<FleetBuildData>()`, so a new fleet needs no registration: the
tools add a GameObject, Transform and `FleetBuildData` as the last child of the composer, in every level file that has it.
Skirmish and survival then see it by its flags; the campaign needs it in a fleet set. This is read from the code; a new
fleet has not been tried in the running game.

The three objects get consecutive path ids. No stock fleet has that (Unity numbers the objects of a level by type), so
that is how the tools recognise a created fleet. Only those can be removed, and only when no set refers to them.

A new fleet at the end of a set does not disturb running campaigns, which remember a fleet by its position in the set.

## How the campaign picks a fleet

1. Take the largest player fleet's points and multiply them by the difficulty's `Multiplier`.
2. Drop fleet sets without a fleet the player's DLC allows, sets whose `UnlockLevel` is above the last story mission
   completed (at least 1), and sets whose `FleetPointRequirement` is above that number.
3. Keep the sets with the highest point requirement, then the highest unlock level, and choose one at random.
4. Choose one of its allowed fleets at random.

The Cylon side aims for as many fleets as the player plus `AdditionalFleets`, at most `FleetCap` unless
`AllowUnlimitedFleets` is set. Without a set for unlock level 1 and 0 points a new campaign has no enemy fleet, so the
tools refuse that.

A campaign fleet stores its set and fleet by position (`FleetTemplateTier`, `FleetTemplateIndex`) and is topped up
from that list when it has lost ships. That is why sets can be added at the end but not removed or reordered. Taking a
fleet out of a set shifts the ones after it, which changes what running campaigns top up from.

Fleets placed by story missions and the co-op skirmish generator (`CoOpFleetBuildData`) are separate and not covered.
