# Hatchback prototype — run and test

> **Current controls:** hold **E** to remove a fitted part. Tap **E** on a loose part to pick it up, carry it to its place on the car, face it and tap **E** to fit it. Tap **E** elsewhere to put it down, or with free hands to enter the car. Once in the car, hold **R** until the engine starts before driving. Tap it to stop. Tap **L** to switch the headlights. Older sections below say to press **E** to remove a part, or to press or tap **E** to reattach a loose one. Use these controls instead. You no longer need to aim away from parts to enter.

## Open the game

1. Close Unreal Editor if it is open. In Visual Studio 2022, open `Roadside.sln`, select **Development Editor** and **Win64**, then right-click the `Roadside` project and choose **Build**.
2. Open `Roadside.uproject` with UE 5.9. Allow a module rebuild if prompted.
3. The default first-person map opens. Click **Play** to run it. Use **W/A/S/D** to move and the **mouse** to look. **Space** jumps. Press **Esc** to stop.

## Inspect and test the separate front right wheel

1. Close Unreal Editor and build `RoadsideEditor` using **Development Editor / Win64**. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving`. Select `FrontRightWheelVisual`. Confirm it is attached to the skeletal mesh at `wheel_fr`.
3. Temporarily disable **Visible**. Only the front right wheel should disappear. Restore visibility and discard the temporary change.
4. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. Check the front right wheel aligns with the other wheels.
5. Push the car slowly while watching the valve marker. Enter with **E**, steer with **A/D**, and drive slowly using **W**. Confirm the wheel rotates and steers. Exit with **E**.

The wheel is visual only for now. Chaos still handles suspension and driving. To reproduce the assets in a clean project, run `prepare_hatchback_front_right_wheel.py` with Blender Python, then `import_hatchback_front_right_wheel.py`, `configure_hatchback_front_right_wheel.py`, `configure_front_right_wheel_collision.py` and `inspect_hatchback_front_right_wheel.py` in the Unreal Python commandlet with the editor closed.

## Reattach the front left wheel

1. Close Unreal Editor, build `RoadsideEditor` using **Development Editor / Win64**, and reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Remove the front left wheel with **E**.
4. Aim at the loose wheel near the car until **[E] Reattach front left wheel** appears. Press **E** and check it snaps onto the hub.
5. Enter the car and test at low speed. Check that the wheel turns, rolls and the front left corner returns to normal height.
6. Remove and reattach once more to check the Chaos wheel settings restore reliably.

If the wheel rolls away, stop and bring the vehicle within 300 cm of it before targeting. The vehicle must be parked and unoccupied.

## Remove the front left wheel

1. Close Unreal Editor, build `RoadsideEditor` using **Development Editor / Win64**, and reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Stand beside the front left wheel and aim at the tyre until **[E] Remove front left wheel** appears.
4. Press **E**. Check the wheel separates, falls and stays on the ground.
5. Walk away from the loose wheel, enter the car and briefly test low-speed driving. The front left corner should sit lower and that wheel should not provide steering, drive, braking or grip. Stop if the car behaves unstably.
6. Exit with **E**. Wheel reattachment is covered in the next test section.

## Verify front left wheel motion

1. Close Unreal Editor, build `RoadsideEditor` using **Development Editor / Win64**, and reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Stand beside the front left wheel and note the small light valve marker on the outer tyre. Walk into the car slowly and watch the marker move around the hub.
4. Enter with **E** and drive slowly using **W**. Steer with **A/D**, brake with **S**, then exit with **E**. Check the wheel turns with steering and the marker changes position as the car rolls.
5. If the marker stays fixed, record whether the car was driven or pushed and whether steering changed the wheel angle.

The visual uses the Chaos wheel state. The other three wheels remain part of the skeletal chassis. Only the front left wheel has a separate visual so far.

## Inspect the separate front left wheel

1. Close Unreal Editor and build `RoadsideEditor` using **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving`. Select `FrontLeftWheelVisual` in **Components**. It should attach to the skeletal mesh at `wheel_fl`.
3. Temporarily disable **Visible**. Only the front left wheel should disappear. Restore visibility and discard the temporary change.
4. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. Check the wheel aligns with the other wheels.
5. Enter with **E**, drive with **W**, steer with **A/D** and brake with **S**. Check the front left wheel turns and rolls with the vehicle. Exit with **E**.

The wheel is visual only for this step. Chaos still handles suspension and driving. To reproduce the assets in a clean project, run `prepare_hatchback_front_left_wheel.py` with Blender Python, then `import_hatchback_front_left_wheel.py`, `configure_hatchback_front_left_wheel.py` and `inspect_hatchback_front_left_wheel.py` in the Unreal Python commandlet with the editor closed.

## Verify rear hatch ground contact

The hatch now uses box collision. Its physical resting position may sit slightly above the visible surface.

1. Close Unreal Editor and build `RoadsideEditor` using **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Walk behind the parked car, aim at the hatch and press **E** when **[E] Remove rear hatch** appears.
4. Check that the hatch lands on the road or terrain and stays visible. Aim at it and press **E** when **[E] Reattach rear hatch** appears.
5. Repeat with a door or bonnet to check their ground contact still works.

## Reattach the rear hatch

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Walk behind the car, aim at the hatch and press **E** when **[E] Remove rear hatch** appears.
4. Aim at the loose hatch and press **E** when **[E] Reattach rear hatch** appears. The hatch and glass should snap back together.
5. Repeat once, then aim away from the panels, enter with **E**, drive with **W/A/S/D** and exit with **E**.

If the hatch is under the car, drive forward about two metres, stop and exit before targeting it. The parked vehicle must be within 300 cm of the hatch's original mount.

## Remove the rear hatch

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Walk behind the parked car. Aim at the hatch until **[E] Remove rear hatch** appears, then press **E**.
4. Check that the hatch and glass fall away together and the rear opening remains visible.
5. Aim away from the panels, enter with **E**, drive with **W/A/S/D**, brake with **S** and exit with **E**. Check the doors and bonnet still work.

