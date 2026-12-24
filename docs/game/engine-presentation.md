# Engine: UI, input, cameras and audio

Part of the [engine map](engine-map.md).

## UI

The UI is Unity UI with TextMeshPro. Screens are built in the scenes, not in code.

- **Panels** extend `PanelBase`, which has about 120 subclasses. `Show` and `Hide` switch the panel's root object, or only its canvas when `enableCanvasInstead` is set. The panel also handles gamepad selection.
- **Widgets** are the parts inside panels: buttons, sliders, list entries.
- Panels redraw when they hear a bus event. `UIChanged` is the general one.

Battle UI details are in [battle-ui.md](battle-ui.md) and icons in [fleet-icons.md](fleet-icons.md).

## Input

Each screen has an input manager (`InputManagerBattle`, `InputManagerWarRoom` and others) that extends `InputManagerBase`. It is a state machine: only one **input context** is active at a time.

A context extends `InputContextBase` and has an ID from enum `FEHMNJFCLOI`, such as `ChooseAction`, `ChooseTarget` or `Replay`. `SetInputContext` leaves the old one, enters the new one and publishes `UIChanged`. To add a new targeting mode, look at these classes first.

Controllers go through InControl. Key bindings are in `KeyManager`.

In a battle, each button in the ship's action menu is an action component that extends `ActionBase`. The action says whether it is available and what happens when it is picked.

## Cameras

`CameraManager` switches between modes: `Orbit`, `ShipFocus`, `Positioning`, `FTL`, `Map`, `DocoCamera`, `CinemachineCutsceneCamera` and `Flythrough`. Each has a camera object that extends `CameraBase`. The orbit camera is made of small agents for panning, zoom, rotation, focus and collision.

`DocoCamera` is the cinematic view, used by the automatic replay camera (`ReplayAutoCam`) among others.

## Audio

| Class | Role |
|---|---|
| `BattleMusicManager`, `WarRoomMusicManager` | Music. Starting one fades out the others |
| `BattleBarkAgent`, `StrategyBarkAgent`, `MainMenuBarkAgent` | Officer voice lines, loaded from the `*_barks` bundles |
| `FleetChatterAgent` | Radio chatter, driven by battle events |
| `ShipAudio` | Ship sounds |

The mixer has volume settings for master, music, effects, voice and fleet chatter. Mission dialogue comes from the bundle named in `Scenario.VoiceAssetsBundleName`.

## Movies

Intro, outro and recap scenes play the MP4 files in `StreamingAssets/movies` with AVPro Video.

## Tutorials

`TutorialManager` runs a `TutorialSequence`, which is a list of `TutorialEvent` records. Each shows text or plays dialogue, highlights parts of the UI and can block buttons and actions until it is done.

## Achievements

`AchievementManager` holds achievements that extend `BlackLab.Achievements.AchievementBase`. They listen to bus events and report to the platform.

## Developer leftovers

`DevConsole`, `AutoPlayer`, `SaveGameAutoTester`, `PhotoMode`, `ScreenshotTool` and the Twitch classes are still in the DLL. `DevConsole` has no code left in it. The `auto_win` scene (level47) ends a battle at once as a win by reporting every enemy ship as destroyed. It was not checked whether the others can still be switched on.
