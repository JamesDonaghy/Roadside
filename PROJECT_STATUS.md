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

The existing code provides a first-person starting point. The built-in `ChaosVehiclesPlugin` is enabled in `Roadside.uproject`. `ARoadsideHatchback` provides a Chaos wheeled pawn with a front-wheel-drive differential, four wheel setups and an initial mass. `URoadsideFrontWheel` and `URoadsideRearWheel` define the axle behavior. An original low-poly hatchback mesh, skeleton, chassis collision asset, materials and `BP_RoadsideHatchback` are available under `/Game/Vehicle/Prototype`.

`BP_RoadsideHatchbackDriving` adds Enhanced Input defaults for acceleration, braking, reversing and steering. The C++ pawn clears inputs when released or unpossessed. `BP_HatchbackDriveTestGameMode` spawns the driving pawn for isolated testing. The default map and GameMode are unchanged. The user confirmed the revised handling works, completing Stage 1. Stage 2 has begun.

The first-person character can enter a nearby hatchback by pressing the interaction key. The vehicle retains the character while driving and returns control on exit when the car is nearly stationary and a clear landing position exists. This is a local single-player prototype. A native UMG prompt shows the available enter or exit action on the local player's screen.

The hatchback now defaults to a fixed first-person driver-seat camera. The chase camera remains available through the Blueprint camera setting. Free look from the seat and a detailed interior are not implemented.

`/Game/Vehicle/Maps/Lvl_VehicleTest` provides a flat ground area, a straight marked road, movable daylight, a player start and a placed hatchback. It uses the first-person GameMode for walking and vehicle entry. Project startup defaults remain unchanged. The road markings are visual and the ground supplies continuous collision.

The aligned prototype rig and physics asset preserve the four wheel positions and use an upright chassis bone. Both hatchback Blueprints use the cabin mesh with this rig and physics asset. The 1,100 kg pawn enables physics simulation and overrides its chassis-local center of mass to (10, 0, 55) cm. Front and rear spring rates are 180 and 160, with preloads of 20 and 15 and damping ratios of 0.75. These are initial tuning values pending live testing.

## Implementation decisions

- The installed UE 5.9 Chaos Vehicles plugin descriptor marks it experimental. `Roadside` now depends on `ChaosVehicles` for the hatchback class.
- The `RoadsideEditor` Development target built successfully with a separate generated module suffix. The user confirmed the earlier plugin and hatchback tests passed. A fresh editor commandlet verified the driving input mappings, mesh and test GameMode pawn class. Live driving still needs an interactive test.
- The initial wheel bone names are `wheel_fl`, `wheel_fr`, `wheel_rl`, `wheel_rr`. The pawn requires a matching skeletal mesh with a physics asset before it can simulate. Initial mass and wheel dimensions are provisional.
- The fictional prototype was generated in Blender and imported into UE 5.9. Its editable source is in `ArtSource/Vehicle`, with generation and import scripts in `Tools/Vehicle`. It has a single chassis collision box and six basic materials. Cosmetic wear and detailed art remain future work.
- The user confirmed input and possession work and reported violent ground-contact flipping. The original chassis bone was rotated 90 degrees. An aligned export was verified in Unreal with the chassis upright and the original wheel positions intact. The editor target built successfully and a fresh commandlet verified saved physics, wheel setup, suspension and Blueprint defaults. Live stability testing remains pending.
- The user confirmed the aligned car settles with wheel contact, but throttle produced no movement. Chaos disables mechanical simulation when its torque curve is empty. The hatchback now supplies a 145 Nm engine curve, and a fresh Unreal commandlet verified the driving Blueprint inherits its five keys. The editor build passed. Live acceleration testing remains pending.
- The user confirmed driving works. The interaction uses a shared Enhanced Input action on E or the left gamepad face button. Exit checks ground and capsule clearance on either side of the car and requires low speed. The editor target built and a commandlet verified saved input references. Play-in-Editor entry and exit retesting remains pending.
- Placed pawns can receive an AI controller by default, which prevented entry. Hatchbacks now disable automatic AI possession and entry searches within a 250 cm sphere around the character. The editor build passed and a commandlet verified the Blueprint defaults. Interactive retesting remains pending.
- The user confirmed entry works. The driver-seat camera is positioned at (-5, -35, 140) cm in chassis space. The editor target built with a separate module suffix while the editor was open, and a commandlet verified both Blueprint camera defaults. The view and possession transitions still need a playtest.
- The user confirmed the driver-seat view works. Vehicle prompts now reuse the nearby-car and exit-clearance checks, updating every 0.2 seconds. They show keyboard labels and hide when the action is unavailable. The editor target built successfully. Visual prompt testing remains pending.
- The user confirmed prompts work. The dedicated vehicle test map and four materials were created in Unreal. A fresh commandlet verified its GameMode, vehicle, road markings and movable lights. The user confirmed the map works.