For a clean asset import, run `configure_rear_hatch_collision.py` after `configure_hatchback_rear_hatch.py` and before `inspect_hatchback_rear_hatch.py` in the Unreal Python commandlet.

## Inspect the separate rear hatch

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving`. Select `RearHatchPanel` in **Components** and confirm it is attached to `RearHatchMount`.
3. Temporarily disable **Visible** in **Details**. The hatch and its glass should disappear. Restore visibility and discard the temporary change.
4. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. Check the hatch aligns with the body without duplicate surfaces.
5. Enter with **E**, drive with **W/A/S/D**, brake with **S** and exit with **E**. Check the doors and bonnet still remove and reattach.

The hatch supports removal during play. To reproduce the assets in a clean project, run `prepare_hatchback_rear_hatch.py` with Blender Python, then `import_hatchback_rear_hatch.py`, `configure_hatchback_rear_hatch.py` and `inspect_hatchback_rear_hatch.py` in the Unreal Python commandlet with the editor closed.

## Reattach the rear right door

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Aim at the rear right door and press **E** when **[E] Remove rear right door** appears.
4. Aim at the loose door and press **E** when **[E] Reattach rear right door** appears. It should snap into its original position.
5. Repeat once, then aim away from panels, enter with **E**, drive with **W/A/S/D** and exit with **E**.

If the door is under the car, drive forward about two metres, stop and exit before targeting it. The parked vehicle must be within 300 cm of the loose door's original mount.

## Remove the rear right door

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Walk to the right side of the parked car. Aim at the rear right door until **[E] Remove rear right door** appears, then press **E**.
4. Check that the door falls and the opening remains visible. The loose door can be reattached near its original mount.
5. Aim away from the panels, enter with **E**, drive with **W/A/S/D**, brake with **S** and exit with **E**. Check the other doors and bonnet still work.

For a clean asset import, run `configure_rear_right_door_collision.py` after `configure_hatchback_rear_right_door.py` and before `inspect_hatchback_rear_right_door.py` in the Unreal Python commandlet.

## Inspect the separate rear right door

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving`. Select `RearRightDoorPanel` in **Components** and confirm it is attached to `RearRightDoorMount`.
3. Temporarily disable **Visible** in **Details**. Only the rear right door should disappear. Restore visibility and discard the temporary change.
4. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. Check the door aligns with the body and there is no duplicate panel.
5. Enter with **E**, drive with **W/A/S/D** and exit with **E**. Check the other doors and bonnet still remove and reattach.

The rear right door supports removal during play. To reproduce the assets in a clean project, run `prepare_hatchback_rear_right_door.py` with Blender Python, then `import_hatchback_rear_right_door.py`, `configure_hatchback_rear_right_door.py` and `inspect_hatchback_rear_right_door.py` in the Unreal Python commandlet with the editor closed.

## Reattach the rear left door

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Aim at the rear left door and press **E** when **[E] Remove rear left door** appears.
4. Aim at the loose door and press **E** when **[E] Reattach rear left door** appears. It should snap into its original position.
5. Repeat once, then enter with **E** while aiming away from panels. Drive with **W/A/S/D** and exit with **E**.

If the door is under the car, drive forward about two metres, stop and exit before targeting it. The parked vehicle must be within 300 cm of the loose door's original mount.

## Remove the rear left door

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Walk to the left side of the parked car. Aim at the rear left door until **[E] Remove rear left door** appears, then press **E**.
4. Check that the door falls and the opening remains visible. Aim away from the panels, press **E** to enter, drive with **W/A/D**, brake with **S** and exit with **E**.
5. Check that the bonnet and front doors still remove and reattach. The loose door can be reattached near its original mount.

For a clean asset import, run `configure_rear_left_door_collision.py` after `configure_hatchback_rear_left_door.py` and before `inspect_hatchback_rear_left_door.py` in the Unreal Python commandlet.

## Inspect the separate rear left door

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving`. Select `RearLeftDoorPanel` in **Components**. It should be attached to `RearLeftDoorMount`.
3. Temporarily disable **Visible** in **Details**. The rear left door should disappear while the rest of the car remains. Restore visibility and discard the temporary change.
4. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`, press **Play**, enter with **E** and drive with **W/A/D**. Brake with **S** and exit with **E**. Check rear door alignment and the existing panel interactions.

The rear left door supports removal during play. To reproduce the assets in a clean project, run `prepare_hatchback_rear_left_door.py` with Blender Python, then `import_hatchback_rear_left_door.py`, `configure_hatchback_rear_left_door.py` and `inspect_hatchback_rear_left_door.py` in the Unreal Python commandlet with the editor closed.

## Reattach the front right door

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Aim at the front right door and press **E** when **[E] Remove front right door** appears.
4. Aim at the loose door and press **E** when **[E] Reattach front right door** appears. It should snap back onto the car.
5. Repeat removal and reattachment. Enter with **E** while aiming away from the panels, drive with **W/A/D**, brake with **S** and exit with **E**.

If the door is under the car, drive forward about two metres, stop and exit before targeting it. The original vehicle must be parked and within 300 cm of the loose door's mount.

## Remove the front right door

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Walk to the right side of the parked car. Aim at the front right door until **[E] Remove front right door** appears.
4. Press **E**. Check that the door falls and the opening remains visible.
5. Aim away from the panels, enter with **E**, drive with **W/A/D**, brake with **S** and exit with **E**. Check the bonnet and front left door still remove and reattach.

The right door remains owned by the vehicle. The door can reattach when near its original mount. For a clean asset import, run `configure_right_door_collision.py` after `configure_hatchback_front_right_door.py` and before the inspection script in the Unreal Python commandlet.

