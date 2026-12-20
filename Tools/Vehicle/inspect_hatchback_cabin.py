"""Verify the saved cabin mesh, material and Blueprint defaults in Unreal."""
import unreal

root = '/Game/Vehicle/Prototype'
mesh = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackCabin')
glass = unreal.EditorAssetLibrary.load_asset(root + '/Materials/M_RoadsideHatchback_Windshield')
aligned = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackAligned')
assert mesh and glass and aligned
assert mesh.get_editor_property('skeleton') == aligned.get_editor_property('skeleton')
assert mesh.get_editor_property('physics_asset') == aligned.get_editor_property('physics_asset')
assert glass.get_editor_property('blend_mode') == unreal.BlendMode.BLEND_TRANSLUCENT
assert glass.get_editor_property('two_sided')
slots = {str(s.get_editor_property('material_slot_name')): s.get_editor_property('material_interface')
         for s in mesh.get_editor_property('materials')}
assert slots['M_HatchbackWindshield'] == glass
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    cls = unreal.EditorAssetLibrary.load_blueprint_class(root + '/' + name)
    component = unreal.get_default_object(cls).get_components_by_class(unreal.SkeletalMeshComponent)[0]
    assert component.get_editor_property('skeletal_mesh_asset') == mesh
    index = list(slots).index('M_HatchbackWindshield')
    assert component.get_material(index) == glass
unreal.log('Roadside cabin saved settings verified')