- A cabin mesh adds a translucent, two-sided windshield and removes the opaque inner face. Both hatchback Blueprints use the new mesh with the existing aligned skeleton and physics asset. A fresh Unreal commandlet verified the saved settings. The user confirmed forward visibility works. The interior and seated free look remain unfinished.

- The hatchback now uses an explicit speed-sensitive steering curve. The first playtest reported twitchy low-speed steering and sluggish faster steering. The curve now limits low-speed authority to 85% and retains more authority at higher speeds. An isolated `RoadsideEditor` module build passed and an Unreal commandlet verified both Blueprint defaults. The user confirmed the revised feel works.

- Stage 2 begins with typed scene components for the four doors, bonnet and rear hatch. The hatchback exposes `FindVehicleMount` for looking up their chassis-relative transforms. These mounts are verified in an Unreal commandlet. The user confirmed the mounts work.

- The bonnet is now a separate static mesh component attached to `BonnetMount`. The matching chassis mesh omits its top surface and retains the existing skeleton and physics asset. The user confirmed the separate bonnet works. The editor build and saved asset checks passed.

- Aiming at the bonnet of a parked, unoccupied hatchback offers removal with E. The panel detaches and simulates physics using simple collision. It remains owned by the vehicle, so its lifetime is tied to the car. The user confirmed removal works. The editor build and saved collision settings passed.

- A loose bonnet can be reattached with E when targeted near its parked vehicle. It snaps to `BonnetMount` within 300 cm and resumes query-only collision. The editor build and saved defaults passed. The user confirmed reattachment works.

- The front left door is now a separate visual mesh attached to `FrontLeftDoorMount`. The matching chassis retains the bonnet, skeleton and physics setup. The user confirmed the separate door works. The editor build and saved asset checks passed.

- The front left door can now be removed with E when targeted on a parked, unoccupied vehicle. It detaches and simulates physics with convex collision. The user confirmed door removal works. The editor build and saved Blueprint settings passed.

- The front left door can be reattached with E when targeted within 300 cm of its original mount on a parked, unoccupied vehicle. Door and bonnet now share the snapping code. The editor build and saved defaults passed. The user confirmed front left door reattachment works.

- The front right door is now a separate visual mesh attached to `FrontRightDoorMount`. The chassis retains the bonnet and front left door. The user confirmed the separate right door works. The editor build and saved asset checks passed.

- The front right door now detaches with E when targeted on a parked, unoccupied vehicle. It uses convex collision and the existing panel physics. The user confirmed removal works. The editor build and saved settings passed.

- The front right door can now reattach with E when targeted within 300 cm of its original mount on a parked, unoccupied vehicle. It uses the shared panel snapping code. The editor build and saved defaults passed. The user confirmed front right door reattachment works.

- The rear left door is now a separate visual mesh on `RearLeftDoorMount`. The chassis retains the front doors and bonnet. The user confirmed visual alignment works. The editor build and saved asset checks passed.