## Inspect the separate front right door

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving`. Select `FrontRightDoorPanel` in **Components**. It should be attached to `FrontRightDoorMount`.
3. Temporarily disable **Visible** in **Details**. The front right door should disappear while the rest of the car remains. Restore visibility and discard the temporary change.
4. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`, press **Play**, enter with **E** and drive with **W/A/D**. Brake with **S** and exit with **E**. Check that both front doors align and the left door and bonnet still remove and reattach.

The front right door supports removal during play. To reproduce the assets in a clean project, run `prepare_hatchback_front_right_door.py` with Blender Python, then `import_hatchback_front_right_door.py`, `configure_hatchback_front_right_door.py` and `inspect_hatchback_front_right_door.py` in the Unreal Python commandlet with the editor closed.

## Reattach the front left door

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Aim at the front left door and press **E** when **[E] Remove front left door** appears.
4. Aim at the loose door and press **E** when **[E] Reattach front left door** appears. It should snap back onto the car.
5. Repeat removal and reattachment. Enter with **E** while aiming away from the panels, drive with **W/A/D**, brake with **S**, and exit with **E**.

If the door is under the car, drive forward about two metres, stop and exit before targeting it. The original car must be parked, unoccupied and within 300 cm of the loose door's mount.

## Remove the front left door

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Walk to the left side of the parked car. Aim at the front left door until **[E] Remove front left door** appears.
4. Press **E**. The door should detach and fall. Walk around to inspect the opening.
5. Aim away from the bonnet and press **E** beside the car to enter. Drive with **W/A/D**, brake with **S**, and exit with **E**. Check that bonnet removal and reattachment still work.

The door can be reattached when it is near its original mount. The detached door remains owned by its original vehicle. For a clean asset import, run `configure_door_collision.py` after `configure_hatchback_front_left_door.py` and before the inspection script in the Unreal Python commandlet.

## Inspect the separate front left door

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving`. Select `FrontLeftDoorPanel` in **Components**. It should be attached to `FrontLeftDoorMount`.
3. Temporarily disable **Visible** for the panel in **Details**. The front left door should disappear while the rest of the car remains. Restore visibility and discard the temporary change.
4. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`, press **Play**, enter with **E**, drive with **W/A/D**, brake with **S**, and exit with **E**. Check that the door stays aligned and the bonnet still removes and reattaches.

The front left door now supports removal during play. To reproduce the assets in a clean project, run `prepare_hatchback_front_left_door.py` with Blender Python, then `import_hatchback_front_left_door.py`, `configure_hatchback_front_left_door.py` and `inspect_hatchback_front_left_door.py` in the Unreal Python commandlet with the editor closed.

## Reattach the bonnet

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Walk to the front of the car, aim down at the bonnet and press **E** when **[E] Remove bonnet** appears.
4. Aim at the loose bonnet. When **[E] Reattach bonnet** appears, press **E**. It should snap back into position.
5. Repeat removal and reattachment. Enter the car with **E** while aiming away from the bonnet, drive with **W/A/D**, brake with **S**, and exit with **E**.

If the loose bonnet is underneath the car, drive forward about two metres, stop, exit and aim at the bonnet on the ground. Keep the car within three metres of the bonnet mount. Reattachment requires a parked, unoccupied car. The bonnet remains owned by its original vehicle.

## Remove the bonnet

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Walk to the front of the parked car. Aim down at the centre of the bonnet from close range. The prompt should change to **[E] Remove bonnet**.
4. Press **E**. The bonnet should detach and fall. Walk around the car to inspect the opening.
5. Aim away from the bonnet and press **E** beside the car to enter. Drive with **W/A/D**, brake with **S**, then exit with **E**. Press **Esc** to stop.

The panel has simple collision and remains owned by the vehicle. It can be reattached when nearby. If the removal prompt does not appear, move closer and aim at the middle of the bonnet.

For a clean asset import, run `configure_bonnet_collision.py` after `import_hatchback_bonnet.py` and `configure_hatchback_bonnet.py`. The collision script adds a convex shape if one is absent.

## Inspect the separate bonnet

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving`. Select `BonnetPanel` in **Components**. It should be attached below `BonnetMount` and show the painted bonnet in the viewport.
3. In **Details**, temporarily turn off **Visible** for `BonnetPanel`. Check that the bonnet surface disappears while the rest of the car remains. Restore visibility and discard any test changes when closing the Blueprint.
4. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`, press **Play**, enter with **E**, and drive with **W/A/D**. Brake with **S** and exit with **E**. Check the bonnet stays aligned and the car drives normally. Press **Esc** to stop.

The bonnet now supports removal during play. Temporarily changing visibility in the Blueprint does not test removal. Its source is `ArtSource/Vehicle/RoadsideHatchbackBonnet.blend`. To reproduce the assets in a clean project, run `prepare_hatchback_bonnet.py` with Blender Python, then `import_hatchback_bonnet.py`, `configure_hatchback_bonnet.py` and `inspect_hatchback_bonnet.py` in the Unreal Python commandlet with the editor closed.

## Inspect Stage 2 body panel mounts

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Prototype/BP_RoadsideHatchbackDriving`. In the Blueprint **Components** panel, select each door mount, `BonnetMount` and `RearHatchMount`.
3. In **Details**, check the **Vehicle Mount** type and relative location. The viewport transform gizmo should sit near the corresponding panel. The mounts are scene components with no visible geometry during play.
4. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`, press **Play**, enter with **E**, drive with **W/A/D**, brake with **S**, and exit with **E**. Press **Esc** to stop. Existing driving should remain unchanged.

The mount locations are panel centers for now. Separate panel meshes and removal are future steps. `inspect_vehicle_mounts.py` checks the mount types and positions on both Blueprints in the Unreal Python commandlet.

## Evaluate speed-sensitive steering

