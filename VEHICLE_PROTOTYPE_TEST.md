# Hatchback base — build and test

## Build and open

1. Close Unreal Editor if it is open.
2. Open `Roadside.sln` in Visual Studio 2022. Select **Development Editor** and **Win64** in the toolbar.
3. In Solution Explorer, right-click the `Roadside` project and choose **Build**. If the solution lacks the new files, right-click `Roadside.uproject` in Explorer and select **Generate Visual Studio project files**, then reopen the solution.
4. Once the build succeeds, double-click `Roadside.uproject` and open it with UE 5.9. If prompted to rebuild modules, allow the rebuild.

## Inspect the new defaults

1. In the Content Browser, open a folder such as `Content/Vehicle/Prototype`.
2. Right-click empty space, select **Blueprint Class**, expand **All Classes**, and search for `RoadsideHatchback`.
3. Select it and name the Blueprint `BP_HatchbackTest`. Open it.
4. Select the vehicle movement component in the Components panel. In Details, search for `Differential Setup` and verify **Front Wheel Drive**.
5. Search for `Wheel Setups`. Expand the four entries. They should use `RoadsideFrontWheel` for `wheel_fl` and `wheel_fr`, and `RoadsideRearWheel` for `wheel_rl` and `wheel_rr`.
6. Inspect the wheel classes in the Content Browser with **Show C++ Classes** enabled if you want to check the front steering and rear non-steering defaults.

This increment supplies class defaults only. There is no vehicle mesh, driving input or vehicle possession setup yet. Pressing Play in the existing map will still run the walking character. A placed hatchback without a mesh and physics asset cannot drive.

## Asset requirements for simulation

The Blueprint needs a fictional, forward-facing (+X) hatchback skeletal mesh with a chassis and four wheel bones named as above. Assign its skeletal mesh and a compatible physics asset to the inherited vehicle mesh component. The physics asset needs a simulated chassis body with suitable collision. Align wheel bones with the wheel centres and check the wheel radius against the model. Avoid adding independent simulated wheel bodies unless the chosen rig requires them.

Once those assets and driving input are available, a driving test can verify acceleration, steering and braking. The current test checks the class configuration only.
