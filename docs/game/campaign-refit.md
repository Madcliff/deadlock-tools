# Campaign ship refit

Enable **Campaign ship refit** under **DLL → Mechanics**. Install the custom-module DLL and
`StreamingAssets/deadlock-mechanics.txt`, then start the game.

Right-click the ship name in an editable Colonial campaign fleet panel. The refit prompt is available
for a ship with a refit pair once the new ship is unlocked and usable in that campaign. It requires enough
fleet points for the upgrade and charges the difference in ship build costs, with a minimum of zero.

Set the pairs under **Refit pairs**, or with `dll mechanics --refit-pair FROM TO`. Each ship can refit to one other
ship. Chains (A to B, B to C) and a pair in each direction work. A cheaper target costs nothing and gives no refund.
These two pairs are the default:

| Base hull | Refit | Ship type IDs |
|---|---|---|
| Jupiter | Jupiter Mk II | 0 → 24 |
| Mercury | Mercury Mk II | 29 → 206 |

The pairs are stored as ship type IDs in `deadlock-mechanics.txt`: `campaign_refit_pairs 0:24,29:206`, or
`campaign_refit_pairs none`. A file without the line uses the defaults. The game reads it at startup.

Rules for a pair:

- Both ships must be Colonial, and neither can be a fighter or a story flagship (`AlwaysFlagship`, the Daidalos).
- The new ship must be in `CampaignState.UnlockedShips`. Its `Buildable` flag is not checked.
- A refit between a support ship (`SupportSlotPriority` above 0: Celestra, Defender) and a combat ship needs a downtime
  of at least 1 turn. An in-place change could overfill the fleet's capital slots.

`FleetShip.HullDamage` and `ArmorDamageList` (6 sides) hold absolute points. `ShipInfo.ApplyPersistentDamage` subtracts
them from the ship's maximum in battle, so a badly damaged ship moved to a weaker hull could start dead. The refit
scales each value down by new maximum / old maximum when the new hull or armour side is weaker. Otherwise the points
carry over unchanged. Damage marks (`DamageDecalList`) are cleared, because they are placed on the old hull's shape.

Mercury Mk II is a custom ship. The campaign needs its corresponding ship table entry, factory registrations,
bundle, enum member and unlock. Existing campaigns retain their research state.

The refit changes the existing `FleetShip` record so its ID, name and crew experience are preserved. Native `FleetShip.PEDBAHFNIAC` normalizes the Mk II's squadron and munition
slots. Remaining per-slot missile counts carry forward when the slot still has the same munition.
Saved squadron health follows compatible slots. New or changed squadron assignments start with full health.
Save the campaign normally to persist the refit.

**Refit downtime in campaign turns** defaults to 2. Set it to 0 for an immediate upgrade in the original fleet.
For a timed refit, the ship leaves the fleet on confirmation and Tylium is charged up front. The shipyard
shows the remaining turns and returns the same ship for reassignment when the refit finishes. A timed refit
requires a transferable ship, another ship in the fleet and a free construction slot. The old fleet slot
is freed, and the player can reassign the flagship after the refit.

The native turn update (`WarRoomManager.BLJECKLGLHK`) advances the first three `BuildShipQueue` entries.
Timed refits start in one of those slots and cannot use Rush. They store the upgraded `FleetShip` on the
serializable `BuildShipQueueItem`, so the remaining duration and ship travel with the campaign save.
At completion the hook adds that saved ship to the native shipyard fleet instead of creating a new hull.
The duration is fixed when the player confirms the refit, so later settings edits affect future orders.