1. Close Unreal Editor and build `RoadsideEditor` with **Development Editor / Win64** in Visual Studio. Reopen `Roadside.uproject` in UE 5.9.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`, press **Play**, walk to the car and press **E**.
3. At low speed, use short **A/D** inputs and then hold one to check that tight turns remain manageable. Release steering and check that it returns toward centre.
4. Drive along the road with **W**. At a higher speed, use short **A/D** inputs to change lanes. Check that the car responds smoothly and remains controllable. Avoid holding full steering at speed during this check.
5. Brake with **S**, stop, and exit with **E**. Press **Esc** to stop. Note any twitchiness, sluggishness or excessive sliding and the approximate speed where it happens.

The steering curve uses MPH and is defined in `RoadsideHatchback.cpp`. The revised curve limits steering to 85% at low speed and retains more authority at higher speeds than the first test curve. Suspension and drivetrain tuning remain unchanged.

## Check windshield visibility

1. Close the editor and build `RoadsideEditor` with **Development Editor / Win64**. Reopen `Roadside.uproject`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
3. Walk beside the hatchback and press **E**. Look straight ahead from the driver seat. The road and scenery should be visible through the windshield.
4. Drive with **W/A/D**, brake with **S**, and check that the view remains clear. Stop and press **E** to exit. Press **Esc** to stop the session.

The windshield is a lightly tinted translucent material. The seat camera remains fixed and the prototype has no detailed cabin or seated free look yet.

To reproduce the cabin assets in a clean project, run `prepare_hatchback_windshield.py` with Blender Python, then run `import_hatchback_cabin.py`, `configure_cabin_material.py` and `inspect_hatchback_cabin.py` in the Unreal Python commandlet. Close the editor first. The import refuses to replace existing cabin assets.

## Test on the dedicated road

1. Build `RoadsideEditor` with **Development Editor / Win64** while Unreal Editor is closed, then reopen the project.
2. In the Content Browser, open `/Game/Vehicle/Maps/Lvl_VehicleTest`. The map already contains a hatchback and uses the first-person GameMode.
3. Press **Play**. Walk to the hatchback, check **[E] Enter vehicle**, then press **E**.
4. Drive toward the marked road with **W/A/D**. Test **S** for braking and reversing. Check steering and suspension on the flat surface.
5. Stop beside the road and press **E** when the exit prompt appears. Walk around the car and enter again. Press **Esc** to stop.

The road is approximately 220 metres long and 8 metres wide. The ground provides continuous collision beneath the visual road and markings. The project startup map is unchanged.

The map was created with `Tools/Vehicle/create_vehicle_test_map.py` and checked with `inspect_vehicle_test_map.py` in the Unreal Python commandlet. The creation script refuses to replace an existing map.

## Test walking, entering and exiting

1. Close Unreal Editor and build `RoadsideEditor` in Visual Studio with **Development Editor / Win64**. Reopen `Roadside.uproject`.
2. Open `Lvl_FirstPerson`. In **Window → World Settings**, set **GameMode Override** to `BP_FirstPersonGameMode` so you spawn on foot.
3. Drag `BP_RoadsideHatchbackDriving` from `/Game/Vehicle/Prototype` onto flat ground near the Player Start. Leave **Auto Possess Player** and **Auto Possess AI** disabled. For a previously placed instance, check both settings in Details. Save a separate map copy if you want to keep the test setup.
4. Click **Play**. Walk with **W/A/S/D** to the side of the car and press **E**. The driver-seat view should take over. Entry searches within 250 cm of the character and does not require aiming at the car.
5. Drive with **W/A/S/D**. Stop completely, leave space beside the car and press **E** again. You should return to first-person walking beside it.
6. Repeat entry and exit. Try pressing E while moving or with both sides blocked. The car should retain the driver until a safe exit is available. Press **Esc** to stop.

The left gamepad face button also interacts. This prototype supports local single-player possession. If E does nothing, verify the first-person GameMode, distance and the placed vehicle's possession settings. Enter `Log LogRoadside Verbose` in the console to see interaction input in the Output Log.

## Test interaction prompts

1. Use the walking test above in `Lvl_FirstPerson` after rebuilding. Stand more than a few metres from the placed hatchback. No prompt should appear.
2. Walk beside the car. **[E] Enter vehicle** should appear near the bottom centre of the screen. Move away and check that it disappears.
3. Press **E** to enter. While stopped with clear space beside the car, **[E] Exit vehicle** should appear.
4. Drive above walking speed or park with both sides blocked. The exit prompt should disappear until exiting is possible. Stop in a clear area and press **E** to exit.

Prompts currently show the keyboard key, including when using a gamepad. The gamepad interaction button still works.

## Check the driver-seat view

After entering, check that the view faces forward from the left seat and follows the car over turns and bumps. Drive, stop and exit with **E** to verify the walking camera returns. The seat view is fixed forward for now. To use the chase view for debugging, open `BP_RoadsideHatchbackDriving` and disable **Use First Person Driving Camera** in Class Defaults. Restore it afterward.

## Test driving

1. Open the first-person map and find a clear, flat area around its **Player Start**. Remove any manually placed test hatchbacks from the map if present.
2. Open **Window > World Settings**. Under **GameMode**, set **GameMode Override** to `BP_HatchbackDriveTestGameMode`. Find it in `/Game/Vehicle/Prototype` if needed. Leave the map unsaved for a temporary test, or save a separate test-map copy to retain the override.
3. Click **Play** and click inside the game viewport. The test GameMode should spawn `BP_RoadsideHatchbackDriving` and show the driver-seat camera.
4. Hold **W** to accelerate. Steer with **A/D**. Hold **S** to brake, then keep holding it after stopping to reverse. Release **S**, then press **W** to return to forward driving. On a gamepad, use the right trigger, left trigger and left stick respectively.
5. Check that steering returns to centre on release and that the car can stop and reverse without sticking. Press **Esc** to stop. Report any falling through the ground, unexpected rotation or lack of movement.

This test spawns the car directly. Use the walking and interaction test above to enter and exit a placed vehicle. Restore **GameMode Override** to `BP_FirstPersonGameMode` to return to the first-person character.

## Check chassis stability

The native hatchback now defines an engine torque curve. Chaos requires a nonempty curve to enable mechanical simulation. After a full editor rebuild, hold **W** on flat ground and check `showdebug vehicle` for increasing RPM, a forward gear and increasing speed. Test braking and reverse with **S** afterward.

After rebuilding and reopening the editor, use the same driving GameMode. Place the Player Start over flat, unobstructed ground and press **Play**. Leave the controls released for several seconds. The car should settle upright. Then test **W**, **A/D**, and **S** as above. Use `showdebug vehicle` to inspect wheel contact and input. Press **Esc** to stop. If the car still flips, note whether it happens before any input and whether all four wheels report contact.

Both hatchback Blueprints now reference `SK_RoadsideHatchbackCabin` and `PA_RoadsideHatchbackAligned`. The aligned rig corrects the original chassis bone orientation. To reproduce the aligned assets, export with `Tools/Vehicle/export_aligned_hatchback.py` using Blender Python, then run `Tools/Vehicle/import_aligned_hatchback.py` in the Unreal Python commandlet after building. The import refuses to replace an existing aligned mesh unless `ROADSIDE_REIMPORT_ALIGNED=1` is set. Back up edited assets before reimporting. `inspect_aligned_hatchback.py` checks the saved setup.

## Inspect the hatchback

1. Open the Content Browser with **Ctrl+Space** and navigate to `Content/Vehicle/Prototype`.
2. Double-click `BP_RoadsideHatchback`. Its vehicle mesh should display the teal, low-poly hatchback.
3. Open `SK_RoadsideHatchback` and inspect the skeleton tree. Look for `chassis`, `wheel_fl`, `wheel_fr`, `wheel_rl` and `wheel_rr`.
4. Open `PA_RoadsideHatchback`. Show collision shapes and check that the single chassis box covers the body.
5. Drag `BP_RoadsideHatchback` into the first-person level viewport onto a flat area. Press **End** to snap it to the floor if needed. Click **Play**, walk around it and inspect its size and appearance. Use **Esc** to stop. The level can remain unsaved for this test.

The original Blueprint remains available for this visual inspection. The user confirmed the earlier prototype test passed. The driving test above uses a separate Blueprint.

## Test all four wheel visuals and interactions

1. Open `BP_RoadsideHatchbackDriving` and verify the four wheel visuals align to `wheel_fl`, `wheel_fr`, `wheel_rl` and `wheel_rr`. The same setup is assigned in `BP_RoadsideHatchback`.
2. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. Walk to each corner. Aim at the wheel until its prompt reads **[E] Remove ... wheel**, then press **E**. The detached wheel should fall onto the road and remain there.
3. Aim at the detached wheel within about 300 cm of its original corner. The prompt should read **[E] Reattach ... wheel**. Press **E** and confirm that it snaps back to that corner.
4. Repeat for the front right, rear left and rear right wheels. Confirm the car stays parked, the reattached front right steers, and the reattached wheels rotate during a short drive. Press **Esc** to stop.

The editor import and `inspect_hatchback_wheels.py` check passed for both Blueprints. The right and rear wheel interactions still need Play in Editor verification.

## Check closest-part targeting

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
2. Stand about one metre from the right side of the car. Aim at the upper half of the front right door. The prompt should name the front right door, not the front left. Repeat for the rear right door.
3. Repeat from the left side, then aim at each wheel, the bonnet and the rear hatch. Each prompt should name the part you are looking at.
4. Hold **E** to remove a right door, then tap **E** to reattach it. Confirm the same door moves.
5. Remove the front right door and aim through the opening at the front left door. With nothing closer in the way, the prompt may name the left door.
6. Aim away from all parts beside the car. **[E] Enter vehicle** should still appear and work.

## Check tap and hold interaction

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. Aim at the front left door. The prompt should show **[E] Enter vehicle** and **[Hold E] Remove front left door**.
2. Tap **E**. You should enter when you release the key, with the door still fitted. Tap **E** again to exit.
3. Hold **E** on the door for about half a second. It should come off while the key is held. Keep holding: it should not be picked up, and releasing should not enter the car.
4. Aim at the loose door and hold **E**. You should pick it up at once and keep holding it. Face the door opening, then press and hold **E**. It should fit at once and not come off again until you release and hold again.
5. Start holding **E** on a door, then look away before it comes off. Nothing should be removed, and releasing should not enter the car.
6. Repeat the hold and reattach steps on a wheel, the bonnet and the rear hatch.
7. Aim away from all parts beside the car and tap **E** to enter. Drive, stop and exit.

To adjust the hold time, open the first-person character Blueprint and change **Vehicle Part Remove Hold Time** under **Input > Vehicle**.

## Check all parts after the shared part code change

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**.
2. Aim at each door, the bonnet, the rear hatch and each wheel. Check the prompt names the right part.
3. Hold **E** to remove each part, then tap **E** to reattach it. It should return to its original position.
4. Remove one front wheel, enter and try to drive slowly. Exit, reattach it and check driving, steering and braking return to normal. Repeat with a rear wheel.

## Check the car drops without a wheel

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. Wait a few seconds for the car to settle.
2. Hold **E** on a front wheel. That corner should drop as the wheel comes off, without the car bouncing or flipping.
3. Aim at the loose wheel and tap **E**. The car should rise and settle level.
4. Repeat for the other wheels, then with two wheels off together.
5. With all wheels refitted, enter and drive. Steering, braking and ride height should be normal.

## Check the battery

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. With the bonnet fitted, aim at it. The prompt should name the bonnet, never the battery.
2. Remove the bonnet and aim at the battery in the engine bay. The prompt should show **[Hold E] Remove battery**.
3. Hold **E**. The battery should appear on the ground in front of the car, or to one side if you are standing in the way.
4. Aim at it and tap **E** to refit it. Remove it again, refit the bonnet and check the battery cannot be refitted until the bonnet is off.
5. Drive with the battery fitted. The next section covers driving without it.
6. Remove a wheel and refit it about half a second later, several times. The car should always rise again.

## Check the battery condition

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`. Select the hatchback and set **Battery Condition** under **Vehicle > Mechanical** to 35. Do not save the map.
2. Press **Play**, remove the bonnet and aim at the battery. The prompt should show **[Hold E] Remove battery (35%)**.
3. Remove the battery and aim at it. The prompt should show **[E] Reattach battery (35%)**.
4. Refit it and check it still shows 35%. Other parts should show no percentage.

