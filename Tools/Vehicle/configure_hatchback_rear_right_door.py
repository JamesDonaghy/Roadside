"""Assign the separate rear right door and matching chassis to the Blueprints."""
import unreal

root = '/Game/Vehicle/Prototype'
body = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackRearRightDoorBody')
door = unreal.EditorAssetLibrary.load_asset(root + '/SM_RoadsideHatchbackRearRightDoor')
original = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackRearLeftDoorBody')
assert body and door and original
assert body.get_editor_property('skeleton') == original.get_editor_property('skeleton')
assert body.get_editor_property('physics_asset') == original.get_editor_property('physics_asset')
bounds = door.get_bounds()
assert max(abs(a - b) for a, b in zip(
    (bounds.origin.x, bounds.origin.y, bounds.origin.z), (-10, 0.7, 9))) < 0.5
assert max(abs(a - b) for a, b in zip(
    (bounds.box_extent.x, bounds.box_extent.y, bounds.box_extent.z), (65, 2.7, 47))) < 0.5
slots = body.get_editor_property('materials')
materials = {str(s.get_editor_property('material_slot_name')): s.get_editor_property('material_interface')
             for s in slots}
for index, slot in enumerate(door.get_editor_property('static_materials')):
    name = str(slot.get_editor_property('material_slot_name'))
    if name not in materials or not materials[name]:
        raise RuntimeError('Missing door material: ' + name)
    door.set_material(index, materials[name])
if not unreal.EditorAssetLibrary.save_loaded_asset(door, False):
    raise RuntimeError('Could not save door materials')
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    path = root + '/' + name
    cls = unreal.EditorAssetLibrary.load_blueprint_class(path)
    vehicle = unreal.get_default_object(cls)
    mesh = vehicle.get_components_by_class(unreal.SkeletalMeshComponent)[0]
    mesh.set_skeletal_mesh_asset(body)
    for index, slot in enumerate(slots):
        mesh.set_material(index, slot.get_editor_property('material_interface'))
    panel = vehicle.get_editor_property('rear_right_door_panel')
    assert panel.get_attach_parent() == vehicle.find_vehicle_mount(unreal.RoadsideVehicleMountType.REAR_RIGHT_DOOR)
    panel.set_static_mesh(door)
    if not unreal.EditorAssetLibrary.save_loaded_asset(unreal.EditorAssetLibrary.load_asset(path), False):
        raise RuntimeError('Could not save ' + name)
unreal.log('Roadside rear right door assigned to both Blueprints')
