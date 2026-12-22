"""Verify the separate wheel visual and the retained Chaos rig."""
import unreal

root = '/Game/Vehicle/Prototype'
body = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackFrontLeftWheelBody')
wheel = unreal.EditorAssetLibrary.load_asset(root + '/SM_RoadsideHatchbackFrontLeftWheel')
original = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackRearHatchBody')
assert body and wheel and original
unreal.load_module('StaticMeshEditor')
editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
assert editor.get_simple_collision_count(wheel) + editor.get_convex_collision_count(wheel) > 0
assert body.get_editor_property('skeleton') == original.get_editor_property('skeleton')
assert body.get_editor_property('physics_asset') == original.get_editor_property('physics_asset')
bones = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).list_bones(body)
assert {'chassis', 'wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr'} <= {
    str(b.get_editor_property('name')) for b in bones}
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    vehicle = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class(root + '/' + name))
    mesh = vehicle.get_components_by_class(unreal.SkeletalMeshComponent)[0]
    visual = vehicle.get_editor_property('front_left_wheel_visual')
    assert mesh.get_editor_property('skeletal_mesh_asset') == body
    assert visual.get_editor_property('static_mesh') == wheel
    assert visual.get_attach_parent() == mesh
    assert str(visual.get_attach_socket_name()) == 'wheel_fl'
    assert visual.get_collision_enabled() == unreal.CollisionEnabled.QUERY_ONLY
    assert vehicle.get_editor_property('rear_hatch_panel').get_editor_property('static_mesh') == unreal.EditorAssetLibrary.load_asset(root + '/SM_RoadsideHatchbackRearHatch')
    unreal.log(f'Roadside front left wheel verified for {name}')