A car without a changed value should show 80%.

## Check the battery stops the car driving

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. Drive with **W**, brake and reverse with **S**. This should feel unchanged.
2. Get out, remove the bonnet and battery, then get back in. The prompt should show **No battery**. **W** and **S** should not move the car. Steering should still work.
3. Get out, refit the battery and check the car drives and reverses again.
4. Stop playing. Set **Battery Condition** to 0 on the placed car and press **Play**. Get in and check the prompt shows **Battery dead** and the car will not drive. Do not save the map.

## Check battery drain

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`. Select the hatchback and set **Battery Drain Per Minute** under **Vehicle > Mechanical** to 120, which is 2% per second. Do not save the map.
2. Press **Play**, remove the bonnet and note the battery percentage. Wait about ten seconds outside the car. It should not change.
3. Get in for about ten seconds, then get out and check again. It should have dropped by about 20%.
4. Get back in and drive until the battery dies. The car should lose drive, coast and show **Battery dead**. Braking should still work.

## Check the air filter

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`. Select the hatchback and set **Air Filter Condition** under **Vehicle > Mechanical** to 100. Do not save the map.
2. Press **Play** and pull away with **W** at full throttle. Note how quickly the car picks up speed.
3. Get out, remove the bonnet and hold **E** on the flat box beside the battery. The prompt should read **[Hold E] Remove air filter** with its condition.
4. Drive again. The car should pull away noticeably slower but still drive and reverse.
5. Refit the filter. Full power should return.
6. Remove the battery and the air filter together. They should land in separate places, and both should refit.

