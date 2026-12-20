"""Add a convex collision shape to the front left door for removal physics."""
import unreal

door = unreal.EditorAssetLibrary.load_asset('/Game/Vehicle/Prototype/SM_RoadsideHatchbackFrontLeftDoor')
assert door
unreal.load_module('StaticMeshEditor')
editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

def collision_count():
    return editor.get_simple_collision_count(door) + editor.get_convex_collision_count(door)

count = collision_count()
if count == 0:
    index = editor.add_simple_collisions(door, unreal.ScriptCollisionShapeType.NDOP26)
    if index < 0 or not unreal.EditorAssetLibrary.save_loaded_asset(door, False):
        raise RuntimeError('Could not save door collision')
elif count < 0:
    raise RuntimeError('Could not inspect door collision')
assert collision_count() > 0
unreal.log('Roadside front left door collision ready')
