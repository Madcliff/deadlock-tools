# 64-bit player experiment

Status 2026-12-22: **a copy of the GOG 1.5.113 game runs as 64-bit** under Wine 11.23 with DXVK. Seen working: main menu with
all eight DLCs, a small skirmish of at least six rounds (missiles, ship losses, custom modules, performance log) and the
start of the base campaign up to the first mission briefing. Not tested: a very large battle, movies, controllers, GOG
sign-in and achievements, replays, saved games from the 32-bit install.

The game logic is .NET (Mono) and is not tied to 32-bit by its instruction set. The engine files and native plugins are.
The recipe swaps `BSG.exe`, `UnityPlayer.dll` and `MonoBleedingEdge/` for the 64-bit Mono player of exactly
Unity 2018.4.3f1 (`8a9509a5aff9`), in a copy of the game. Unity's archive still serves that player inside
`MacEditorTargetInstaller/UnitySetup-Windows-Mono-Support-for-Editor-2018.4.3f1.pkg` (104,482,845 bytes).

## Native plugins

"Imports" counts the `DllImport` entry points in the vanilla managed DLLs.

| Plugin | Imports | Used for | Notes for 64-bit |
|---|---|---|---|
| GalaxyCSharpGlue, Galaxy, GalaxyPeer | 928 | GOG SDK, initialised at startup | 64-bit glue DLLs from newer games lack 76 of the 929 exports, including `Init` and `SignIn`, so they are not drop-in |
| CSteamworks, steam_api | 850 | Steam | No Steam lines in the GOG startup log |
| AVProVideo (loads Audio360) | 58 | Presumably the 11 campaign movies in `StreamingAssets/movies` | Needs a 64-bit build, or movies skipped |
| AVProMovieCapture | 32 | Movie capture; the plugin logs an init in the GOG run | Needs a 64-bit build or a stub |
| InControlNative | 9 | Controller input | Needs a 64-bit build or a stub |
| XInputInterface32 / 64 | 2 / 2 | Controller input | The managed code already has a 64-bit path, but the 64 DLL is not shipped |
| ConvexDecompositionDll | 8 | `ConcaveCollider` hull generation | Whether it runs in battle is unknown |
| sqlite3 | 0 | No import found | Probably not needed |
| DirectXTex | 1 | `InitializePlugin` | Not shipped in the 32-bit game either |

The table describes the starting point. What the working copy does about it is below.

## Working recipe

The copy is `BSG/x64-test/` (outside this repo). The replaced 32-bit files are in `x64-test/orig32/`.

1. Replace `BSG.exe`, `UnityPlayer.dll` and `MonoBleedingEdge/` with those of `win64_nondevelopment_mono` in the Unity
   package. The 32-bit and 64-bit `UnityEngine*.dll` managed files are byte-identical, so `Managed/` stays as it is.
2. Move every 32-bit DLL out of `BSG_Data/Plugins/`.
3. Take `GalaxyCSharpGlue.dll`, `Galaxy64.dll` and `Managed/GalaxyCSharp.dll` from a 64-bit GOG SDK (here from Rogue
   Trader). The startup and DLC checks need a working SDK: `DRMManager.IsDLCAuthorised` calls
   `Galaxy.Api.IApps.IsDlcInstalled`, and the game stops in `StartUp` if it throws.
4. The newer wrapper lacks three methods the game calls. `x64-test/tools/patch_galaxy.cs` adds them as forwarders:
   `IUser.SignIn()` to `SignInGalaxy()`, `GalaxyInstance.Shutdown()` to `Shutdown(true)`, and
   `IListenerRegistrar.Register(uint, ...)`. The stats-retrieve listener is number 12 in the old SDK and 11 in the new one.

`Assembly-CSharp.dll` needs no change, so DLL mods install the same way. `x64-test/run.sh` starts the copy headless,
`play.sh` starts it in a window. Both use a separate Wine prefix (`x64-test/prefix`) with its own save folder.

## Known gaps

- `AVProMovieCapture` is missing: one `DllNotFoundException` in `CaptureCamera.Awake`, and play continues.
- `AVProVideo`, `Audio360`, `InControlNative`, `XInputInterface64`, `ConvexDecompositionDll` are missing too.
- The GOG client is absent in the test prefix, so the log repeats `SignInGalaxy: already signing in`.