## Check the radiator and overheating

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`. Select the hatchback and set **Engine Heating Time** under **Vehicle > Mechanical** to 10, so it heats six times faster. Do not save the map.
2. Press **Play** and drive flat out for a minute. The engine should not overheat with the radiator fitted.
3. Get out, remove the bonnet, then hold **E** on the wide, upright part at the front of the engine bay to remove the radiator.
4. Drive flat out. Within about 15 seconds the prompt should show **Engine overheating** and the car should lose most of its power.
5. Stop and wait in the car. After about ten seconds the message should clear and power should return.
6. Refit the radiator. The car should drive flat out again without overheating.

## Check the fuel tank

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`. Select the hatchback and, under **Vehicle > Mechanical**, set **Fuel Tank Condition** to 0 and **Fuel Litres** to 3. Do not save the map.
2. Press **Play**, get in and drive. The prompt should show **Fuel leaking**. After about 30 seconds it should change to **Out of fuel** and the car should coast, with steering and brakes still working.
3. Stop, set both values back (80 and 30) and press **Play** again. There should be no leak message.
4. Remove the rear hatch, then hold **E** on the tank in the boot. The prompt should show its condition and litres, and the tank should land behind the car.
5. Get in. The prompt should show **No fuel tank** and the car should not drive or reverse.
6. Get out, refit the tank and drive. The litres should not have changed while it was off.

## Check the engine

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. Remove the bonnet, then hold **E** on the large block between the battery and air filter. The prompt should read **[Hold E] Remove engine** with its condition.
2. Get in. The prompt should show **No engine** and the car should not drive or reverse.
3. Get out, refit the engine and drive. The car should work again.
4. Stop. Select the hatchback, set **Engine Condition** under **Vehicle > Mechanical** to 0 and play. The car should be clearly slower but still drive. Do not save the map.
5. Set **Engine Condition** back to 80, **Radiator Condition** to 0 and **Engine Heating Time** to 10. Drive flat out until **Engine overheating** shows, then keep going for a minute. Get out and check the engine's prompt: its condition should have dropped by several percent.

## Check crash damage

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`. Add a cube from **Place Actors > Shapes**, scale it to about 0.5, 4, 4 and stand it on the road well ahead of the car. Do not save the map.
2. Press **Play** and nudge the wall below 15 km/h. Get out, remove the bonnet and check the radiator's prompt. It should still show 80%.
3. Hit the wall head-on at about 50 km/h. The radiator's condition should have dropped sharply.
4. Turn around and reverse into the wall at about 30 km/h. Remove the rear hatch and check the fuel tank. Its condition should have dropped, and the radiator's should not have changed again.

## Check carrying parts

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. Remove the bonnet, aim at it on the ground and tap **E** when **[E] Pick up bonnet** appears. You should hold it low in front of you.
2. Walk well away from the car and tap **E**. It should land in front of you. Pick it up again from there.
3. Go back, put the bonnet down beside the car and remove the battery. Pick the battery up and stand by the driver's door. The prompt should say **[E] Put down battery**, and tapping **E** should not enter the car.
4. Pick it up again, stand at the front and face the engine bay. The prompt should change to **[E] Fit battery**. Tap **E** and check it snaps into place with the same condition.
5. Remove the battery again and leave it on the ground. Fit the bonnet, then carry the battery to the front. The prompt should say **Remove the bonnet first**.
6. Remove a wheel and a door, carry each one away and back, and fit them. The car should sit level and drive normally.

## Check spare batteries

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`. Select the hatchback and set **Battery Condition** under **Vehicle > Mechanical** to 0. Drag `/Game/Vehicle/Prototype/BP_SpareBattery` onto the road a few metres from the car, just above the ground. Set its **Condition** to 60. Do not save the map.
2. Press **Play**. Get in and check the prompt shows **Battery dead**, then get out and remove the bonnet.
3. Pick up the spare and carry it to the engine bay. The prompt should say **Remove the battery (0%) first**. Put the spare down.
4. Remove the dead battery, carry it away and put it down. Fit the spare. The prompt should then show **battery (60%)** and the car should drive.
5. Optional: stop, drag a second `BP_RoadsideHatchback` into the level and play again. Move a battery from one car to the other. Its percentage should go with it.

