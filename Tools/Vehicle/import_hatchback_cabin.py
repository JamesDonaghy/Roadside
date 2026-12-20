"""Import the cabin-view mesh and assign it to the prototype Blueprints.

Close the editor before running this Python commandlet. Existing mesh assets
are preserved. Run prepare_hatchback_windshield.py first.
"""
from pathlib import Path
import unreal

root = '/Game/Vehicle/Prototype'
mesh_path = root + '/SK_RoadsideHatchbackCabin'
glass_path = root + '/Materials/M_RoadsideHatchback_Windshield'
source = Path(unreal.Paths.project_dir()).resolve() / 'Intermediate/VehicleSource/SK_RoadsideHatchbackCabin.fbx'
if not source.is_file():
    raise RuntimeError('Generate the cabin FBX first')
if unreal.EditorAssetLibrary.does_asset_exist(mesh_path) or unreal.EditorAssetLibrary.does_asset_exist(glass_path):
    raise RuntimeError('Cabin assets already exist. Inspect them before importing again.')

assets = unreal.AssetToolsHelpers.get_asset_tools()
glass = assets.create_asset('M_RoadsideHatchback_Windshield', root + '/Materials',
                            unreal.Material, unreal.MaterialFactoryNew())
glass.set_editor_property('blend_mode', unreal.BlendMode.BLEND_TRANSLUCENT)
glass.set_editor_property('two_sided', True)
editing = unreal.MaterialEditingLibrary
color = editing.create_material_expression(glass, unreal.MaterialExpressionConstant3Vector, -400, 0)
color.set_editor_property('constant', unreal.LinearColor(0.55, 0.72, 0.8, 1))
editing.connect_material_property(color, '', unreal.MaterialProperty.MP_BASE_COLOR)
for value, y, prop in [(0.08, 180, unreal.MaterialProperty.MP_OPACITY),
                       (0.08, 360, unreal.MaterialProperty.MP_ROUGHNESS)]:
    expression = editing.create_material_expression(glass, unreal.MaterialExpressionConstant, -400, y)
    expression.set_editor_property('r', value)
    editing.connect_material_property(expression, '', prop)
if not unreal.EditorAssetLibrary.save_loaded_asset(glass, False):
    raise RuntimeError('Could not save windshield material')

original = unreal.EditorAssetLibrary.load_asset(root + '/SK_RoadsideHatchbackAligned')
skeleton = original.get_editor_property('skeleton')
physics = original.get_editor_property('physics_asset')
options = unreal.FbxImportUI()
for key, value in [('automated_import_should_detect_type', False),
                   ('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH),
                   ('import_as_skeletal', True), ('import_mesh', True), ('import_animations', False),
                   ('import_materials', False), ('import_textures', False), ('create_physics_asset', False),
                   ('skeleton', skeleton)]:
    options.set_editor_property(key, value)
data = options.get_editor_property('skeletal_mesh_import_data')
for key, value in [('update_skeleton_reference_pose', False), ('convert_scene', True),
                   ('convert_scene_unit', True), ('force_front_x_axis', True),
                   ('import_rotation', unreal.Rotator(pitch=0, yaw=90, roll=0))]:
    data.set_editor_property(key, value)
task = unreal.AssetImportTask()
for key, value in [('filename', str(source)), ('destination_path', root),
                   ('destination_name', 'SK_RoadsideHatchbackCabin'), ('automated', True),
                   ('replace_existing', False), ('save', False), ('factory', unreal.FbxFactory()), ('options', options)]:
    task.set_editor_property(key, value)
assets.import_asset_tasks([task])
mesh = unreal.EditorAssetLibrary.load_asset(mesh_path)
if not mesh or mesh.get_editor_property('skeleton') != skeleton:
    raise RuntimeError('Cabin mesh did not import with the aligned skeleton')
bones = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).list_bones(mesh)
transforms = {str(b.get_editor_property('name')): b.get_editor_property('component_transform') for b in bones}
if abs(abs(transforms['chassis'].rotation.w) - 1.0) > 0.001:
    raise RuntimeError('Chassis axes are not aligned')
for name, position in [('wheel_fl', (125, -77, 30)), ('wheel_fr', (125, 77, 30)),
                       ('wheel_rl', (-135, -77, 30)), ('wheel_rr', (-135, 77, 30))]:
    delta = transforms[name].translation - unreal.Vector(*position)
    if max(abs(delta.x), abs(delta.y), abs(delta.z)) > 0.5:
        raise RuntimeError('Unexpected wheel position: ' + name)
materials = {str(s.get_editor_property('material_slot_name')): s.get_editor_property('material_interface')
             for s in original.get_editor_property('materials')}
materials['M_HatchbackWindshield'] = glass
mesh_editor = unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem)
found_glass = False
for slot in mesh.get_editor_property('materials'):
    name = str(slot.get_editor_property('material_slot_name'))
    if name not in materials or not materials[name]:
        raise RuntimeError('Missing material: ' + name)
    found_glass |= name == 'M_HatchbackWindshield'
    mesh_editor.set_material_slot_properties(mesh, name, {'MaterialInterface': materials[name].get_path_name()})
if not found_glass:
    raise RuntimeError('Windshield material slot missing')
mesh.set_editor_property('physics_asset', physics)
if not unreal.EditorAssetLibrary.save_loaded_asset(mesh, False):
    raise RuntimeError('Could not save cabin mesh')
for name in ['BP_RoadsideHatchback', 'BP_RoadsideHatchbackDriving']:
    path = root + '/' + name
    bp_class = unreal.EditorAssetLibrary.load_blueprint_class(path)
    component = unreal.get_default_object(bp_class).get_components_by_class(unreal.SkeletalMeshComponent)[0]
    component.set_skeletal_mesh_asset(mesh)
    if not unreal.EditorAssetLibrary.save_loaded_asset(unreal.EditorAssetLibrary.load_asset(path), False):
        raise RuntimeError('Could not save ' + name)
unreal.log('Roadside cabin mesh imported and assigned')
