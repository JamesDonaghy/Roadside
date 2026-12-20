"""Assign the front left wheel visual to the Chaos-driven wheel bone."""
import unreal

root = '/Game/Vehicle/Prototype'
body = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackFrontLeftWheelBody')
wheel = unreal.EditorAssetLibrary.load_asset(root + '/SM_RoadsideHatchbackFrontLeftWheel')
original = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackRearHatchBody')
assert body and wheel and original
assert body.get_editor_property('skeleton') == original.get_editor_property('skeleton')
assert body.get_editor_property('physics_asset') == original.get_editor_property('physics_asset')
bounds = wheel.get_bounds()
assert max(abs(v) for v in (bounds.origin.x, bounds.origin.y, bounds.origin.z)) < 0.5
assert max(abs(a - b) for a, b in zip(
    (bounds.box_extent.x, bounds.box_extent.y, bounds.box_extent.z), (29, 9, 29))) < 0.5
materials = {str(s.get_editor_property('material_slot_name')): s.get_editor_property('material_interface')
             for s in original.get_editor_property('materials')}
for index, slot in enumerate(wheel.get_editor_property('static_materials')):
    name = str(slot.get_editor_property('material_slot_name'))
    if name not in materials or not materials[name]:
        raise RuntimeError('Missing wheel material: ' + name)
    wheel.set_material(index, materials[name])
assert unreal.EditorAssetLibrary.save_loaded_asset(wheel, False)
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    path = root + '/' + name
    vehicle = unreal.get_default_object(unreal.EditorAssetLibrary.load_blueprint_class(path))
    mesh = vehicle.get_components_by_class(unreal.SkeletalMeshComponent)[0]
    mesh.set_skeletal_mesh_asset(body)
    for index, slot in enumerate(body.get_editor_property('materials')):
        mesh.set_material(index, slot.get_editor_property('material_interface'))
    visual = vehicle.get_editor_property('front_left_wheel_visual')
    assert visual.get_attach_parent() == mesh
    assert str(visual.get_attach_socket_name()) == 'wheel_fl'
    visual.set_static_mesh(wheel)
    visual.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    assert unreal.EditorAssetLibrary.save_loaded_asset(unreal.EditorAssetLibrary.load_asset(path), False)
unreal.log('Roadside front left wheel assigned to both Blueprints')
