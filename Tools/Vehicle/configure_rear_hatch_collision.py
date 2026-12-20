"""Use an analytic box for reliable rear hatch removal physics."""
import unreal

door = unreal.EditorAssetLibrary.load_asset('/Game/Vehicle/Prototype/SM_RoadsideHatchbackRearHatch')
assert door
unreal.load_module('StaticMeshEditor')
editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

geometry = door.get_editor_property('body_setup').get_editor_property('agg_geom')
boxes = geometry.get_editor_property('box_elems')
convex_count = editor.get_convex_collision_count(door)
if len(boxes) != 1 or convex_count != 0:
    editor.remove_collisions(door)
    index = editor.add_simple_collisions(door, unreal.ScriptCollisionShapeType.BOX)
    if index < 0 or not unreal.EditorAssetLibrary.save_loaded_asset(door, False):
        raise RuntimeError('Could not save rear hatch collision')
geometry = door.get_editor_property('body_setup').get_editor_property('agg_geom')
assert len(geometry.get_editor_property('box_elems')) == 1
assert editor.get_convex_collision_count(door) == 0
unreal.log('Roadside rear hatch collision ready')