## Check the other spare parts

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`. From `/Game/Vehicle/Prototype`, drag `BP_SpareAirFilter`, `BP_SpareRadiator`, `BP_SpareEngine` and `BP_SpareFuelTank` onto the road near the car, spaced apart and just above the ground. Set each **Condition** to 100, and the tank's **Fuel Litres** to 10. Do not save the map.
2. Press **Play** and remove the bonnet. Replace the air filter, radiator and engine with the spares. Each should show 100% once fitted, and the car should feel slightly stronger.
3. Remove the rear hatch and the fuel tank. Get in: the prompt should show **No fuel tank** and the car should not drive.
4. Fit the spare tank. The prompt should show **fuel tank (100%, 10 L)** and the car should drive.
5. Stop. On the car, set **Fuel Tank Condition** to 0 and **Maximum Fuel Leak Per Minute** to 60. Play, remove the hatch and tank, and watch the loose tank's prompt. The litres should fall by about one each second, on the ground and while carried.

## Check the no room message

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`. Drag in two **Cubes** and set each one's scale to 4, 0.1, 3. Stand them side by side as two parallel walls with a gap of about 120 cm. Do not save the map.
2. Press **Play**, remove the bonnet, pick it up and walk into the middle of the gap.
3. Tap **E**. You should keep the bonnet and see **No room to put this down** for about two seconds.
4. Walk out into the open and tap **E**. The bonnet should go down with no message.

## Check starting and stopping the engine

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. Get in. The prompt should show **[Hold R] Start engine**, and **W** and **S** should do nothing.
2. Hold **R** for about a second. The prompt should change to **Starting...** and then **[R] Stop engine**. Drive and reverse as normal.
3. Tap **R** while moving. The car should lose power and coast, and still steer and brake. Hold **R** to start it again and carry on.
4. Stop, get out and get back in. The engine should be off.
5. Stop playing. Set **Fuel Litres** to 0.05 on the car and play again. Start it and drive until it stalls with **Out of fuel**. **R** should not start it. Do not save the map.

## Check a car that is hard to start

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. Get in and tap **R**. The engine should not start.
2. Hold **R** until it starts and keep holding. It should stay on. Let go, then tap **R** to stop it.
3. Stop playing. Set **Battery Condition** to 20 and **Engine Condition** to 0 on the car, under **Vehicle > Mechanical**, and play again. Starting should take about 5 seconds. Letting go early should mean starting over.
4. Stop playing. Set **Battery Condition** to 3 and play again. Holding **R** should end in **Battery dead**. Do not save the map.

## Check the headlights

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`. Select **Sun** and set its **Rotation** Y (pitch) to 45, which puts it below the horizon. It should go dark. Do not save the map.
2. Press **Play** and get in without starting the engine. Tap **L**. The road ahead should light up and the prompt should change to **[L] Turn headlights off**.
3. Start the engine and drive. The lights should follow the car. Tap **L** to switch them off and on while moving.
4. Stop and get out with the lights on. They should stay on.
5. Stop playing. Set **Headlight Battery Drain Per Minute** under **Vehicle > Lights** to 240 on the car and play again. Switch the lights on without starting the engine. After about 20 seconds they should go out with **Battery dead**, and **R** should not start the car. Do not save the map.

## Check refuelling

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest`. Drag `/Game/Vehicle/Prototype/BP_FuelCan` onto the road near the car, just above the ground. Set **Fuel Litres** under **Vehicle > Mechanical** to 0 on the car. Do not save the map.
2. Press **Play**, get in and check the prompt shows **Out of fuel**. Get out and tap **E** on the can to pick it up.
3. Stand by the dark fuel cap on the right side of the car, behind the rear door, and face it. The prompt should show **[Hold E] Pour from fuel can (10 L)** with the tank's fuel below.
4. Hold **E** for about three seconds. About 3 litres should move to the tank. Let go and check it stops and you still hold the can.
5. Hold **E** again and turn away. Pouring should stop. Turn back and pour the rest. The can should show **(empty)**, and tapping **E** should put it down.
6. Get in, start the engine and drive.
7. Stop playing. Set **Fuel Litres** to 38 on the car and play again. Pouring should stop after about two seconds with **Fuel tank full**. Do not save the map.

## Check the dashboard readings

Only the stand-in, labelled **Old Hatchback**, still shows readings as text. Use it for these steps.

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. Get in. The bottom left corner should show speed, fuel, engine temperature and battery.
2. Start the engine and drive. The speed should follow the car, also in reverse, and the engine should slowly warm up.
3. Get out. The readings should disappear.
4. Stop playing. Set **Fuel Litres** to 4 and **Battery Condition** to 14 on the car and play again. Get in. Both should be marked **(low)**.
5. Stop playing. Set **Battery Condition** to 0 and play again. Everything but the speed should show **--**. Do not save the map.

## Check the new car

1. Open `/Game/Vehicle/Maps/Lvl_VehicleTest` and press **Play**. The new teal car with the cream door is in front of you, and the stand-in is parked to its right. The first time it is shown, Unreal may spend a moment preparing its materials.
2. Get in and hold **R** to start. The windscreen should give a clear view of the road, with the wipers and bonnet edge at the bottom.
3. Drive, steer, brake and reverse, then try the stand-in. They should feel the same.
4. Get out. Hold **E** on each door, the bonnet and the hatch. Each should be set down on the ground near the car, not under it, and leave a proper opening. Pick each up and fit it again.
5. Remove and refit each wheel. The car should drop onto the empty corner and rise again.
6. With the bonnet and hatch off, remove and refit the battery, air filter, radiator, engine and fuel tank.
7. Press **L** in the driver's seat. The light should come from the front lamps.