- The rear left door now removes with E when targeted on a parked, unoccupied hatchback. It uses the shared panel physics and convex collision. The editor build and saved collision settings passed. The user confirmed removal works.

- The rear left door now reattaches with E when targeted within 300 cm of its original mount on a parked, unoccupied vehicle. It uses the shared panel snapping code. The editor build passed. The user confirmed rear left door reattachment works.

- The rear right door is a separate visual mesh on `RearRightDoorMount`. The chassis retains the other doors and bonnet. The editor build and saved Blueprint checks passed. The user confirmed visual alignment works.

- The rear right door now removes with E on a parked, unoccupied hatchback using shared panel physics and convex collision. The editor build and saved collision settings passed. The user confirmed removal works.

- The rear right door now reattaches with E when targeted within 300 cm of its original mount on a parked, unoccupied vehicle. It uses the shared panel snapping code. The editor build passed. The user confirmed rear right door reattachment works.

- The rear hatch is now a separate visual mesh on `RearHatchMount`, including its glass. The chassis retains all four doors. The editor build and saved Blueprint checks passed. The user confirmed visual alignment works.

- The rear hatch now removes with E on a parked, unoccupied hatchback. It uses shared panel physics and convex collision. The editor build and saved collision settings passed. The user confirmed removal works.

- The rear hatch now reattaches with E when targeted within 300 cm of its original mount on a parked, unoccupied vehicle. It uses the shared panel snapping code. The editor build passed. Play in Editor testing remains pending.

- The user reported the detached rear hatch falling through the world. Detached panels now explicitly restore physics collision and blocking responses before simulation. The editor build passed. Ground contact in Play in Editor remains unverified.

- The user confirmed the hatch still fell through after restoring blocking responses. The test map ground blocks physics bodies. The hatch now uses an analytic box collision shape and detached panels enable continuous collision detection. The build and saved asset checks passed. The user confirmed ground contact works.

- The front left wheel is now a separate visual mesh attached to the `wheel_fl` bone. The chassis retains all four Chaos wheel bones and existing suspension settings. The editor build, import and saved Blueprint checks passed. Visual alignment and motion in Play in Editor remain unverified.

- The user could not see front left wheel motion. Both vehicle Blueprints have no animation class, leaving the wheel bone in its reference pose. The separate visual now follows Chaos wheel rotation, steering and suspension values, and has a visible valve marker and lug details. The editor build and saved asset checks passed. The user confirmed wheel motion works.

- The front left wheel can now be removed with E from a parked, unoccupied vehicle. The detached visual uses convex collision. Chaos keeps the wheel suspension query with a 1 cm radius, while steering, engine drive, braking and tyre grip are disabled for that wheel. The editor build and saved Blueprint checks passed. The user confirmed wheel removal works.

- The front left wheel now reattaches with E when targeted within 300 cm of its wheel bone on a parked, unoccupied vehicle. The original Chaos radius, grip, steering, engine drive and braking settings are restored. The editor build passed. The user confirmed front left wheel reattachment works.

- Stage 2 wheel work now has a shared C++ path for all four wheel visuals. The four visuals follow Chaos rotation, steering and suspension, and each can be detached and reattached to its matching wheel bone. Detaching disables that wheel's radius, grip, drive, steering and braking; reattachment restores the configured wheel values. These C++ changes compile successfully with the `RoadsideEditor` target.
- `Tools/Vehicle/prepare_hatchback_wheels.py` separates all four wheel meshes in the Blender source and exports a chassis without wheel geometry. The open Unreal editor imported the body and four wheel assets, added convex collision, and assigned them to both hatchback Blueprints. `inspect_hatchback_wheels.py` passed for both Blueprints, confirming the skeleton, physics asset, meshes, sockets and collision. Play in Editor removal and reattachment for the right and rear wheels still need verification.

