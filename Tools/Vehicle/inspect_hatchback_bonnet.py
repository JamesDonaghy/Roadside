"""Verify the saved bonnet, chassis and Blueprint attachment settings."""
import unreal

root = '/Game/Vehicle/Prototype'
body = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackBonnetBody')
panel = unreal.EditorAssetLibrary.load_asset(root + '/SM_RoadsideHatchbackBonnet')
original = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackCabin')
assert body and panel and original
assert body.get_editor_property('skeleton') == original.get_editor_property('skeleton')
assert body.get_editor_property('physics_asset') == original.get_editor_property('physics_asset')
paint = unreal.EditorAssetLibrary.load_asset(root + '/Materials/M_RoadsideHatchback_Paint')
assert panel.get_material(0) == paint
unreal.load_module('StaticMeshEditor')
editor = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
assert editor.get_simple_collision_count(panel) + editor.get_convex_collision_count(panel) > 0
bones = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).list_bones(body)
names = {str(b.get_editor_property('name')) for b in bones}
assert {'chassis', 'wheel_fl', 'wheel_fr', 'wheel_rl', 'wheel_rr'} <= names
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    cls = unreal.EditorAssetLibrary.load_blueprint_class(root + '/' + name)
    vehicle = unreal.get_default_object(cls)
    mesh = vehicle.get_components_by_class(unreal.SkeletalMeshComponent)[0]
    bonnet = vehicle.get_editor_property('bonnet_panel')
    assert mesh.get_editor_property('skeletal_mesh_asset') == body
    assert bonnet.get_editor_property('static_mesh') == panel
    assert bonnet.get_attach_parent() == vehicle.find_vehicle_mount(unreal.RoadsideVehicleMountType.BONNET)
    assert bonnet.get_editor_property('relative_location').is_nearly_zero()
    assert bonnet.get_collision_enabled() == unreal.CollisionEnabled.QUERY_ONLY
    unreal.log(f'Roadside bonnet verified for {name}')
