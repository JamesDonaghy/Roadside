# Project status

## Baseline

Roadside is an Unreal Engine C++ project associated with **UE 5.9** in `Roadside.uproject`. The game and editor targets use Unreal 5.9 include ordering and build settings V8. The project has one runtime module, `Roadside`, with C++ and Blueprint content. This is a source/configuration inventory as of the initial roadmap review. The editor and a build were not run during this review.

## Existing project

- `Source/Roadside` contains the base first-person classes and module definition. `Variant_Horror` and `Variant_Shooter` contain template variants within the same module.
- `Config` contains engine, game and input settings. `Content` contains maps, Blueprints, input assets, character assets and other template content.
- `Binaries`, `Intermediate`, `Saved` and `DerivedDataCache` are generated output or local data.
- The default game and editor startup map is `/Game/FirstPerson/Lvl_FirstPerson`. The default game mode is `BP_FirstPersonGameMode`. Separate horror and shooter maps exist.

## Implemented in source

| System | Current behavior |
| --- | --- |
| `ARoadsideCharacter` | First-person camera and owner-visible mesh, movement, look and jump using Enhanced Input. |
| `ARoadsidePlayerController` | Registers input mapping contexts, selects touch controls and uses the camera manager. |
| `ARoadsideCameraManager` | Limits vertical look pitch. |
| `ARoadsideGameMode` | Base game mode constructor is a stub. |
| `AHorrorCharacter` | Adds a spotlight and stamina-based sprint and recovery logic. |
| `AHorrorGameMode` | Supports local player creation and tagged player starts. |
| `AHorrorPlayerController`, `UHorrorUI` | Initialize input and UI and pass sprint updates to Blueprint events. |
| `Variant_Shooter` | Separate template variant with character, controller, game mode, AI, StateTree and UI classes. |

## Input

`DefaultInput.ini` selects Enhanced Input classes and specifies mouse and gamepad axis settings. Core assets include `IMC_Default`, `IMC_MouseLook`, `IA_Move`, `IA_Look`, `IA_MouseLook` and `IA_Jump`. The character binds actions and the controller registers mapping contexts configured on the class or Blueprint. The horror variant adds `IMC_Horror` and `IA_Sprint`. Asset names and source bindings were inspected, but binary Blueprint and input asset wiring was not verified in the editor.

## Roadmap progress

The existing code provides a first-person starting point. The built-in `ChaosVehiclesPlugin` is now enabled in `Roadside.uproject` as the first Stage 1 setup step. No Roadside driving vehicle, vehicle entry/exit, driving camera, vehicle interaction prompts or dedicated driving test environment was identified in the inspected source and map inventory. Stages 1–6 remain incomplete. Later world and survival systems are outside the immediate scope.

## Implementation decisions

- Enable the engine-provided Chaos Vehicles plugin without adding unused C++ dependencies. Add the `ChaosVehicles` module dependency when the first vehicle class needs it. The installed UE 5.9 plugin descriptor marks this plugin experimental.
- The `RoadsideEditor` Development target built successfully using a separate generated module suffix. The standard output DLL was in use during the first link attempt. Editor startup and Play in Editor remain unverified.

## Next step

Build and open the project in UE 5.9 to verify the plugin loads and the existing first-person map still works. Next, create a minimal fictional FWD hatchback prototype using Chaos Vehicles. Keep entry/exit, prompts and further tuning as separate tasks. Confirm the prototype in a simple test map before advancing.