## Check the new car's interior

1. Open `Lvl_VehicleTest`, press **Play** and get in the new car. You should see the road over the dashboard, with the steering wheel in front of you and the four dials visible through it.
2. Drive, turn and brake. Nothing should block the road, flicker or poke into the view.
3. Get out and walk around the car. Look through each window at the seats and trim. There should be no daylight through the gaps around closed doors.
4. Remove a front and a rear door. The door trim, armrest and handle should come off with the door, and the seats should show through the opening. Fit both again.
5. Remove the hatch and check that the rear seat separates the boot from the cabin.

## Check the new car's engine bay and boot

1. Open `Lvl_VehicleTest` and press **Play**. Hold **E** on the new car's bonnet. You should see the engine, a battery, an air filter box and a radiator, each in its own place.
2. Look at each part from the front and from both sides. The prompt should name the part you are looking at.
3. Remove all four. Each should land on the ground near the car and leave its tray, mount or gap empty. Wires and hoses stay on the car.
4. Carry each part back and fit it. It should return to the same place.
5. Remove the hatch, then the fuel tank. Its rests, the filler pipe and the jack should stay in the boot. Fit the tank again.
6. Swap an engine or battery with the stand-in. Both cars should start. The parts look mismatched in the other car for now.
7. Fit everything, put the bonnet and hatch back and drive.

## Check the new car's dials, steering wheel and lamps

1. Open `Lvl_VehicleTest`, press **Play** and get in the new car. There should be no text readings. The fuel needle should point to three quarters and the battery needle a little higher. The key prompts are in the bottom left corner.
2. Start the engine and drive. The speed needle should follow your speed, and the temperature needle should creep up.
3. Steer both ways. The steering wheel should turn the same way as the car and come back to the middle.
4. Press **L**. The dial markings should light up, and from outside the headlamps and tail lamps should glow. This is easiest to see with the level's sun turned down; do not save the map afterwards. Press **L** again and everything should go dark.
5. Stop playing. Set **Fuel Litres** to 4 and **Battery Condition** to 10 on the car and play again. Both needles should be near their red marks.
6. Set **Battery Condition** to 0 and play again. The needles should rest at the start of their dials, and **L** should light nothing. Do not save the map.
7. Get in the stand-in. It should still show its readings as text.

## Check the switch to the new car

1. Open `Lvl_VehicleTest`. In the Outliner, **Hatchback** is the new car and **Old Hatchback** is the stand-in.
2. Drag `BP_SpareEngine`, `BP_SpareBattery`, `BP_SpareAirFilter`, `BP_SpareRadiator` and `BP_SpareFuelTank` from `/Game/Vehicle/Prototype` onto the ground near the car, spaced apart. They should look like the new car's own parts. Do not save the map.
3. Press **Play**. The new car should be straight ahead.
4. Take a part out of the new car, carry it away and fit the matching spare. It should sit in the same place as the original. Repeat for the others, then drive.
5. Drive the stand-in. It should work as before.

## Check the new car's finish

1. Open `Lvl_VehicleTest` and press **Play**. The first time, wait for Unreal to finish preparing the materials. Walk round the new car. The roof and bonnet should look faded, with rust along the sills and wheel arches and dirt low down.
2. Remove a door and a wheel and carry them about. Their rust and dirt should stay in place and not slide.
3. Get in. The windows should be clear enough to drive by, and the dials easy to read. Drive, and check that nothing flickers.
4. Stop playing. Open `/Game/Vehicle/Car/Materials/MI_Car_Paint` and change **Colour**. The body and three doors should change, keeping their wear, and the front left door should stay cream. Undo the change, or save it to keep the new colour.
5. Optional: try **Rust**, **Dirt** and **Fade** in the same material. 0 is clean.

## Source and regeneration

The new car is built by `python Tools/Vehicle/create_car_parts.py --overwrite`, then by running `Tools/Vehicle/import_car.py` in Unreal with the editor closed, using the commandlet below. The first replaces `ArtSource/Vehicle/Car/RoadsideCar.blend`, so keep a copy of any manual edits. The second resets the new car's part positions, lamps and driver's view in `BP_RoadsideCar`. It keeps material changes made in Unreal, unless `ROADSIDE_RESET_MATERIALS=1` is set in the process environment. The rest of this section is about the stand-in.

The editable Blender file is `ArtSource/Vehicle/RoadsideHatchback.blend`. The original procedural geometry and export scripts live in `Tools/Vehicle`. Normal project use needs no Blender installation.

To regenerate from the procedural source, use Python 3.13 with `bpy==5.2.6` available. Run `python Tools/Vehicle/generate_hatchback.py` from the project root. It refuses to replace existing output unless you pass `--overwrite`. That option replaces the `.blend` file and the intermediate FBX, so preserve manual Blender edits first.

With UE 5.9's Python Editor Script Plugin enabled for the commandlet, run `UnrealEditor-Cmd.exe Roadside.uproject -run=pythonscript -script=Tools/Vehicle/import_hatchback.py -EnablePlugins=PythonScriptPlugin -unattended -nop4 -nullrhi`. Run `configure_hatchback.py` the same way afterward. Existing mesh imports require `ROADSIDE_REIMPORT=1` in the process environment. Back up edited assets before reimporting. `inspect_hatchback.py` writes a report under `Saved/Logs`.

After building the editor target, `configure_driving_input.py` and `configure_drive_test_mode.py` configure the driving assets. `inspect_driving_input.py` verifies their saved references. Run each with the same commandlet using an absolute `-script=F:/GameDevelopment/Roadside/Tools/Vehicle/<script>.py` path. The configuration scripts replace the prototype input mappings and defaults, so preserve any manual edits first.
