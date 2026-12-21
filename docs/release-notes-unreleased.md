# Unreleased changes

See [release-notes-0.7.0.md](release-notes-0.7.0.md) for the latest release.

- **Trench layout for bow guns.** Ships tab → **Trench layout and mount reset** (`weapons --trench-layout fore`, with
  `--trench-gap`, `--trench-upper-rows`, `--trench-floor-rows`): lays the bow guns out in mirrored rows along the mouth
  trench of a Mercury-type bow, 4 game units apart at full size, and removes clones that do not fit. See
  [game/ship-scale.md](game/ship-scale.md#bow-guns-in-the-mouth-trench-mercury-mk2).
- **Reset weapon mounts to a donor bundle.** Same card (`weapons --reset-mounts DONOR`, with
  `--reset-mounts-selector`, `--reset-mounts-parts`, `--reset-mounts-keep-extra`): puts turrets back to how the donor,
  for example the vanilla ship, has them and removes the clones it lacks. Limit it to positions to keep weapon types.
- **Fixed:** saving a ship with changes to both module subsystems and crew bonuses from subsystem health in one go
  dropped the crew bonus changes. Both are now written.
