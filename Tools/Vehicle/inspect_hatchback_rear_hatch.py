"""Verify the saved rear hatch and chassis on both hatchback Blueprints."""
import unreal

root = '/Game/Vehicle/Prototype'
body = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackRearHatchBody')
door = unreal.EditorAssetLibrary.load_asset(root + '/SM_RoadsideHatchbackRearHatch')
bonnet = unreal.EditorAssetLibrary.load_asset(root + '/SM_RoadsideHatchbackBonnet')
original = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackRearRightDoorBody')
assert body and door and bonnet and original
unreal.load_module('StaticMeshEditor')
editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
assert editor.get_simple_collision_count(door) + editor.get_convex_collision_count(door) > 0
assert body.get_editor_property('skeleton') == original.get_editor_property('skeleton')
assert body.get_editor_property('physics_asset') == original.get_editor_property('physics_asset')
bones = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).list_bones(body)
assert {'chassis', 'wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr'} <= {
    str(b.get_editor_property('name')) for b in bones}
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    cls = unreal.EditorAssetLibrary.load_blueprint_class(root + '/' + name)
    vehicle = unreal.get_default_object(cls)
    mesh = vehicle.get_components_by_class(unreal.SkeletalMeshComponent)[0]
    panel = vehicle.get_editor_property('rear_hatch_panel')
    assert mesh.get_editor_property('skeletal_mesh_asset') == body
    assert panel.get_editor_property('static_mesh') == door
    assert panel.get_attach_parent() == vehicle.find_vehicle_mount(unreal.RoadsideVehicleMountType.REAR_HATCH)
    assert panel.get_editor_property('relative_location').is_nearly_zero()
    assert panel.get_collision_enabled() == unreal.CollisionEnabled.QUERY_ONLY
    assert vehicle.get_editor_property('rear_right_door_panel').get_editor_property('static_mesh') == unreal.EditorAssetLibrary.load_asset(root + '/SM_RoadsideHatchbackRearRightDoor')
    assert vehicle.get_editor_property('rear_left_door_panel').get_editor_property('static_mesh') == unreal.EditorAssetLibrary.load_asset(root + '/SM_RoadsideHatchbackRearLeftDoor')
    assert vehicle.get_editor_property('front_left_door_panel').get_editor_property('static_mesh') == unreal.EditorAssetLibrary.load_asset(root + '/SM_RoadsideHatchbackFrontLeftDoor')
    assert vehicle.get_editor_property('front_right_door_panel').get_editor_property('static_mesh') == unreal.EditorAssetLibrary.load_asset(root + '/SM_RoadsideHatchbackFrontRightDoor')
    assert vehicle.get_editor_property('bonnet_panel').get_editor_property('static_mesh') == bonnet
    unreal.log(f'Roadside rear hatch verified for {name}')
