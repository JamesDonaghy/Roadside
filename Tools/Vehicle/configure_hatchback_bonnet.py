"""Assign the imported bonnet and chassis to both hatchback Blueprints."""
import unreal

root = '/Game/Vehicle/Prototype'
body = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackBonnetBody')
panel = unreal.EditorAssetLibrary.load_asset(root + '/SM_RoadsideHatchbackBonnet')
original = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackCabin')
assert body and panel and original
assert body.get_editor_property('skeleton') == original.get_editor_property('skeleton')
assert body.get_editor_property('physics_asset') == original.get_editor_property('physics_asset')
bounds = panel.get_bounds()
assert max(abs(a - b) for a, b in zip(
    (bounds.origin.x, bounds.origin.y, bounds.origin.z), (0.5, 0, -0.5))) < 0.5
assert max(abs(a - b) for a, b in zip(
    (bounds.box_extent.x, bounds.box_extent.y, bounds.box_extent.z), (54.5, 75, 7.5))) < 0.5
slots = body.get_editor_property('materials')
paint = next(s.get_editor_property('material_interface') for s in slots
             if str(s.get_editor_property('material_slot_name')) == 'M_HatchbackPaint')
assert paint
panel.set_material(0, paint)
if not unreal.EditorAssetLibrary.save_loaded_asset(panel, False):
    raise RuntimeError('Could not save bonnet material')
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    path = root + '/' + name
    cls = unreal.EditorAssetLibrary.load_blueprint_class(path)
    vehicle = unreal.get_default_object(cls)
    mesh = vehicle.get_components_by_class(unreal.SkeletalMeshComponent)[0]
    mesh.set_skeletal_mesh_asset(body)
    for index, slot in enumerate(slots):
        mesh.set_material(index, slot.get_editor_property('material_interface'))
    bonnet = vehicle.get_editor_property('bonnet_panel')
    assert bonnet.get_attach_parent() == vehicle.find_vehicle_mount(unreal.RoadsideVehicleMountType.BONNET)
    bonnet.set_static_mesh(panel)
    if not unreal.EditorAssetLibrary.save_loaded_asset(unreal.EditorAssetLibrary.load_asset(path), False):
        raise RuntimeError('Could not save ' + name)
unreal.log('Roadside bonnet assigned to both Blueprints')