- The hatchback placed in `Lvl_VehicleTest` had saved overrides from before the four-wheel import. It kept `SK_RoadsideHatchbackFrontLeftWheelBody` and had no meshes for the front right and rear wheel visuals, so those wheels could not be removed on that map. It was replaced with a fresh `BP_RoadsideHatchbackDriving` instance at the same transform. Fresh commandlets confirmed its body and all part meshes match the Blueprint defaults and `inspect_vehicle_test_map.py` passed. Play in Editor testing remains pending. After changing Blueprint component meshes, check cars already placed in maps for stale overrides.

- Part interaction now targets the closest part along the view line. It previously returned the first match in a fixed order, so aiming at a right door could select the left door behind it. The closest part also hides parts behind it when it is unavailable. The car body still does not block targeting because its single collision box overlaps the panels, so a loose part behind the car may be targetable through it. The editor build passed, and a geometric check using the measured part bounds found no far-side selections. The user confirmed targeting works.

- Interact now separates a tap from a hold. Holding E for 0.5 seconds on a fitted part removes it, and a shorter press enters the vehicle on release. Loose parts reattach on press. Looking away from the part during a press cancels it. This replaces the earlier single press to remove described above. The hold time is `VehiclePartRemoveHoldTime` on `ARoadsideCharacter`. The user confirmed tap and hold works.

- Removable parts now share `CanRemovePart`, `RemovePart`, `CanReattachPart` and `ReattachPart` on `ARoadsideHatchback`, replacing separate functions for each part. Component names, display names, masses and wheel bones are in one list, `GetVehicleParts()`. A new body part needs a type, a component property, a mount and one list entry. Behaviour is intended to be unchanged. The editor build passed and headless results for the three placed cars matched the previous build. A simulated session in `Lvl_VehicleTest` removed and refitted all ten parts twice. The user confirmed it works.

- Removing or refitting a wheel now wakes the parked car, so it drops onto the empty corner and rises again after refitting. It previously stayed level because its physics body was asleep. The body is woken directly because the Chaos `SetSleeping(false)` call keeps the sleep counter and the car sleeps again at once. The editor build passed. Simulated sessions in `Lvl_VehicleTest` covered each wheel, both front wheels, a diagonal pair and all four. The car tilted about 6 degrees with one wheel missing and settled level after every refit. A later test found that refitting in the instant before the car slept could leave it down (3 of 68 timed attempts). The body is now put to sleep and woken again, which always resets the counter. The same test then passed 136 of 136.

- Stage 3 begins with a removable battery under the bonnet. It is an entry in the shared part list with two new settings: the part covering it, and whether it is set down beside the car. The battery can only be removed or refitted while the bonnet is off. It is placed on clear ground in front of the car, or beside the engine bay if the front is blocked. It does not affect driving yet. `Tools/Vehicle/create_hatchback_battery.py` creates the placeholder mesh and assigns it to both hatchback Blueprints. `FindVehicleMount` now searches the mount components, because the saved `BodyPanelMounts` list in existing Blueprints did not include new mounts. That property was removed. The editor build and simulated sessions passed. The battery is merged. Play in Editor testing remains pending.

- The battery has a condition from 0 to 100, starting at 80. It can be set per Blueprint or placed car with `BatteryCondition`, and at runtime through `SetPartCondition`. The part list points to the value, so other mechanical parts can add their own. Prompts show it, such as "battery (80%)". The value is stored on the car, which owns its removed parts. It will need to move onto the part itself when parts can be swapped between cars. Nothing drains it and it has no effect on the car yet. The editor build and a simulated session passed. Play in Editor testing remains pending.

- The car now needs a fitted battery with more than 0% condition to drive. Without it, the throttle does nothing and the brake input only brakes, because Chaos would otherwise use it for reverse at a standstill. Steering, entering and exiting still work, and losing power while driving lets the car coast. The driver prompt shows "No battery" or "Battery dead". Any charge above 0% drives normally; weak starting is left for the Stage 6 ignition work. The editor build passed. An automated Play in Editor session with a possessed player and injected input covered driving, braking, reversing, steering and the prompts. A hands-on check remains pending.

