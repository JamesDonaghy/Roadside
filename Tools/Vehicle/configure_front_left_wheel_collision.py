"""Add convex collision for the detached front left wheel."""
import unreal

wheel = unreal.EditorAssetLibrary.load_asset('/Game/Vehicle/Prototype/SM_RoadsideHatchbackFrontLeftWheel')
assert wheel
unreal.load_module('StaticMeshEditor')
editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
count = editor.get_simple_collision_count(wheel) + editor.get_convex_collision_count(wheel)
if count == 0:
    index = editor.add_simple_collisions(wheel, unreal.ScriptCollisionShapeType.NDOP26)
    if index < 0 or not unreal.EditorAssetLibrary.save_loaded_asset(wheel, False):
        raise RuntimeError('Could not save front left wheel collision')
assert editor.get_simple_collision_count(wheel) + editor.get_convex_collision_count(wheel) > 0
unreal.log('Roadside front left wheel collision ready')
