"""Align both prototype Blueprint material overrides with the cabin mesh slots."""
import unreal

root = '/Game/Vehicle/Prototype'
mesh = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackCabin')
slots = mesh.get_editor_property('materials')
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    path = root + '/' + name
    cls = unreal.EditorAssetLibrary.load_blueprint_class(path)
    component = unreal.get_default_object(cls).get_components_by_class(unreal.SkeletalMeshComponent)[0]
    for index, slot in enumerate(slots):
        component.set_material(index, slot.get_editor_property('material_interface'))
    if not unreal.EditorAssetLibrary.save_loaded_asset(unreal.EditorAssetLibrary.load_asset(path), False):
        raise RuntimeError('Could not save ' + name)
unreal.log('Roadside cabin windshield component slots configured')
