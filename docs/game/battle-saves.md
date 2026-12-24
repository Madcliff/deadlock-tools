# Mid-battle saves and custom modules

`BattleSaveAgent` walks every saved GameObject and stores only components whose class has FullSerializer's
`[fsObject]` attribute (not inherited). `BattleResumeAgent` recreates the ships from their bundles, finds each saved
component by class name, fills its fields, calls `OnLoad`, and after everything is back calls `OnResumeMission`.

A class marked `[fsObject(MemberSerialization = fsMemberSerialization.OptIn)]` stores its `[fsProperty]` **and**
`[SerializeField]` fields, unless they are `[fsIgnore]`.

## Custom modules

The custom modules had no `[fsObject]`, so loading a mid-battle save reset them:

- cooldowns were ready again, and queued Vortex Crush, EMP, plating and missile screen orders were gone;
- an active missile screen was lost, and drone banks were full again;
- the game itself does save a fighter's stunned and jammed flags. With the EMP module's countdown lost, craft hit
  shortly before the save stayed stunned or jammed for the rest of the battle.

Rules for a module with state that lasts longer than one simulation phase:

- mark the class `[fsObject(MemberSerialization = fsMemberSerialization.OptIn)]` and the state fields `[fsProperty]`;
- mark settings `[SerializeField, fsIgnore]`, so an old save does not override values changed in the editor since;
- do not store scene references. Store ids (`UniqueId.LEBMJAKMGNI`) in `PrepareSaveData` and look them up in
  `OnResumeMission`, where every object has its id again;
- find `BattleManager` and subscribe to events in `OnResumeMission` when the restored state needs them.

`merge_custom_modules.cs` copies class attributes and points the game's own attributes at the merged DLL's types.

Saves made with an older DLL still load; their modules start fresh as before. The state was checked by running the
merged DLL's own serializer outside the game. Loading a real battle save has not been tested yet.

On a ship with both EMP modules, the lookup by class name may return the Targeted EMP for the plain EMP's data, because
one derives from the other. The plain EMP then starts fresh.

The stock Hull Repair Drones also refill on a mid-battle load: `HullRepairModule` does not save its remaining stock.
