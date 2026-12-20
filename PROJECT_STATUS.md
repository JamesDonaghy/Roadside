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

The existing code provides a first-person starting point. The built-in `ChaosVehiclesPlugin` is enabled in `Roadside.uproject`. `ARoadsideHatchback` provides a Chaos wheeled pawn base with a front-wheel-drive differential, four wheel setups and an initial mass. `URoadsideFrontWheel` and `URoadsideRearWheel` define the axle behavior. An original low-poly hatchback mesh, skeleton, chassis collision asset, materials and `BP_RoadsideHatchback` are available under `/Game/Vehicle/Prototype`. Driving inputs, entry/exit, driving camera, prompts and a dedicated test environment remain to be created. Stages 1–6 remain incomplete.

## Implementation decisions

- The installed UE 5.9 Chaos Vehicles plugin descriptor marks it experimental. `Roadside` now depends on `ChaosVehicles` for the hatchback class.
- The `RoadsideEditor` Development target built successfully with a separate generated module suffix. The user confirmed the earlier plugin test passed. The new hatchback has not been tested in the editor.
- The initial wheel bone names are `wheel_fl`, `wheel_fr`, `wheel_rl`, `wheel_rr`. The pawn requires a matching skeletal mesh with a physics asset before it can simulate. Initial mass and wheel dimensions are provisional.
- The fictional prototype was generated in Blender and imported into UE 5.9. Its editable source is in `ArtSource/Vehicle`, with generation and import scripts in `Tools/Vehicle`. It has a single chassis collision box and six basic materials. Cosmetic wear and detailed art remain future work.
- A fresh Unreal editor commandlet verified the five bone positions, chassis collision, material assignments and Blueprint mesh. Interactive appearance and physics testing remain pending.

## Next step

Follow `VEHICLE_PROTOTYPE_TEST.md` to inspect and place the hatchback. Next, add acceleration, braking, steering and reversing inputs for a simple driving test. Keep entry/exit, prompts and further tuning as separate tasks.