- The battery now loses condition while someone is in the car, at `BatteryDrainPerMinute` (2 by default, so 80% lasts 40 minutes). It does not drain when the car is empty or the battery is removed. There is no way to recharge or replace a battery in play yet, so a dead battery leaves the car unusable for that session. The editor build and an automated Play in Editor session passed. A hands-on check remains pending.

- The air filter is the second mechanical part. It sits beside the battery, needs the bonnet off, and has its own condition, starting at 80%. Engine torque scales from 100% with a clean filter down to `MinimumAirFilterPower` (60%) with a clogged or missing one, in forward and reverse. It wears by `AirFilterWearPerMinute` (1 by default) while someone drives above about 5 km/h. The car starts at 92% power because the filter is not new. `Tools/Vehicle/create_hatchback_air_filter.py` creates the placeholder mesh. Parts set down beside the car now avoid landing on each other. In an automated Play in Editor session, three seconds of full throttle reached 26 km/h with a clean filter and 15 km/h with a clogged one. A hands-on check remains pending.
- The radiator is the third mechanical part, at the front of the engine bay, and the car now has an engine temperature. While someone is in the car, the temperature moves towards 90 C plus extra heat that grows with throttle and with lost radiator condition. At 120 C the engine overheats: power drops to `OverheatedEnginePower` (25%) and the driver sees "Engine overheating" until it cools to 110 C. A radiator above about 57% never overheats, so the starting 80% is safe. With no radiator, full throttle overheats a cold engine in about 75 seconds, and idling or getting out cools it. `EngineHeatingTime` (60 seconds) sets the pace. There is no temperature gauge. `Tools/Vehicle/create_hatchback_radiator.py` creates the placeholder mesh. The editor build and automated Play in Editor sessions passed. A hands-on check remains pending.
- The fuel tank is the fourth mechanical part, in the boot, and needs the rear hatch off. The car now has a basic fuel level, `FuelLitres`, starting at 30. The engine needs both battery power and fuel (`CanEngineRun`); without fuel the car coasts, steers and brakes, and the driver sees "Out of fuel" or "No fuel tank". Full throttle uses `FuelUsePerMinute` (1 litre) and idling a fifth of that while someone is in the car. Below `FuelLeakCondition` (50%) the tank leaks, fitted or not and occupied or not, up to `MaximumFuelLeakPerMinute` (5 litres) at 0%, with a "Fuel leaking" message for the driver. The tank's prompt shows condition and litres. Fuel stays in the tank when it is removed. There is no refuelling or fuel gauge; refuelling belongs to Stage 6. `Tools/Vehicle/create_hatchback_fuel_tank.py` creates the placeholder mesh. Parts removed from the back are now set down behind the car. The editor build and automated Play in Editor sessions passed. A hands-on check remains pending.
- The engine block is the fifth mechanical part, between the battery and air filter, and needs the bonnet off. Without it the car does not drive and the driver sees "No engine". Power falls from 100% to `WornEnginePower` (50%) as its condition drops, multiplied with the air filter and overheating effects. Combined power never goes below 18%, because the car cannot pull away on flat ground below about 13%. Running overheated wears the engine by `OverheatedEngineWearPerMinute` (10), so overheating now has a lasting cost; nothing else wears it. With the engine and filter both starting at 80%, the car starts at about 83% power. `Tools/Vehicle/create_hatchback_engine.py` creates the placeholder mesh. The editor build and automated Play in Editor sessions passed. A hands-on check remains pending.
- Crashes damage the radiator (front hits) and the fuel tank (rear hits), using the impact force Chaos reports for the car's body. Damage is `CrashDamagePerKmh` (1%) for each km/h of impact above `CrashDamageMinimumSpeed` (15). In automated head-on tests from 80%, about 30 km/h left the radiator near 58% and 50 km/h left it near 44%, low enough to overheat. Side impacts, drops, pushing against a wall and hitting the player do no damage, and neither does a hit to a part that is not fitted. Other parts and body panels do not take crash damage.
- All five Stage 3 parts now exist, and each can lose condition in play. All five can be replaced with spares as of Stage 4.
- Stage 3 order agreed with the user: air filter, radiator, fuel tank, engine block. Carrying stays in Stage 4, so replacing a part with a spare waits until then.
- Stage 4 begins with carrying. Tapping E on a loose part picks it up, at any distance from its car. The player carries one part at a time, held low in front, and cannot enter a car, remove parts or pick up another while carrying. Tapping E puts it down in clear space around the player, or fits it when the player stands within 2.2 m of its place on its own car and faces it. A battery, filter, radiator, engine or fuel tank cannot be fitted while its cover is on, and the prompt says which part to remove. This replaces tapping E to refit a loose part from where it lies. Leaving the character while carrying drops the part. A carried part has no collision, so it passes through walls until put down. With no clear space the part stays in the player's hands and the prompt says so. All 15 parts passed an automated Play in Editor carry and refit test. A hands-on check remains pending.
- Batteries can now be swapped between cars, and spares can be placed in levels. A removed battery becomes a separate `ARoadsideVehiclePart` actor that keeps its mesh and condition. Fitting it to any parked hatchback hands both to that car and removes the actor. While the place is empty the car reports no battery condition. `BatteryCondition` on the car still sets the battery it starts with. `BP_SpareBattery` is the placeable spare, with its own `Condition`, created by `Tools/Vehicle/create_spare_parts.py`. If a battery is already fitted, the prompt says to remove it first. Both kinds of loose part share the carrying code in `ARoadsideVehiclePart`. The part list marks which parts work this way with `bInterchangeable`. The editor build and automated Play in Editor sessions passed, covering a spare, two cars, putting down and the other parts. A hands-on check remains pending. No spare is placed in a saved map yet.
- The air filter, radiator, engine and fuel tank are now interchangeable in the same way as the battery, with spares `BP_SpareAirFilter`, `BP_SpareRadiator`, `BP_SpareEngine` and `BP_SpareFuelTank`. A fuel tank takes its fuel with it, leaving none in the car. A damaged tank keeps leaking on the ground or while carried, at the rate set on the car it came from. A spare tank has its own `FuelLitres` and leak settings. Doors, bonnet, hatch and wheels still belong to their own car; making those interchangeable is Stage 5. The editor build and automated Play in Editor sessions passed, covering spares, swaps between two cars, fuel and leaks, all five parts removed together, and the earlier driving, heat, fuel and crash checks. A hands-on check remains pending.
- Trying to put a part down where there is no room now shows "No room to put this down" for two seconds, unless the part can be fitted where the player stands. The editor build and an automated Play in Editor session passed. This completes the Stage 4 milestones, pending hands-on checks.
- The user chose to start Stage 6 before Stage 5. They also expect to replace the car with a more detailed design later, so the current hatchback is a working stand-in. Keep vehicle systems independent of its shape, and avoid polishing its looks.
- Stage 6 begins with ignition. Tapping R (gamepad top face button) in the driver's seat starts or stops the engine. It starts instantly if the car has an engine, battery charge and fuel. It stalls when it loses any of them and stays off until restarted. Getting out switches it off. With the engine off, the car coasts, steers and brakes, but W and S do not drive it. Fuel use, battery drain, air filter wear, heating and overheating wear now depend on the engine running instead of someone sitting in the car. This replaces the earlier behaviour described above. `IA_HatchbackIgnition` is the new input action, added to `IMC_Hatchback` by `Tools/Vehicle/configure_driving_input.py`. A weak battery does not make starting harder yet. The editor build and automated Play in Editor sessions passed. A hands-on check remains pending.

## Current verification

The all-wheel assets and Blueprint defaults are imported and verified. Follow the four-wheel Play in Editor checks in `VEHICLE_PROTOTYPE_TEST.md` to validate removal, reattachment and driving behavior at all four corners before marking this milestone complete.
