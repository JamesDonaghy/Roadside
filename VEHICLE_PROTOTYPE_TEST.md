# Hatchback prototype — run and test

## Open the game

1. Close Unreal Editor if it is open. In Visual Studio 2022, open `Roadside.sln`, select **Development Editor** and **Win64**, then right-click the `Roadside` project and choose **Build**.
2. Open `Roadside.uproject` with UE 5.9. Allow a module rebuild if prompted.
3. The default first-person map opens. Click **Play** to run it. Use **W/A/S/D** to move and the **mouse** to look. **Space** jumps. Press **Esc** to stop.

## Inspect the hatchback

1. Open the Content Browser with **Ctrl+Space** and navigate to `Content/Vehicle/Prototype`.
2. Double-click `BP_RoadsideHatchback`. Its vehicle mesh should display the teal, low-poly hatchback.
3. Open `SK_RoadsideHatchback` and inspect the skeleton tree. Look for `chassis`, `wheel_fl`, `wheel_fr`, `wheel_rl` and `wheel_rr`.
4. Open `PA_RoadsideHatchback`. Show collision shapes and check that the single chassis box covers the body.
5. Drag `BP_RoadsideHatchback` into the first-person level viewport onto a flat area. Press **End** to snap it to the floor if needed. Click **Play**, walk around it and inspect its size and appearance. Use **Esc** to stop. The level can remain unsaved for this test.

Driving and possession are still pending. The player continues to walk during this test. The mesh and collision were validated through the editor commandlet. Visual appearance and live physics still need an interactive check.

## Source and regeneration

The editable Blender file is `ArtSource/Vehicle/RoadsideHatchback.blend`. The original procedural geometry and export scripts live in `Tools/Vehicle`. Normal project use needs no Blender installation.

To regenerate from the procedural source, use Python 3.13 with `bpy==5.2.6` available. Run `python Tools/Vehicle/generate_hatchback.py` from the project root. It refuses to replace existing output unless you pass `--overwrite`. That option replaces the `.blend` file and the intermediate FBX, so preserve manual Blender edits first.

With UE 5.9's Python Editor Script Plugin enabled for the commandlet, run `UnrealEditor-Cmd.exe Roadside.uproject -run=pythonscript -script=Tools/Vehicle/import_hatchback.py -EnablePlugins=PythonScriptPlugin -unattended -nop4 -nullrhi`. Run `configure_hatchback.py` the same way afterward. Existing mesh imports require `ROADSIDE_REIMPORT=1` in the process environment. Back up edited assets before reimporting. `inspect_hatchback.py` writes a report under `Saved/Logs`.
